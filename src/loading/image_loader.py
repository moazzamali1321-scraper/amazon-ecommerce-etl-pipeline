
from src.database.connection import get_db_connection


def load_product_images(records):
    """
    Load product images into PostgreSQL.

    Each record should contain:
        asin
        image_urls
    """

    if not records:
        print("No image records available.")
        return 0

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        insert_query = """
            INSERT INTO product_images (
                product_id,
                image_url,
                image_position
            )
            VALUES (%s, %s, %s)
            ON CONFLICT (product_id, image_url)
            DO NOTHING;
        """

        loaded_count = 0

        for record in records:

            asin = record.get("asin")
            image_urls = record.get("image_urls") or []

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

            image_records = [
                (product_id, image_url, position)
                for position, image_url in enumerate(
                    image_urls, start=1
                )
                if image_url
            ]

            if image_records:
                cursor.executemany(
                    insert_query,
                    image_records
                )

                loaded_count += cursor.rowcount

        connection.commit()

        print(f"Product images loaded: {loaded_count}")

        return loaded_count

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
