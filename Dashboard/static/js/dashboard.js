
// ============================================================
// IPL CRICKET ANALYTICS DASHBOARD
// ============================================================

const charts = {};

const COLORS = [
    "#8b5cf6", "#6366f1", "#3b82f6", "#0ea5e9",
    "#06b6d4", "#14b8a6", "#22c55e", "#84cc16",
    "#eab308", "#f97316", "#ec4899", "#a78bfa"
];


// ============================================================
// COMMON HELPERS
// ============================================================

function formatNumber(value) {
    return Number(value || 0).toLocaleString("en-IN");
}

function formatDecimal(value) {
    return value === null || value === undefined
        ? "—"
        : Number(value).toFixed(2);
}

function showError(message) {
    console.error(message);
}

async function getAPI(url) {
    const response = await fetch(url);

    if (!response.ok) {
        throw new Error(`API request failed: ${url}`);
    }

    const data = await response.json();

    if (data.status !== "success") {
        throw new Error(data.message || "API returned an error.");
    }

    return data;
}


// ============================================================
// CHART HELPERS
// ============================================================

function commonOptions() {
    return {
        responsive: true,
        maintainAspectRatio: false,

        plugins: {
            legend: {
                labels: {
                    color: "#cbd5e1",
                    usePointStyle: true,
                    padding: 18
                }
            },

            tooltip: {
                backgroundColor: "#10172a",
                titleColor: "#ffffff",
                bodyColor: "#cbd5e1",
                borderColor: "#34415c",
                borderWidth: 1
            }
        },

        scales: {
            x: {
                ticks: {
                    color: "#929db3"
                },
                grid: {
                    color: "rgba(255,255,255,0.04)"
                }
            },

            y: {
                beginAtZero: true,
                ticks: {
                    color: "#929db3",
                    precision: 0
                },
                grid: {
                    color: "rgba(255,255,255,0.06)"
                }
            }
        }
    };
}

function doughnutOptions() {
    return {
        responsive: true,
        maintainAspectRatio: false,

        plugins: {
            legend: {
                position: "bottom",
                labels: {
                    color: "#cbd5e1",
                    padding: 16,
                    usePointStyle: true
                }
            },

            tooltip: commonOptions().plugins.tooltip
        }
    };
}

function createChart(id, type, data, options = {}) {
    const canvas = document.getElementById(id);

    if (!canvas) {
        console.error("Canvas not found:", id);
        return;
    }

    if (charts[id]) {
        charts[id].destroy();
    }

    charts[id] = new Chart(canvas, {
        type,
        data,
        options
    });
}

