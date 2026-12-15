from pathlib import Path
import duckdb
from tabulate import tabulate


def parse_csvs(con: duckdb.DuckDBPyConnection, YYYY: str, MM: str, DD: str):
    """
    Move trips.csv and stop_times.csv into temp db
    """
    trips_path = (
        Path(__file__).parents[2] / "raw" / f"subwaydatanyc_{YYYY}-{MM}-{DD}_trips.csv"
    )
    stop_times_path = (
        Path(__file__).parents[2]
        / "raw"
        / f"subwaydatanyc_{YYYY}-{MM}-{DD}_stop_times.csv"
    )

    # define table schemas
    schema_path = Path(__file__).parents[1] / "sql" / "phase_1_1_create_tables.sql"
    con.execute(schema_path.read_text())
    # clear tables
    con.execute("DELETE FROM trips_raw")
    con.execute("DELETE FROM stop_times_raw")
    # import trips.csv
    con.execute(
        """
                INSERT INTO trips_raw
                SELECT * FROM read_csv(?, header = true)
                """,
        [str(trips_path)],
    )
    # import stop_times.csv
    con.execute(
        """
                INSERT INTO stop_times_raw
                SELECT * FROM read_csv(?, header = true)
                """,
        [str(stop_times_path)],
    )

    # check for duplicate entries
    result = con.execute("""
                            SELECT COUNT(*)
                            FROM (
                                SELECT trip_uid, stop_id
                                FROM stop_times_raw
                                GROUP BY trip_uid, stop_id
                                HAVING COUNT(*) > 1
                            )
                            """).fetchone()
    duplicates = result[0] if result else 0
    # report duplicates if found
    if duplicates:
        raise ValueError(f"found {duplicates} duplicate trip_uid/stop_id pairs")
        # report num records imported

    result = con.execute("SELECT COUNT(*) FROM trips_raw").fetchone()
    trips_count = result[0] if result else 0

    result = con.execute("SELECT COUNT(*) FROM stop_times_raw").fetchone()
    stop_times_count = result[0] if result else 0

    print(f"Trips imported: {trips_count}")
    print(f"Stop times imported: {stop_times_count}")

    # join stop times and trips
    # train_stop_raw is created
    join_path = Path(__file__).parents[1] / "sql" / "phase_1_2_join.sql"
    # clear train stops raw table
    con.execute("DROP TABLE IF EXISTS train_stops_raw")
    con.execute(join_path.read_text())

    # verify join (no all trips match stop_times)
    result = con.execute("""
                SELECT COUNT(*)
                FROM stop_times_raw st
                LEFT JOIN trips_raw t
                    ON st.trip_uid = t.trip_uid
                WHERE t.trip_uid IS NULL;
                """).fetchone()
    unmatched_stop_times = result[0] if result else 0
    print(f"Unmatched stop_times: {unmatched_stop_times}")


def generate_metrics(con: duckdb.DuckDBPyConnection):
    """
    Phase 2: generate metrics
    """
    # clear train_stop_metrics table
    con.execute("DROP TABLE IF EXISTS train_stop_metrics")
    table_path = Path(__file__).parents[1] / "sql" / "phase_2_1_metrics_schema.sql"
    con.execute(table_path.read_text())
    print("Created metrics, first 5 rows:")

    # print results
    result = con.execute(
        "SELECT route_id, direction_id, stop_id, headway_before, dwell_time FROM train_stop_metrics LIMIT 5"
    ).fetchall()
    columns = [desc[0] for desc in con.description]

    print(tabulate(result, headers=columns, tablefmt="rounded_grid"))

    shortest = con.execute("""
        SELECT route_id, direction_id, stop_id, headway_before, dwell_time
        FROM train_stop_metrics
        WHERE dwell_time IS NOT NULL
        ORDER BY dwell_time ASC
        LIMIT 5
    """).fetchall()

    longest = con.execute("""
        SELECT route_id, direction_id, stop_id, headway_before, dwell_time
        FROM train_stop_metrics
        WHERE dwell_time IS NOT NULL
        ORDER BY dwell_time DESC
        LIMIT 5
    """).fetchall()

    columns = ["Route", "Direction", "Stop", "Headway (s)", "Dwell (s)"]

    print("SHORTEST DWELL TIMES")
    print(tabulate(shortest, headers=columns, tablefmt="rounded_grid"))

    print("\nLONGEST DWELL TIMES")
    print(tabulate(longest, headers=columns, tablefmt="rounded_grid"))


def process_single_file(YYYY: str, MM: str, DD: str):
    """
    this function is the russo bros
    it orchestrates from raw to metrics
    then creates actual neon db user-facing data

    phase 1: from raw to staging duckdb
    phase 2: generate metrics
    phase 3: not done yet
    """
    staging_db_path = Path(__file__).parents[2] / "processed" / "staging.duckdb"

    with duckdb.connect(database=staging_db_path) as con:
        # phase 1: take csv files and
        parse_csvs(con, YYYY, MM, DD)
        con.execute("CHECKPOINT;")  # commit changes to the database
        # phase 2: generate metrics
        generate_metrics(con)
        con.execute("CHECKPOINT;")  # commit changes to the database

        # print other stuff
        result = con.execute("""
                    SELECT COUNT(*) FROM (
                SELECT DISTINCT route_id, direction_id, stop_id
                FROM train_stops_raw
            );""").fetchone()
        print(f"Unique route/direction/stop combinations: {result[0] if result else 0}")


if __name__ == "__main__":
    process_single_file("2026", "11", "27")
