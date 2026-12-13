
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd

from src.extraction.amazon_scraper import run_extraction
from src.transformation.transform import transform_products
from src.validation.validator import validate_products, save_rejected_records
from src.loading.product_loader import load_products
from src.loading.image_loader import load_product_images
from src.loading.price_history_loader import load_price_history
from src.database.run_logger import start_etl_run, finish_etl_run


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REJECTED_DIR = PROJECT_ROOT / "data" / "output" / "rejected"


def run_pipeline(product_limit=None):
    run_id = start_etl_run(source="amazon.com")

    records_extracted = 0
    records_loaded = 0

    try:
        # 1. Extract product data from Amazon
        print("\nSTEP 1: Extracting product data...")
        raw_records = run_extraction(
            product_limit=product_limit
        )

        records_extracted = len(raw_records)
        print(f"Extracted records: {records_extracted}")

        if not raw_records:
            raise ValueError("Extraction returned no product records.")

        # 2. Transform raw data using Pandas
        print("\nSTEP 2: Transforming product data...")
        transformed_df = transform_products(raw_records)

        # 3. Validate transformed records
        print("\nSTEP 3: Validating product data...")
        valid_df, rejected_df = validate_products(transformed_df)

        print(f"Valid records: {len(valid_df)}")
        print(f"Rejected records: {len(rejected_df)}")

        # 4. Save rejected records for investigation
        if not rejected_df.empty:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            rejected_file = REJECTED_DIR / f"rejected_products_{timestamp}.csv"

            save_rejected_records(rejected_df, rejected_file)
            print(f"Rejected records saved: {rejected_file}")
        # Stop pipeline if no valid records remain
        if valid_df.empty:
            raise ValueError(
                "No valid product records found after validation. "
                "Pipeline stopped."
            )
        # 5. Load valid products into PostgreSQL
        print("\nSTEP 4: Loading products into PostgreSQL...")
        records_loaded = load_products(valid_df)
        print(f"Products loaded: {records_loaded}")

        # 6. Load product images
        print("\nSTEP 5: Loading product images...")
        image_records = []

        for record in valid_df.to_dict(orient="records"):
            image_urls = record.get("image_urls")

            if isinstance(image_urls, list):
                image_records.append({
                    "asin": record.get("asin"),
                    "image_urls": image_urls
                })

        images_loaded = load_product_images(image_records)
        print(f"Product images loaded: {images_loaded}")

        # 7. Load price history
        print("\nSTEP 6: Loading price history...")
        price_records = []

        for record in valid_df.to_dict(orient="records"):
            price = record.get("price")

            if pd.isna(price):
                price = None

            price_records.append({
                "asin": record.get("asin"),
                "price": price,
                "currency": "USD"
            })

        prices_loaded = load_price_history(
            price_records,
            run_id=run_id
        )
        print(f"Price history records loaded: {prices_loaded}")

        # 8. Mark ETL run as successful
        finish_etl_run(
            run_id=run_id,
            status="success",
            records_extracted=records_extracted,
            records_loaded=records_loaded
        )

        print("\nETL PIPELINE COMPLETED SUCCESSFULLY")

        return {
            "run_id": run_id,
            "records_extracted": records_extracted,
            "records_validated": len(valid_df),
            "records_rejected": len(rejected_df),
            "records_loaded": records_loaded,
            "images_loaded": images_loaded,
            "prices_loaded": prices_loaded
        }

    except Exception as error:
        print(f"\nETL PIPELINE FAILED: {error}")

        try:
            finish_etl_run(
                run_id=run_id,
                status="failed",
                records_extracted=records_extracted,
                records_loaded=records_loaded,
                error_message=str(error)[:2000]
            )
        except Exception as log_error:
            print(f"Could not update ETL run status: {log_error}")

        raise


if __name__ == "__main__":
    run_pipeline()