function createHorizontalBarChart(id, labels, values, label) {
    createChart(
        id,
        "bar",
        {
            labels,
            datasets: [{
                label,
                data: values,
                backgroundColor: COLORS,
                borderRadius: 6,
                borderSkipped: false
            }]
        },
        {
            ...commonOptions(),
            indexAxis: "y",

            plugins: {
                ...commonOptions().plugins,
                legend: {
                    display: false
                }
            },

            scales: {
                x: {
                    beginAtZero: true,
                    ticks: {
                        color: "#929db3",
                        precision: 0
                    },
                    grid: {
                        color: "rgba(255,255,255,0.06)"
                    }
                },
                y: {
                    ticks: {
                        color: "#cbd5e1"
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    );
}


// ============================================================
// SIDEBAR NAVIGATION
// ============================================================

const sectionTitles = {
    "overview": "Dashboard Overview",
    "team-section": "Team Analytics",
    "player-section": "Player Analytics",
    "match-section": "Match Analysis",
    "venue-section": "Venue Analytics"
};

document.querySelectorAll(".nav-item").forEach(link => {
    link.addEventListener("click", event => {
        event.preventDefault();

        const targetId = link.dataset.section;

        document.querySelectorAll(".dashboard-section")
            .forEach(section => {
                section.classList.remove("active-section");
            });

        document.querySelectorAll(".nav-item")
            .forEach(item => {
                item.classList.remove("active");
            });

        const target = document.getElementById(targetId);

        if (target) {
            target.classList.add("active-section");
        }

        link.classList.add("active");

        document.getElementById("pageTitle").textContent =
            sectionTitles[targetId] || "IPL Analytics";

        // Resize visible charts after changing sections.
        setTimeout(() => {
            Object.values(charts).forEach(chart => chart.resize());
        }, 100);
    });
});


// ============================================================
// 1. OVERVIEW DASHBOARD
// ============================================================

async function loadDashboard() {
    try {
        const data = await getAPI("/api/dashboard-data");

        document.getElementById("totalMatches").textContent =
            formatNumber(data.stats.total_matches);

        document.getElementById("totalDeliveries").textContent =
            formatNumber(data.stats.total_deliveries);

        document.getElementById("totalSeasons").textContent =
            formatNumber(data.stats.total_seasons);

        document.getElementById("totalTeams").textContent =
            formatNumber(data.stats.total_teams);

        createChart(
            "seasonChart",
            "line",
            {
                labels: data.season_chart.labels,
                datasets: [{
                    label: "Total Matches",
                    data: data.season_chart.values,
                    borderColor: "#9b7aff",
                    backgroundColor: "rgba(139, 92, 246, 0.18)",
                    fill: true,
                    tension: 0.35,
                    pointRadius: 4,
                    pointHoverRadius: 7
                }]
            },
            {
                ...commonOptions(),
                plugins: {
                    ...commonOptions().plugins,
                    legend: { display: false }
                }
            }
        );

        createHorizontalBarChart(
            "teamChart",
            data.team_chart.labels,
            data.team_chart.values,
            "Total Wins"
        );

        createChart(
            "runsChart",
            "bar",
            {
                labels: data.runs_chart.labels,
                datasets: [
                    {
                        label: "First Innings",
                        data: data.runs_chart.first_innings,
                        backgroundColor: "#8b5cf6",
                        borderRadius: 4
                    },
                    {
                        label: "Second Innings",
                        data: data.runs_chart.second_innings,
                        backgroundColor: "#06b6d4",
                        borderRadius: 4
                    }
                ]
            },
            commonOptions()
        );

        createChart(
            "wicketChart",
            "doughnut",
            {
                labels: data.wicket_chart.labels,
                datasets: [{
                    data: data.wicket_chart.values,
                    backgroundColor: COLORS,
                    borderColor: "#151e32",
                    borderWidth: 3,
                    hoverOffset: 8
                }]
            },
            doughnutOptions()
        );

        createChart(
            "tossChart",
            "bar",
            {
                labels: data.toss_chart.labels,
                datasets: [{
                    label: "Toss Winner Match Win Rate (%)",
                    data: data.toss_chart.win_rates,
                    backgroundColor: ["#8b5cf6", "#06b6d4"],
                    borderRadius: 7
                }]
            },
            {
                ...commonOptions(),
                scales: {
                    x: {
                        ticks: { color: "#cbd5e1" },
                        grid: { display: false }
                    },
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            color: "#929db3",
                            callback: value => value + "%"
                        },
                        grid: {
                            color: "rgba(255,255,255,0.06)"
                        }
                    }
                },
                plugins: {
                    ...commonOptions().plugins,
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            afterLabel: context => {
                                const i = context.dataIndex;
                                return [
                                    "Toss winner wins: " +
                                        data.toss_chart.toss_wins[i],
                                    "Decided matches: " +
                                        data.toss_chart.total_matches[i]
                                ];
                            }
                        }
                    }
                }
            }
        );

        createChart(
            "chasingChart",
            "doughnut",
            {
                labels: data.chasing_chart.labels,
                datasets: [{
                    data: data.chasing_chart.values,
                    backgroundColor: ["#8b5cf6", "#06b6d4"],
                    borderColor: "#151e32",
                    borderWidth: 3,
                    hoverOffset: 10
                }]
            },
            doughnutOptions()
        );

        console.log("Overview dashboard loaded.");

    } catch (error) {
        showError(error);
    }
}


// ============================================================
// 2. PLAYER ANALYTICS
// ============================================================

