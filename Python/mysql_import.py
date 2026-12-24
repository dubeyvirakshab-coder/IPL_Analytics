
import pandas as pd
import mysql.connector
import json
import ast
import getpass
import math
from datetime import datetime, date

# ============================================================
#                 MYSQL DATABASE CONFIGURATION
# ============================================================

DB_HOST = "localhost"
DB_USER = "root"
DB_NAME = "ipl_analytics"
DB_PORT = 3306

MATCHES_FILE = "Dataset/processed/matches.csv"
DELIVERIES_FILE = "Dataset/processed/deliveries.csv"

BATCH_SIZE = 2000


# ============================================================
#                  DATA CONVERSION FUNCTIONS
# ============================================================

def convert_json(value, column_name):

    if pd.isna(value):
        return None

    text = str(value).strip()

    # The current registry column contains only "venues".
    # This is an incomplete metadata value, not valid registry data.
    if column_name == "registry" and text == "venues":
        return None

    try:
        parsed = json.loads(text)

    except json.JSONDecodeError:
        try:
            parsed = ast.literal_eval(text)

        except (ValueError, SyntaxError):
            raise ValueError(
                f"Could not convert {column_name} to JSON: {text}"
            )

    return json.dumps(parsed)


def clean_value(value):

    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.date()

    if isinstance(value, (datetime, date)):
        return value

    # Convert NumPy integer and floating-point values
    if hasattr(value, "item"):
        value = value.item()

    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            return None

    return value


# ============================================================
#                    DATABASE CONNECTION
# ============================================================

def connect_database():

    print("\nConnecting to MySQL...")

    password = getpass.getpass("Enter MySQL password: ")

    connection = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=password,
        database=DB_NAME,
        port=DB_PORT
    )

    print("MySQL connection successful!")

    return connection


# ============================================================
#                    LOAD CSV DATASETS
# ============================================================

def load_datasets():

    print("\nLoading CSV datasets...")

    matches = pd.read_csv(
        MATCHES_FILE,
        low_memory=False
    )

    deliveries = pd.read_csv(
        DELIVERIES_FILE,
        low_memory=False
    )

    print("\nDatasets loaded successfully!")

    print("Matches shape:", matches.shape)
    print("Deliveries shape:", deliveries.shape)

    return matches, deliveries


# ============================================================
#                  IMPORT MATCHES INTO MYSQL
# ============================================================

def import_matches(connection, matches):

    print("\n" + "=" * 60)
    print("                 IMPORTING MATCHES")
    print("=" * 60)

    columns = [
        "match_id",
        "balls_per_over",
        "teams",
        "team_type",
        "gender",
        "season",
        "date",
        "event",
        "match_type",
        "overs",
        "match_number",
        "venue",
        "city",
        "toss_winner",
        "toss_decision",
        "player_of_match",
        "match_referee",
        "target_overs",
        "target_runs",
        "winner",
        "winner_runs",
        "registry",
        "winner_wickets",
        "super_over",
        "outcome",
        "eliminator",
        "method"
    ]

    missing_columns = set(columns) - set(matches.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns in matches.csv: {missing_columns}"
        )

    matches = matches[columns].copy()

    # Convert date column
    matches["date"] = pd.to_datetime(
        matches["date"],
        errors="coerce"
    )

    records = []

    for _, row in matches.iterrows():

        teams_json = convert_json(
            row["teams"],
            "teams"
        )

        registry_json = convert_json(
            row["registry"],
            "registry"
        )

        record = []

        for column in columns:

            if column == "teams":
                record.append(teams_json)

            elif column == "registry":
                record.append(registry_json)

            else:
                record.append(clean_value(row[column]))

        records.append(tuple(record))

    placeholders = ", ".join(["%s"] * len(columns))

    query = f"""
        INSERT INTO matches (
            {", ".join(columns)}
        )
        VALUES ({placeholders})
    """

    cursor = connection.cursor()

    cursor.executemany(query, records)

    connection.commit()

    print("\nMatches imported successfully!")
    print("Total matches inserted:", cursor.rowcount)

    cursor.close()


