
from flask import Flask, render_template, jsonify, request
import mysql.connector
import json
import ast

from config import DB_CONFIG

app = Flask(__name__)


# ============================================================
# TEAM NAME NORMALIZATION
# ============================================================

TEAM_ALIASES = {
    "Kings XI Punjab": "Punjab Kings",
    "Delhi Daredevils": "Delhi Capitals",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Rising Pune Supergiants": "Rising Pune Supergiant"
}


def normalize_team(team):
    if not team:
        return ""

    team = str(team).strip()
    return TEAM_ALIASES.get(team, team)


def parse_teams(value):
    if not value:
        return []

    try:
        teams = json.loads(value)
    except (ValueError, TypeError):
        try:
            teams = ast.literal_eval(str(value))
        except (ValueError, SyntaxError):
            return []

    if isinstance(teams, (list, tuple)):
        return [
            normalize_team(team)
            for team in teams
            if team
        ]

    return []


# ============================================================
# DATABASE HELPERS
# ============================================================

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


def fetch_all(query, params=None):
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())
        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


def fetch_one(query, params=None):
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())
        return cursor.fetchone()

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# ============================================================
# HOME PAGE
# ============================================================

@app.route("/")
def home():
    return render_template("index.html")


# ============================================================
# DATABASE CONNECTION TEST
# ============================================================

@app.route("/api/test-db")
def test_database():

    try:
        matches = fetch_one(
            "SELECT COUNT(*) AS total FROM matches"
        )

        deliveries = fetch_one(
            "SELECT COUNT(*) AS total FROM deliveries"
        )

        return jsonify({
            "status": "success",
            "total_matches": matches["total"],
            "total_deliveries": deliveries["total"]
        })

    except Exception as error:
        app.logger.exception("Database test failed")

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ============================================================
# OVERVIEW DASHBOARD API
# ============================================================

