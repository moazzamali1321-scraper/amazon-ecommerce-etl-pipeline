
from src.database.connection import get_db_connection


def load_price_history(records, run_id=None):
    """
    Save product price history in PostgreSQL.

    Each record should contain:
        asin
        price
        currency (optional)
        discount_percentage (optional)
    """

    if not records:
        print("No price history records available.")
        return 0

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        loaded_count = 0

        for record in records:

            asin = record.get("asin")
            price = record.get("price")

            # Price history requires a non-null price
            if price is None:
                continue

            # Find product_id using ASIN
            cursor.execute(
                """
                SELECT product_id
                FROM products
                WHERE asin = %s;
                """,
                (asin,)
            )

            result = cursor.fetchone()

            if result is None:
                print(f"Product not found: {asin}")
                continue

            product_id = result[0]

            cursor.execute(
                """
                INSERT INTO product_price_history (
                    product_id,
                    price,
                    discount_percentage,
                    currency,
                    run_id
                )
                VALUES (%s, %s, %s, %s, %s);
                """,
                (
                    product_id,
                    price,
                    record.get("discount_percentage"),
                    record.get("currency", "USD"),
                    run_id
                )
            )

            loaded_count += 1

        connection.commit()

        print(f"Price history records loaded: {loaded_count}")

        return loaded_count

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