# ============================================================
#                 IMPORT DELIVERIES INTO MYSQL
# ============================================================

def import_deliveries(connection, deliveries):

    print("\n" + "=" * 60)
    print("                IMPORTING DELIVERIES")
    print("=" * 60)

    columns = [
        "match_id",
        "season",
        "start_date",
        "venue",
        "innings",
        "ball",
        "actual_delivery",
        "batting_team",
        "bowling_team",
        "striker",
        "non_striker",
        "bowler",
        "runs_off_bat",
        "extras",
        "wides",
        "noballs",
        "byes",
        "legbyes",
        "penalty",
        "non_boundary",
        "wicket_type",
        "player_dismissed",
        "other_wicket_type",
        "other_player_dismissed",
        "fielder_1",
        "fielder_2",
        "fielder_3"
    ]

    missing_columns = set(columns) - set(deliveries.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns in deliveries.csv: {missing_columns}"
        )

    deliveries = deliveries[columns].copy()

    # Convert date column
    deliveries["start_date"] = pd.to_datetime(
        deliveries["start_date"],
        errors="coerce"
    )

    placeholders = ", ".join(["%s"] * len(columns))

    query = f"""
        INSERT INTO deliveries (
            {", ".join(columns)}
        )
        VALUES ({placeholders})
    """

    cursor = connection.cursor()

    total_rows = len(deliveries)

    for start in range(0, total_rows, BATCH_SIZE):

        end = min(start + BATCH_SIZE, total_rows)

        batch = deliveries.iloc[start:end]

        records = [
            tuple(clean_value(value) for value in row)
            for row in batch.itertuples(index=False, name=None)
        ]

        cursor.executemany(query, records)

        connection.commit()

        print(
            f"Imported {end:,} / {total_rows:,} deliveries"
        )

    print("\nDeliveries imported successfully!")

    cursor.close()


# ============================================================
#                    VERIFY DATABASE DATA
# ============================================================

def verify_import(connection):

    print("\n" + "=" * 60)
    print("                 IMPORT VERIFICATION")
    print("=" * 60)

    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM matches")
    match_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM deliveries")
    delivery_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM deliveries d
        LEFT JOIN matches m
        ON d.match_id = m.match_id
        WHERE m.match_id IS NULL
    """)

    orphan_count = cursor.fetchone()[0]

    print("\nDatabase verification results:")

    print("Total matches:", f"{match_count:,}")
    print("Total deliveries:", f"{delivery_count:,}")
    print("Orphan deliveries:", f"{orphan_count:,}")

    if orphan_count == 0:
        print("\nAll deliveries are linked to valid matches.")

    cursor.close()


# ============================================================
#                         MAIN FUNCTION
# ============================================================

def main():

    print("=" * 60)
    print("             IPL CSV TO MYSQL IMPORT")
    print("=" * 60)

    connection = None

    try:

        # Step 1: Load CSV files
        matches, deliveries = load_datasets()

        # Step 2: Connect to MySQL
        connection = connect_database()

        cursor = connection.cursor()

        # Step 3: Clear old records
        print("\nClearing existing database records...")

        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")

        cursor.execute("TRUNCATE TABLE deliveries")
        cursor.execute("TRUNCATE TABLE matches")

        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

        connection.commit()

        cursor.close()

        print("Existing records cleared successfully!")

        # Step 4: Import matches first
        import_matches(connection, matches)

        # Step 5: Import deliveries
        import_deliveries(connection, deliveries)

        # Step 6: Verify data
        verify_import(connection)

        print("\n" + "=" * 60)
        print("             IMPORT COMPLETED SUCCESSFULLY")
        print("=" * 60)

    except Exception as error:

        print("\nIMPORT FAILED!")
        print("Error:", error)

        if connection and connection.is_connected():
            connection.rollback()

    finally:

        if connection and connection.is_connected():

            connection.close()

            print("\nMySQL connection closed.")


# ============================================================
#                         RUN PROGRAM
# ============================================================

if __name__ == "__main__":
    main()
