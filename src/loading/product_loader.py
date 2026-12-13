
import pandas as pd

from src.database.connection import get_db_connection


def load_products(df):
    """
    Insert or update validated products in PostgreSQL.

    Uses ASIN to identify existing products.
    """

    if df.empty:
        print("No products available for loading.")
        return 0

    insert_query = """
        INSERT INTO products (
            asin,
            title,
            description,
            category,
            price,
            rating,
            brand,
            thumbnail,
            product_url,
            review_count,
            availability,
            currency,
            scraped_at
        )
        VALUES (
            %(asin)s,
            %(title)s,
            %(description)s,
            %(category)s,
            %(price)s,
            %(rating)s,
            %(brand)s,
            %(thumbnail)s,
            %(product_url)s,
            %(review_count)s,
            %(availability)s,
            %(currency)s,
            %(scraped_at)s
        )
        ON CONFLICT (asin)
        DO UPDATE SET
            title = EXCLUDED.title,
            description = EXCLUDED.description,
            category = EXCLUDED.category,
            price = EXCLUDED.price,
            rating = EXCLUDED.rating,
            brand = EXCLUDED.brand,
            thumbnail = EXCLUDED.thumbnail,
            product_url = EXCLUDED.product_url,
            review_count = EXCLUDED.review_count,
            availability = EXCLUDED.availability,
            currency = EXCLUDED.currency,
            scraped_at = EXCLUDED.scraped_at,
            updated_at = CURRENT_TIMESTAMP;
    """

    records = df.to_dict(orient="records")

    def normalize_value(value):
        # Preserve lists, tuples and dictionaries
        if isinstance(value, (list, tuple, dict)):
            return value

        # Handle None
        if value is None:
            return None

        # Handle Pandas missing values
        if pd.isna(value):
            return None

        return value

    records = [
        {
            key: normalize_value(value)
            for key, value in record.items()
        }
        for record in records
    ]
    # Set default currency for products
    for record in records:
        record.setdefault("currency", "USD")
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.executemany(insert_query, records)

        loaded_count = cursor.rowcount

        connection.commit()

        cursor.close()

        print(f"Products loaded successfully: {loaded_count}")

        return loaded_count

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
