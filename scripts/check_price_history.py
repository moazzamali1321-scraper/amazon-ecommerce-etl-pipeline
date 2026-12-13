
import pandas as pd

from src.loading.product_loader import load_products
from src.loading.price_history_loader import load_price_history
from src.database.run_logger import start_etl_run, finish_etl_run
from src.database.connection import get_db_connection


TEST_ASIN = "B0TEST0003"


def check_price_history():

    run_id = None

    product_df = pd.DataFrame([
        {
            "asin": TEST_ASIN,
            "title": "Temporary Price History Test Product",
            "description": "Testing price history.",
            "category": "Sports",
            "price": 24.99,
            "rating": 4.5,
            "brand": "Test Brand",
            "thumbnail": None,
            "product_url": f"https://www.amazon.com/dp/{TEST_ASIN}",
            "review_count": 100,
            "availability": "In Stock",
            "currency": "USD",
            "scraped_at": pd.Timestamp.now(tz="UTC")
        }
    ])

    try:
        # Create ETL run
        run_id = start_etl_run(source="test")

        # Insert parent product
        load_products(product_df)

        # Insert two price snapshots
        price_records = [
            {
                "asin": TEST_ASIN,
                "price": 24.99,
                "currency": "USD"
            },
            {
                "asin": TEST_ASIN,
                "price": 19.99,
                "currency": "USD"
            }
        ]

        loaded_count = load_price_history(
            price_records,
            run_id=run_id
        )

        print(f"\nPrice history loaded: {loaded_count}")

        # Verify database records
        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT
                    p.asin,
                    ph.price,
                    ph.currency,
                    ph.run_id
                FROM products p
                JOIN product_price_history ph
                    ON p.product_id = ph.product_id
                WHERE p.asin = %s
                ORDER BY ph.history_id;
                """,
                (TEST_ASIN,)
            )

            results = cursor.fetchall()

            print("\nPrice history database records:")

            for row in results:
                print(row)

            assert len(results) == 2
            assert float(results[0][1]) == 24.99
            assert float(results[1][1]) == 19.99
            assert all(row[3] == run_id for row in results)

            cursor.close()

        finally:
            connection.close()

        finish_etl_run(
            run_id=run_id,
            status="success",
            records_extracted=1,
            records_loaded=1
        )

        print("\nPrice history verified successfully!")

    except Exception as error:

        if run_id is not None:
            finish_etl_run(
                run_id=run_id,
                status="failed",
                error_message=str(error)
            )

        raise

    finally:
        # Delete test product and its price history.
        # Foreign-key cascade removes price records.
        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM products WHERE asin = %s;",
                (TEST_ASIN,)
            )

            connection.commit()
            cursor.close()

            print("Temporary product and price history cleaned up.")

        finally:
            connection.close()

        # Remove the temporary ETL run log after the test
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

            finally:
                connection.close()


if __name__ == "__main__":
    check_price_history()