@app.route("/api/dashboard-data")
def dashboard_data():

    try:
        # KPI statistics

        stats = fetch_one("""
            SELECT
                (SELECT COUNT(*) FROM matches) AS total_matches,
                (SELECT COUNT(*) FROM deliveries) AS total_deliveries,
                (SELECT COUNT(DISTINCT season)
                 FROM matches WHERE season IS NOT NULL) AS total_seasons
        """)

        team_rows = fetch_all("""
            SELECT teams
            FROM matches
            WHERE teams IS NOT NULL
        """)

        unique_teams = set()

        for row in team_rows:
            unique_teams.update(parse_teams(row["teams"]))

        # Matches per season

        season_rows = fetch_all("""
            SELECT
                season,
                COUNT(*) AS total_matches,
                MIN(date) AS first_match_date
            FROM matches
            WHERE season IS NOT NULL
            GROUP BY season
            ORDER BY first_match_date
        """)

        season_labels = [
            row["season"] for row in season_rows
        ]

        season_values = [
            int(row["total_matches"]) for row in season_rows
        ]

        # Team wins

        raw_wins = fetch_all("""
            SELECT winner, COUNT(*) AS total_wins
            FROM matches
            WHERE winner IS NOT NULL AND winner != ''
            GROUP BY winner
        """)

        team_wins = {}

        for row in raw_wins:
            team = normalize_team(row["winner"])
            team_wins[team] = (
                team_wins.get(team, 0) + int(row["total_wins"])
            )

        sorted_wins = sorted(
            team_wins.items(),
            key=lambda item: item[1],
            reverse=True
        )[:10]

        # Runs per season and innings

        run_rows = fetch_all("""
            SELECT
                season,
                innings,
                SUM(
                    COALESCE(runs_off_bat, 0) +
                    COALESCE(extras, 0)
                ) AS total_runs,
                MIN(start_date) AS first_match_date
            FROM deliveries
            WHERE innings IN (1, 2)
              AND season IS NOT NULL
            GROUP BY season, innings
            ORDER BY first_match_date, innings
        """)

        runs_lookup = {}

        for row in run_rows:
            season = row["season"]

            if season not in runs_lookup:
                runs_lookup[season] = {1: 0, 2: 0}

            innings = int(row["innings"])
            runs_lookup[season][innings] = int(
                row["total_runs"] or 0
            )

        run_seasons = list(runs_lookup.keys())

        # Wickets by dismissal type

        wicket_rows = fetch_all("""
            SELECT
                wicket_type,
                COUNT(*) AS total_wickets
            FROM deliveries
            WHERE wicket_type IS NOT NULL
              AND wicket_type != ''
              AND LOWER(wicket_type) != 'retired hurt'
            GROUP BY wicket_type
            ORDER BY total_wickets DESC
        """)

        # Toss analysis

        toss_rows = fetch_all("""
            SELECT
                toss_decision,
                COUNT(*) AS total_matches,
                SUM(
                    CASE WHEN winner = toss_winner
                    THEN 1 ELSE 0 END
                ) AS toss_wins
            FROM matches
            WHERE toss_decision IS NOT NULL
              AND toss_winner IS NOT NULL
              AND winner IS NOT NULL
              AND winner != ''
            GROUP BY toss_decision
        """)

        # Chasing vs defending

        result_rows = fetch_all("""
            SELECT
                m.winner,
                first_innings.first_innings_team
            FROM matches m
            INNER JOIN (
                SELECT
                    match_id,
                    MIN(batting_team) AS first_innings_team
                FROM deliveries
                WHERE innings = 1
                  AND batting_team IS NOT NULL
                GROUP BY match_id
            ) first_innings
            ON m.match_id = first_innings.match_id
            WHERE m.winner IS NOT NULL
              AND m.winner != ''
        """)

        defending_wins = 0
        chasing_wins = 0

        for row in result_rows:
            winner = normalize_team(row["winner"])
            first_team = normalize_team(
                row["first_innings_team"]
            )

            if winner == first_team:
                defending_wins += 1
            else:
                chasing_wins += 1

        # Final response

        return jsonify({
            "status": "success",

            "stats": {
                "total_matches": int(stats["total_matches"]),
                "total_deliveries": int(stats["total_deliveries"]),
                "total_seasons": int(stats["total_seasons"]),
                "total_teams": len(unique_teams)
            },

            "season_chart": {
                "labels": season_labels,
                "values": season_values
            },

            "team_chart": {
                "labels": [x[0] for x in sorted_wins],
                "values": [x[1] for x in sorted_wins]
            },

            "runs_chart": {
                "labels": run_seasons,
                "first_innings": [
                    runs_lookup[s][1] for s in run_seasons
                ],
                "second_innings": [
                    runs_lookup[s][2] for s in run_seasons
                ]
            },

            "wicket_chart": {
                "labels": [
                    row["wicket_type"].replace("_", " ").title()
                    for row in wicket_rows
                ],
                "values": [
                    int(row["total_wickets"])
                    for row in wicket_rows
                ]
            },

            "toss_chart": {
                "labels": [
                    str(row["toss_decision"]).title()
                    for row in toss_rows
                ],
                "win_rates": [
                    round(
                        int(row["toss_wins"] or 0) /
                        int(row["total_matches"]) * 100, 2
                    )
                    for row in toss_rows
                ],
                "total_matches": [
                    int(row["total_matches"])
                    for row in toss_rows
                ],
                "toss_wins": [
                    int(row["toss_wins"] or 0)
                    for row in toss_rows
                ]
            },

            "chasing_chart": {
                "labels": ["Defending", "Chasing"],
                "values": [defending_wins, chasing_wins]
            }
        })

    except Exception as error:
        app.logger.exception("Dashboard data error")

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ============================================================
# PLAYERS API
# ============================================================

