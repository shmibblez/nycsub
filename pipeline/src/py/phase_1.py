from pathlib import Path
import duckdb


def populate_temp_db(YYYY: str, MM: str, DD: str):
    """
    Move trips.csv and stop_times.csv into temp db
    """
    with duckdb.connect(database=":memory:") as con:
        trips_path = (
            Path(__file__).parents[2]
            / "raw"
            / f"subwaydatanyc_{YYYY}-{MM}-{DD}_trips.csv"
        )
        stop_times_path = (
            Path(__file__).parents[2]
            / "raw"
            / f"subwaydatanyc_{YYYY}-{MM}-{DD}_stop_times.csv"
        )

        # define table schemas
        schema_path = Path(__file__).parents[1] / "sql" / "phase_1.sql"
        con.execute(schema_path.read_text())
        # clear tables
        con.execute("DELETE FROM daily_trips")
        con.execute("DELETE FROM daily_stop_times")
        # import trips.csv
        con.execute(
            """
                    INSERT INTO daily_trips
                    SELECT * FROM read_csv(?, header = true)
                    """,
            [str(trips_path)],
        )
        # import stop_times.csv
        con.execute(
            """
                    INSERT INTO daily_stop_times
                    SELECT * FROM read_csv(?, header = true)
                    """,
            [str(stop_times_path)],
        )

        # check for duplicate entries
        result = con.execute("""
                                SELECT COUNT(*)
                                FROM (
                                    SELECT trip_uid, stop_id
                                    FROM daily_stop_times
                                    GROUP BY trip_uid, stop_id
                                    HAVING COUNT(*) > 1
                                )
                                """).fetchone()
        duplicates = result[0] if result else 0
        # report duplicates if found
        if duplicates:
            raise ValueError(f"found {duplicates} duplicate trip_uid/stop_id pairs")
            # report num records imported

        result = con.execute("SELECT COUNT(*) FROM daily_trips").fetchone()
        trips_count = result[0] if result else 0

        result = con.execute("SELECT COUNT(*) FROM daily_stop_times").fetchone()
        stop_times_count = result[0] if result else 0

        print(f"Trips imported: {trips_count}")
        print(f"Stop times imported: {stop_times_count}")
        
        # left off here, run phase_1_join.sql and verification scripts after to verify


if __name__ == "__main__":
    populate_temp_db("2026", "11", "28")
