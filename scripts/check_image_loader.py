
import pandas as pd

from src.loading.product_loader import load_products
from src.loading.image_loader import load_product_images
from src.database.connection import get_db_connection


TEST_ASIN = "B0TEST0002"


def check_image_loader():

    product_df = pd.DataFrame([
        {
            "asin": TEST_ASIN,
            "title": "Temporary Image Test Product",
            "description": "Testing multiple image loading.",
            "category": "Sports",
            "price": 19.99,
            "rating": 4.5,
            "brand": "Test Brand",
            "thumbnail": "https://example.com/image1.jpg",
            "product_url": f"https://www.amazon.com/dp/{TEST_ASIN}",
            "review_count": 100,
            "availability": "In Stock",
            "currency": "USD",
            "scraped_at": pd.Timestamp.now(tz="UTC")
        }
    ])

    image_records = [
        {
            "asin": TEST_ASIN,
            "image_urls": [
                "https://example.com/image1.jpg",
                "https://example.com/image2.jpg",
                "https://example.com/image3.jpg"
            ]
        }
    ]

    try:
        # First insert the parent product
        load_products(product_df)

        # Then insert its images
        loaded_images = load_product_images(image_records)

        print(f"\nImages loaded: {loaded_images}")

        # Verify images in PostgreSQL
        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT
                    p.asin,
                    pi.image_url,
                    pi.image_position
                FROM products p
                JOIN product_images pi
                    ON p.product_id = pi.product_id
                WHERE p.asin = %s
                ORDER BY pi.image_position;
                """,
                (TEST_ASIN,)
            )

            results = cursor.fetchall()

            print("\nDatabase image records:")

            for row in results:
                print(row)

            assert len(results) == 3
            assert results[0][2] == 1
            assert results[1][2] == 2
            assert results[2][2] == 3

            cursor.close()

        finally:
            connection.close()

        print("\nImage loading verified successfully!")

    finally:
        # Delete temporary product.
        # Its images are automatically deleted through ON DELETE CASCADE.
        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM products WHERE asin = %s;",
                (TEST_ASIN,)
            )

            connection.commit()
            cursor.close()

            print("Temporary product and images cleaned up.")

        finally:
            connection.close()


if __name__ == "__main__":
    check_image_loader()