@app.route("/api/players")
def players_data():

    try:
        search = request.args.get("search", "").strip()

        # Batting statistics

        batting_rows = fetch_all("""
            SELECT
                striker AS player,
                SUM(COALESCE(runs_off_bat, 0)) AS runs,
                SUM(
                    CASE WHEN COALESCE(wides, 0) = 0
                    THEN 1 ELSE 0 END
                ) AS balls_faced,
                SUM(
                    CASE WHEN runs_off_bat = 4
                              AND COALESCE(non_boundary, 0) = 0
                    THEN 1 ELSE 0 END
                ) AS fours,
                SUM(
                    CASE WHEN runs_off_bat = 6
                              AND COALESCE(non_boundary, 0) = 0
                    THEN 1 ELSE 0 END
                ) AS sixes
            FROM deliveries
            WHERE striker IS NOT NULL
            GROUP BY striker
        """)

        dismissal_rows = fetch_all("""
            SELECT
                player_dismissed AS player,
                COUNT(*) AS dismissals
            FROM deliveries
            WHERE player_dismissed IS NOT NULL
              AND player_dismissed != ''
            GROUP BY player_dismissed
        """)

        dismissals = {
            row["player"]: int(row["dismissals"])
            for row in dismissal_rows
        }

        batting = []

        for row in batting_rows:
            player = row["player"]
            runs = int(row["runs"] or 0)
            balls = int(row["balls_faced"] or 0)
            outs = dismissals.get(player, 0)

            batting.append({
                "player": player,
                "runs": runs,
                "balls": balls,
                "dismissals": outs,
                "average": round(runs / outs, 2) if outs else None,
                "strike_rate": round(
                    runs / balls * 100, 2
                ) if balls else 0,
                "fours": int(row["fours"] or 0),
                "sixes": int(row["sixes"] or 0)
            })

        batting.sort(
            key=lambda x: x["runs"],
            reverse=True
        )

        # Bowling statistics

        bowling_rows = fetch_all("""
            SELECT
                bowler AS player,
                SUM(
                    COALESCE(runs_off_bat, 0) +
                    COALESCE(wides, 0) +
                    COALESCE(noballs, 0) +
                    COALESCE(penalty, 0)
                ) AS runs_conceded,
                SUM(
                    CASE
                        WHEN COALESCE(wides, 0) = 0
                         AND COALESCE(noballs, 0) = 0
                        THEN 1 ELSE 0
                    END
                ) AS legal_balls,
                SUM(
                    CASE
                        WHEN wicket_type IS NOT NULL
                         AND wicket_type != ''
                         AND LOWER(wicket_type) NOT IN (
                            'run out',
                            'retired hurt',
                            'obstructing the field',
                            'retired out'
                         )
                        THEN 1 ELSE 0
                    END
                ) AS wickets
            FROM deliveries
            WHERE bowler IS NOT NULL
            GROUP BY bowler
        """)

        bowling = []

        for row in bowling_rows:
            balls = int(row["legal_balls"] or 0)
            runs = int(row["runs_conceded"] or 0)
            wickets = int(row["wickets"] or 0)

            overs = round(balls / 6, 1)

            bowling.append({
                "player": row["player"],
                "runs_conceded": runs,
                "legal_balls": balls,
                "overs": overs,
                "wickets": wickets,
                "economy": round(
                    runs / (balls / 6), 2
                ) if balls else 0,
                "average": round(
                    runs / wickets, 2
                ) if wickets else None
            })

        bowling.sort(
            key=lambda x: x["wickets"],
            reverse=True
        )

        # Search filter

        if search:
            batting = [
                p for p in batting
                if search.lower() in p["player"].lower()
            ]

            bowling = [
                p for p in bowling
                if search.lower() in p["player"].lower()
            ]

        return jsonify({
            "status": "success",
            "batting": batting[:100],
            "bowling": bowling[:100],
            "top_run_scorers": batting[:10],
            "top_wicket_takers": bowling[:10]
        })

    except Exception as error:
        app.logger.exception("Players API error")

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ============================================================
# VENUES API
# ============================================================