async function loadPlayers(search = "") {
    try {
        const url = "/api/players?search=" + encodeURIComponent(search);
        const data = await getAPI(url);

        const batting = data.batting || [];
        const bowling = data.bowling || [];

        // KPI cards

        if (!search) {
            document.getElementById("totalBatters").textContent =
                formatNumber(batting.length);

            document.getElementById("totalBowlers").textContent =
                formatNumber(bowling.length);

            const topBatter = data.top_run_scorers[0];
            const topBowler = data.top_wicket_takers[0];

            if (topBatter) {
                document.getElementById("topBatsmanName").textContent =
                    topBatter.player;

                document.getElementById("topBatsmanRuns").textContent =
                    formatNumber(topBatter.runs) + " career runs";
            }

            if (topBowler) {
                document.getElementById("topBowlerName").textContent =
                    topBowler.player;

                document.getElementById("topBowlerWickets").textContent =
                    formatNumber(topBowler.wickets) + " wickets";
            }
        }

        // Top batting chart

        const topBatters = batting.slice(0, 10);

        createHorizontalBarChart(
            "topBattersChart",
            topBatters.map(p => p.player),
            topBatters.map(p => p.runs),
            "Runs"
        );

        // Top bowling chart

        const topBowlers = bowling.slice(0, 10);

        createHorizontalBarChart(
            "topBowlersChart",
            topBowlers.map(p => p.player),
            topBowlers.map(p => p.wickets),
            "Wickets"
        );

        // Batting table

        const battingBody = document.getElementById("battingTableBody");

        battingBody.innerHTML = batting.map((player, index) => `
            <tr>
                <td class="table-rank">${index + 1}</td>
                <td class="table-player">${player.player}</td>
                <td>${formatNumber(player.runs)}</td>
                <td>${formatNumber(player.dismissals)}</td>
                <td>${formatDecimal(player.average)}</td>
                <td>${formatDecimal(player.strike_rate)}</td>
                <td>${formatNumber(player.fours)}</td>
                <td>${formatNumber(player.sixes)}</td>
            </tr>
        `).join("");

        // Bowling table

        const bowlingBody = document.getElementById("bowlingTableBody");

        bowlingBody.innerHTML = bowling.map((player, index) => `
            <tr>
                <td class="table-rank">${index + 1}</td>
                <td class="table-player">${player.player}</td>
                <td>${formatNumber(player.wickets)}</td>
                <td>${formatDecimal(player.overs)}</td>
                <td>${formatNumber(player.runs_conceded)}</td>
                <td>${formatDecimal(player.economy)}</td>
                <td>${formatDecimal(player.average)}</td>
            </tr>
        `).join("");

        if (!batting.length && !bowling.length) {
            battingBody.innerHTML =
                '<tr><td colspan="8">No players found.</td></tr>';

            bowlingBody.innerHTML =
                '<tr><td colspan="7">No players found.</td></tr>';
        }

    } catch (error) {
        showError(error);
    }
}


// Player search

let playerSearchTimer;

document.getElementById("playerSearch").addEventListener("input", event => {
    clearTimeout(playerSearchTimer);

    const search = event.target.value.trim();

    playerSearchTimer = setTimeout(() => {
        loadPlayers(search);
    }, 300);
});


// ============================================================
// 3. TEAM ANALYTICS
// ============================================================

async function loadTeams() {
    try {
        const data = await getAPI("/api/teams");
        const teams = data.teams || [];

        document.getElementById("teamCount").textContent =
            formatNumber(data.total_teams);

        const bestTeam = teams[0];

        if (bestTeam) {
            document.getElementById("bestTeamName").textContent =
                bestTeam.team;

            document.getElementById("bestTeamWins").textContent =
                formatNumber(bestTeam.wins) + " recorded wins";
        }

        createHorizontalBarChart(
            "teamWinsChart",
            teams.map(team => team.team),
            teams.map(team => team.wins),
            "Wins"
        );

        createHorizontalBarChart(
            "teamPercentageChart",
            teams.map(team => team.team),
            teams.map(team => team.win_percentage),
            "Win Percentage"
        );

        const body = document.getElementById("teamsTableBody");

        body.innerHTML = teams.map((team, index) => `
            <tr>
                <td class="table-rank">${index + 1}</td>
                <td class="table-player">${team.team}</td>
                <td>${formatNumber(team.matches)}</td>
                <td>${formatNumber(team.wins)}</td>
                <td>${formatNumber(team.losses)}</td>
                <td>${formatDecimal(team.win_percentage)}%</td>
            </tr>
        `).join("");

    } catch (error) {
        showError(error);
    }
}


// ============================================================
// 4. VENUE ANALYTICS
// ============================================================

