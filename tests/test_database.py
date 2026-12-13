
from src.database.connection import get_db_connection


def test_database_connection():

    connection = get_db_connection()

    try:
        assert connection is not None

        cursor = connection.cursor()

        cursor.execute("SELECT current_database();")

        database_name = cursor.fetchone()[0]

        print(f"\nConnected database: {database_name}")

        assert database_name == "ecommerce_etl"

        cursor.close()

    finally:
        connection.close()
