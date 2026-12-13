
from unittest.mock import patch

from src.pipeline import run_pipeline
from src.database.connection import get_db_connection
from src.database.run_logger import start_etl_run as real_start_etl_run


TEST_ASIN = "Z9PIPE0001"

SAMPLE_PRODUCT = {
    "asin": TEST_ASIN,
    "title": "Integration Test Stainless Steel Water Bottle",
    "brand": "Test Brand",
    "price": "$24.99",
    "rating": "4.5 out of 5 stars",
    "review_count": "120 ratings",
    "category": "Sports",
    "availability": "In Stock",
    "description": "Temporary product for pipeline integration testing.",
    "product_url": f"https://www.amazon.com/dp/{TEST_ASIN}",
    "thumbnail": "https://example.com/image1.jpg",
    "image_urls": [
        "https://example.com/image1.jpg",
        "https://example.com/image2.jpg"
    ]
}

run_ids = []


def tracked_start_etl_run(source="amazon.com"):
    run_id = real_start_etl_run(source)
    run_ids.append(run_id)
    return run_id


def check_existing_product():
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT 1 FROM products WHERE asin = %s",
                (TEST_ASIN,)
            )
            return cursor.fetchone() is not None
    finally:
        connection.close()


def verify_database(result):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            # Verify product
            cursor.execute(
                "SELECT product_id, title FROM products WHERE asin = %s",
                (TEST_ASIN,)
            )
            product = cursor.fetchone()

            assert product is not None, "Product not found in database"
            product_id = product[0]

            # Verify images
            cursor.execute(
                "SELECT COUNT(*) FROM product_images WHERE product_id = %s",
                (product_id,)
            )
            image_count = cursor.fetchone()[0]

            # Verify price history
            cursor.execute(
                """
                SELECT COUNT(*)
                FROM product_price_history
                WHERE product_id = %s AND run_id = %s
                """,
                (product_id, result["run_id"])
            )
            price_count = cursor.fetchone()[0]

            # Verify ETL run log
            cursor.execute(
                "SELECT status, records_extracted, records_loaded "
                "FROM etl_run_logs WHERE run_id = %s",
                (result["run_id"],)
            )
            run_log = cursor.fetchone()

            assert image_count == 2, f"Expected 2 images, found {image_count}"
            assert price_count == 1, f"Expected 1 price record, found {price_count}"
            assert run_log is not None, "ETL run log not found"
            assert run_log[0] == "success", f"Unexpected status: {run_log[0]}"

            print("\nDATABASE VERIFICATION")
            print("---------------------")
            print(f"Product: {product[1]}")
            print(f"Product ID: {product_id}")
            print(f"Images found: {image_count}")
            print(f"Price history records: {price_count}")
            print(f"ETL run status: {run_log[0]}")
            print(f"Records extracted: {run_log[1]}")
            print(f"Records loaded: {run_log[2]}")

    finally:
        connection.close()


def cleanup_test_data():
    if not run_ids:
        return

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            # Product deletion also removes its images and price history
            cursor.execute(
                "DELETE FROM products WHERE asin = %s",
                (TEST_ASIN,)
            )

            # Remove the temporary ETL run log
            cursor.execute(
                "DELETE FROM etl_run_logs WHERE run_id = %s",
                (run_ids[0],)
            )

        connection.commit()
        print("\nTemporary test data cleaned up.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def main():
    if check_existing_product():
        raise RuntimeError(
            f"Test ASIN {TEST_ASIN} already exists. "
            "Choose another test ASIN before running."
        )

    try:
        print("Starting database integration test...")

        with patch(
            "src.pipeline.run_extraction",
            return_value=[SAMPLE_PRODUCT]
        ), patch(
            "src.pipeline.start_etl_run",
            side_effect=tracked_start_etl_run
        ):
            result = run_pipeline()

        verify_database(result)

        print("\nINTEGRATION TEST PASSED")

    finally:
        cleanup_test_data()


if __name__ == "__main__":
    main()