async function loadVenues() {
    try {
        const data = await getAPI("/api/venues");
        const venues = data.venues || [];
        const topVenues = data.top_venues || [];
        const highestScoring = data.highest_scoring_venues || [];

        document.getElementById("totalVenues").textContent =
            formatNumber(data.total_venues);

        if (topVenues.length) {
            document.getElementById("mostHostedVenue").textContent =
                topVenues[0].venue;

            document.getElementById("mostHostedMatches").textContent =
                formatNumber(topVenues[0].matches) + " matches hosted";
        }

        if (highestScoring.length) {
            document.getElementById("highestVenueName").textContent =
                highestScoring[0].venue;

            document.getElementById("highestVenueAverage").textContent =
                formatDecimal(highestScoring[0].average_first_innings) +
                " average runs";
        }

        // Matches by venue

        createHorizontalBarChart(
            "venueMatchesChart",
            topVenues.map(v => v.venue),
            topVenues.map(v => v.matches),
            "Matches"
        );

        // Average first innings

        createHorizontalBarChart(
            "venueAverageChart",
            highestScoring.map(v => v.venue),
            highestScoring.map(v => v.average_first_innings),
            "Average First-Innings Runs"
        );

        // Venue table

        const body = document.getElementById("venuesTableBody");

        body.innerHTML = venues.map((venue, index) => `
            <tr>
                <td class="table-rank">${index + 1}</td>
                <td class="table-player">${venue.venue}</td>
                <td>${formatNumber(venue.matches)}</td>
                <td>${formatNumber(venue.total_runs)}</td>
                <td>${formatDecimal(venue.average_runs_per_match)}</td>
                <td>${formatDecimal(venue.average_first_innings)}</td>
                <td>${formatNumber(venue.seasons_hosted)}</td>
            </tr>
        `).join("");

    } catch (error) {
        showError(error);
    }
}


// ============================================================
// 5. MATCH ANALYSIS
// ============================================================

async function loadMatchAnalysis() {
    try {
        const data = await getAPI("/api/match-analysis");

        // Result types

        createChart(
            "resultsChart",
            "doughnut",
            {
                labels: data.results_chart.labels,
                datasets: [{
                    data: data.results_chart.values,
                    backgroundColor: COLORS,
                    borderColor: "#151e32",
                    borderWidth: 3
                }]
            },
            doughnutOptions()
        );

        // Chasing vs defending

        createChart(
            "matchChasingChart",
            "doughnut",
            {
                labels: data.chasing_chart.labels,
                datasets: [{
                    data: data.chasing_chart.values,
                    backgroundColor: ["#8b5cf6", "#06b6d4"],
                    borderColor: "#151e32",
                    borderWidth: 3
                }]
            },
            doughnutOptions()
        );

        // Phase runs

        createChart(
            "phaseRunsChart",
            "bar",
            {
                labels: data.phase_chart.labels,
                datasets: [{
                    label: "Runs Scored",
                    data: data.phase_chart.runs,
                    backgroundColor: ["#8b5cf6", "#3b82f6", "#06b6d4"],
                    borderRadius: 7
                }]
            },
            commonOptions()
        );

        // Phase wickets

        createChart(
            "phaseWicketsChart",
            "bar",
            {
                labels: data.phase_chart.labels,
                datasets: [{
                    label: "Wickets",
                    data: data.phase_chart.wickets,
                    backgroundColor: ["#8b5cf6", "#3b82f6", "#06b6d4"],
                    borderRadius: 7
                }]
            },
            commonOptions()
        );

        // Phase run rate

        createChart(
            "phaseRateChart",
            "bar",
            {
                labels: data.phase_chart.labels,
                datasets: [{
                    label: "Run Rate",
                    data: data.phase_chart.run_rates,
                    backgroundColor: ["#8b5cf6", "#3b82f6", "#06b6d4"],
                    borderRadius: 7
                }]
            },
            {
                ...commonOptions(),
                scales: {
                    x: {
                        ticks: { color: "#cbd5e1" },
                        grid: { display: false }
                    },
                    y: {
                        beginAtZero: true,
                        ticks: { color: "#929db3" },
                        grid: {
                            color: "rgba(255,255,255,0.06)"
                        }
                    }
                }
            }
        );

        // Phase details table

        const body = document.getElementById("phaseTableBody");

        body.innerHTML = data.phase_details.map(item => `
            <tr>
                <td class="table-player">${item.phase}</td>
                <td>${formatNumber(item.runs)}</td>
                <td>${formatNumber(item.wickets)}</td>
                <td>${formatNumber(item.legal_balls)}</td>
                <td>${formatDecimal(item.run_rate)}</td>
            </tr>
        `).join("");

    } catch (error) {
        showError(error);
    }
}


// ============================================================
// INITIALIZE ALL DASHBOARD SECTIONS
// ============================================================

async function initializeDashboard() {
    await Promise.all([
        loadDashboard(),
        loadPlayers(),
        loadTeams(),
        loadVenues(),
        loadMatchAnalysis()
    ]);

    console.log("All IPL dashboard sections loaded.");
}

document.addEventListener("DOMContentLoaded", initializeDashboard);
