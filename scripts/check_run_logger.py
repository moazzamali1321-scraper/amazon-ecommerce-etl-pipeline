
from src.database.run_logger import (
    start_etl_run,
    finish_etl_run
)

from src.database.connection import get_db_connection


def check_run_logger():

    run_id = None

    try:
        # Start ETL run
        run_id = start_etl_run(
            source="amazon.com"
        )

        # Simulate a completed run
        finish_etl_run(
            run_id=run_id,
            status="success",
            records_extracted=10,
            records_loaded=8
        )

        # Verify database record
        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT
                    run_id,
                    status,
                    records_extracted,
                    records_loaded,
                    started_at,
                    finished_at
                FROM etl_run_logs
                WHERE run_id = %s;
                """,
                (run_id,)
            )

            result = cursor.fetchone()

            print("\nETL Run Database Record:")
            print(result)

            assert result is not None
            assert result[1] == "success"
            assert result[2] == 10
            assert result[3] == 8
            assert result[5] is not None

            cursor.close()

        finally:
            connection.close()

        print("\nETL run logging verified successfully!")

    finally:
        # Remove temporary test run
        if run_id is not None:

            connection = get_db_connection()

            try:
                cursor = connection.cursor()

                cursor.execute(
                    "DELETE FROM etl_run_logs WHERE run_id = %s;",
                    (run_id,)
                )

                connection.commit()
                cursor.close()

                print("Temporary ETL run log cleaned up.")

            finally:
                connection.close()


if __name__ == "__main__":
    check_run_logger()
