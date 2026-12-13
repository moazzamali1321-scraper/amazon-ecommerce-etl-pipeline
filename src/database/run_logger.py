
from src.database.connection import get_db_connection


def start_etl_run(source="amazon.com"):
    """
    Create a new ETL run log with running status.
    """

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO etl_run_logs (status, source)
            VALUES (%s, %s)
            RETURNING run_id;
            """,
            ("running", source)
        )

        run_id = cursor.fetchone()[0]

        connection.commit()
        cursor.close()

        print(f"ETL run started. Run ID: {run_id}")

        return run_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def finish_etl_run(
    run_id,
    status,
    records_extracted=0,
    records_loaded=0,
    error_message=None
):
    """
    Update ETL run with final status and execution details.
    """

    if status not in ("success", "failed"):
        raise ValueError("Status must be success or failed.")

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE etl_run_logs
            SET
                status = %s,
                finished_at = CURRENT_TIMESTAMP,
                records_extracted = %s,
                records_loaded = %s,
                error_message = %s
            WHERE run_id = %s;
            """,
            (
                status,
                records_extracted,
                records_loaded,
                error_message,
                run_id
            )
        )

        if cursor.rowcount == 0:
            raise ValueError(f"ETL run not found: {run_id}")

        connection.commit()
        cursor.close()

        print(f"ETL run {run_id} finished with status: {status}")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