@app.route("/api/venues")
def venues_data():

    try:
        venue_rows = fetch_all("""
            SELECT
                venue,
                COUNT(DISTINCT match_id) AS matches_played,
                SUM(
                    COALESCE(runs_off_bat, 0) +
                    COALESCE(extras, 0)
                ) AS total_runs,
                COUNT(DISTINCT season) AS seasons_hosted
            FROM deliveries
            WHERE venue IS NOT NULL
              AND venue != ''
            GROUP BY venue
            ORDER BY matches_played DESC
        """)

        innings_rows = fetch_all("""
            SELECT
                venue,
                AVG(innings_runs) AS average_first_innings
            FROM (
                SELECT
                    venue,
                    match_id,
                    SUM(
                        COALESCE(runs_off_bat, 0) +
                        COALESCE(extras, 0)
                    ) AS innings_runs
                FROM deliveries
                WHERE innings = 1
                  AND venue IS NOT NULL
                GROUP BY venue, match_id
            ) AS first_scores
            GROUP BY venue
        """)

        average_lookup = {
            row["venue"]: round(
                float(row["average_first_innings"] or 0), 2
            )
            for row in innings_rows
        }

        venues = []

        for row in venue_rows:
            matches = int(row["matches_played"] or 0)
            total_runs = int(row["total_runs"] or 0)

            venues.append({
                "venue": row["venue"],
                "matches": matches,
                "total_runs": total_runs,
                "average_runs_per_match": round(
                    total_runs / matches, 2
                ) if matches else 0,
                "average_first_innings": average_lookup.get(
                    row["venue"], 0
                ),
                "seasons_hosted": int(row["seasons_hosted"] or 0)
            })

        return jsonify({
            "status": "success",
            "total_venues": len(venues),
            "venues": venues,
            "top_venues": venues[:10],
            "highest_scoring_venues": sorted(
                venues,
                key=lambda x: x["average_first_innings"],
                reverse=True
            )[:10]
        })

    except Exception as error:
        app.logger.exception("Venues API error")

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ============================================================
# TEAMS API
# ============================================================

@app.route("/api/teams")
def teams_data():

    try:
        match_rows = fetch_all("""
            SELECT teams, winner
            FROM matches
            WHERE teams IS NOT NULL
        """)

        team_stats = {}

        for row in match_rows:
            teams = parse_teams(row["teams"])
            winner = normalize_team(row["winner"])

            for team in teams:
                if team not in team_stats:
                    team_stats[team] = {
                        "team": team,
                        "matches": 0,
                        "wins": 0
                    }

                team_stats[team]["matches"] += 1

                if winner and winner == team:
                    team_stats[team]["wins"] += 1

        teams = []

        for item in team_stats.values():
            matches = item["matches"]
            wins = item["wins"]

            item["losses"] = max(
                matches - wins, 0
            )

            item["win_percentage"] = round(
                wins / matches * 100, 2
            ) if matches else 0

        teams.sort(
            key=lambda x: x["wins"],
            reverse=True
        )

        return jsonify({
            "status": "success",
            "total_teams": len(teams),
            "teams": teams
        })

    except Exception as error:
        app.logger.exception("Teams API error")

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ============================================================
# MATCH ANALYSIS API
# ============================================================

