
import os

import psycopg2
from dotenv import load_dotenv


# Load environment variables from project .env
load_dotenv()


def get_db_connection():
    """
    Create and return a PostgreSQL database connection.
    """

    connection = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5433"),
        database=os.getenv("ETL_DB_NAME", "ecommerce_etl"),
        user=os.getenv("POSTGRES_USER", "airflow"),
        password=os.getenv("POSTGRES_PASSWORD", "local_dev_password_2026")
    )

    return connection
