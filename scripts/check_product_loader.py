
import pandas as pd

from src.loading.product_loader import load_products
from src.database.connection import get_db_connection


TEST_ASIN = "B0TEST0001"


def check_product_loader():

    df = pd.DataFrame([
        {
            "asin": TEST_ASIN,
            "title": "Temporary ETL Test Product",
            "description": "Temporary database loading test.",
            "category": "Sports",
            "price": 24.99,
            "rating": 4.5,
            "brand": "Test Brand",
            "thumbnail": None,
            "product_url": (
                "https://www.amazon.com/dp/" + TEST_ASIN
            ),
            "review_count": 1250,
            "availability": "In Stock",
            "currency": "USD",
            "scraped_at": pd.Timestamp.now(tz="UTC")
        }
    ])

    try:
        # Insert test product
        loaded_count = load_products(df)
        print(f"Loaded records: {loaded_count}")

        # Verify inserted record
        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT asin, title, price, rating
                FROM products
                WHERE asin = %s;
                """,
                (TEST_ASIN,)
            )

            result = cursor.fetchone()

            print("\nDatabase verification:")
            print(result)

            assert result is not None
            assert result[0] == TEST_ASIN
            assert result[1] == "Temporary ETL Test Product"

            cursor.close()

        finally:
            connection.close()

        print("\nDatabase insertion verified successfully!")

    finally:
        # Remove temporary test product
        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM products WHERE asin = %s;",
                (TEST_ASIN,)
            )

            connection.commit()
            cursor.close()

            print("Temporary test record cleaned up.")

        finally:
            connection.close()


if __name__ == "__main__":
    check_product_loader()