@app.route("/api/match-analysis")
def match_analysis_data():

    try:
        # Match results

        result_rows = fetch_all("""
            SELECT
                CASE
                    WHEN winner_runs IS NOT NULL
                         AND winner_runs > 0
                    THEN 'Won by Runs'
                    WHEN winner_wickets IS NOT NULL
                         AND winner_wickets > 0
                    THEN 'Won by Wickets'
                    WHEN super_over = 'yes'
                    THEN 'Super Over'
                    WHEN outcome IS NOT NULL
                    THEN outcome
                    ELSE 'Other'
                END AS result_type,
                COUNT(*) AS total
            FROM matches
            WHERE winner IS NOT NULL
              AND winner != ''
            GROUP BY result_type
            ORDER BY total DESC
        """)

        # Phase analysis

        phase_rows = fetch_all("""
            SELECT
                CASE
                    WHEN FLOOR(ball) < 6 THEN 'Powerplay'
                    WHEN FLOOR(ball) < 15 THEN 'Middle Overs'
                    ELSE 'Death Overs'
                END AS phase,

                SUM(
                    COALESCE(runs_off_bat, 0) +
                    COALESCE(extras, 0)
                ) AS total_runs,

                SUM(
                    CASE
                        WHEN wicket_type IS NOT NULL
                         AND wicket_type != ''
                         AND LOWER(wicket_type) != 'retired hurt'
                        THEN 1 ELSE 0
                    END
                ) AS total_wickets,

                SUM(
                    CASE
                        WHEN COALESCE(wides, 0) = 0
                         AND COALESCE(noballs, 0) = 0
                        THEN 1 ELSE 0
                    END
                ) AS legal_balls

            FROM deliveries
            WHERE innings IN (1, 2)
              AND ball IS NOT NULL
              AND FLOOR(ball) < 20
            GROUP BY phase
        """)

        phase_lookup = {
            row["phase"]: row
            for row in phase_rows
        }

        phase_order = [
            "Powerplay",
            "Middle Overs",
            "Death Overs"
        ]

        phase_data = []

        for phase in phase_order:
            row = phase_lookup.get(phase, {})

            runs = int(row.get("total_runs") or 0)
            wickets = int(row.get("total_wickets") or 0)
            balls = int(row.get("legal_balls") or 0)

            phase_data.append({
                "phase": phase,
                "runs": runs,
                "wickets": wickets,
                "legal_balls": balls,
                "run_rate": round(
                    runs / (balls / 6), 2
                ) if balls else 0
            })

        # Toss decision

        toss_rows = fetch_all("""
            SELECT
                toss_decision,
                COUNT(*) AS total_matches,
                SUM(
                    CASE WHEN winner = toss_winner
                    THEN 1 ELSE 0 END
                ) AS toss_winner_wins
            FROM matches
            WHERE toss_decision IS NOT NULL
              AND toss_winner IS NOT NULL
              AND winner IS NOT NULL
              AND winner != ''
            GROUP BY toss_decision
        """)

        # Chasing vs defending

        chasing_rows = fetch_all("""
            SELECT
                m.winner,
                fi.first_innings_team
            FROM matches m
            INNER JOIN (
                SELECT
                    match_id,
                    MIN(batting_team) AS first_innings_team
                FROM deliveries
                WHERE innings = 1
                  AND batting_team IS NOT NULL
                GROUP BY match_id
            ) fi ON m.match_id = fi.match_id
            WHERE m.winner IS NOT NULL
              AND m.winner != ''
        """)

        defending = 0
        chasing = 0

        for row in chasing_rows:
            if normalize_team(row["winner"]) == normalize_team(
                row["first_innings_team"]
            ):
                defending += 1
            else:
                chasing += 1

        return jsonify({
            "status": "success",

            "results_chart": {
                "labels": [
                    row["result_type"] for row in result_rows
                ],
                "values": [
                    int(row["total"]) for row in result_rows
                ]
            },

            "phase_chart": {
                "labels": phase_order,
                "runs": [
                    item["runs"] for item in phase_data
                ],
                "wickets": [
                    item["wickets"] for item in phase_data
                ],
                "run_rates": [
                    item["run_rate"] for item in phase_data
                ]
            },

            "phase_details": phase_data,

            "toss_chart": {
                "labels": [
                    str(row["toss_decision"]).title()
                    for row in toss_rows
                ],
                "matches": [
                    int(row["total_matches"])
                    for row in toss_rows
                ],
                "wins": [
                    int(row["toss_winner_wins"] or 0)
                    for row in toss_rows
                ]
            },

            "chasing_chart": {
                "labels": ["Defending", "Chasing"],
                "values": [defending, chasing]
            }
        })

    except Exception as error:
        app.logger.exception("Match analysis API error")

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":
    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
