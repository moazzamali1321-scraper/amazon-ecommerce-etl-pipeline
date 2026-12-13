
import json
import re
from pathlib import Path
from datetime import datetime

import pandas as pd

from src.transformation.transform import transform_products
from src.validation.validator import validate_products, save_rejected_records
from src.loading.product_loader import load_products
from src.loading.image_loader import load_product_images
from src.loading.price_history_loader import load_price_history
from src.database.run_logger import start_etl_run, finish_etl_run


PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "output"
    / "amazon_products_20261212_193751.jsonl"
)

REJECTED_DIR = PROJECT_ROOT / "data" / "output" / "rejected"


def read_jsonl(file_path):
    records = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            record = json.loads(line)

            if not isinstance(record, dict):
                raise ValueError(
                    f"Invalid record at line {line_number}"
                )

            records.append(record)

    return records


def check_url_asin(record):
    asin = str(record.get("asin") or "").strip()
    product_url = str(record.get("product_url") or "").strip()

    match = re.search(
        r"/dp/([A-Z0-9]{10})(?:[/?#]|$)",
        product_url
    )

    return (
        bool(match)
        and bool(re.fullmatch(r"[A-Z0-9]{10}", asin))
        and match.group(1) == asin
    )


def run_recovery():

    run_id = start_etl_run(source="amazon.com-recovery")

    records_extracted = 0
    records_loaded = 0

    try:
        # 1. Read previously extracted JSONL records
        print("\nSTEP 1: Reading extracted JSONL records...")

        raw_records = read_jsonl(INPUT_FILE)
        records_extracted = len(raw_records)

        print(f"Records read: {records_extracted}")

        if not raw_records:
            raise ValueError("JSONL file contains no records.")

        # 2. Check URL and ASIN consistency
        print("\nSTEP 2: Checking product URLs...")

        valid_url_records = []
        url_rejected_records = []

        for record in raw_records:
            if check_url_asin(record):
                valid_url_records.append(record)
            else:
                rejected = record.copy()
                rejected["validation_errors"] = [
                    "Invalid product URL or URL-ASIN mismatch"
                ]
                url_rejected_records.append(rejected)

        print(f"URL-valid records: {len(valid_url_records)}")
        print(f"URL-rejected records: {len(url_rejected_records)}")

        # 3. Transform records
        print("\nSTEP 3: Transforming records...")

        transformed_df = transform_products(valid_url_records)

        # 4. Validate records and remove duplicate ASINs
        print("\nSTEP 4: Validating records...")

        valid_df, rejected_df = validate_products(transformed_df)

        if url_rejected_records:
            url_rejected_df = pd.DataFrame(url_rejected_records)

            rejected_df = pd.concat(
                [rejected_df, url_rejected_df],
                ignore_index=True
            )

        print(f"Valid records: {len(valid_df)}")
        print(f"Rejected records: {len(rejected_df)}")

        # 5. Save rejected records
        if not rejected_df.empty:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            rejected_file = (
                REJECTED_DIR
                / f"recovery_rejected_{timestamp}.csv"
            )

            save_rejected_records(rejected_df, rejected_file)

        if valid_df.empty:
            raise ValueError("No valid records available for loading.")

        # 6. Load products
        print("\nSTEP 5: Loading products into PostgreSQL...")

        records_loaded = load_products(valid_df)

        print(f"Products loaded: {records_loaded}")

        # 7. Load product images
        print("\nSTEP 6: Loading product images...")

        image_records = []

        for record in valid_df.to_dict(orient="records"):
            image_urls = record.get("image_urls")

            if isinstance(image_urls, list):
                image_records.append({
                    "asin": record.get("asin"),
                    "image_urls": image_urls
                })

        images_loaded = load_product_images(image_records)

        print(f"Images loaded: {images_loaded}")

        # 8. Load price history
        print("\nSTEP 7: Loading price history...")

        price_records = []

        for record in valid_df.to_dict(orient="records"):
            price = record.get("price")

            if pd.isna(price):
                price = None

            price_records.append({
                "asin": record.get("asin"),
                "price": price,
                "currency": record.get("currency") or "USD"
            })

        prices_loaded = load_price_history(
            price_records,
            run_id=run_id
        )

        print(f"Price history loaded: {prices_loaded}")

        # 9. Update ETL run status
        finish_etl_run(
            run_id=run_id,
            status="success",
            records_extracted=records_extracted,
            records_loaded=records_loaded
        )

        print("\nRECOVERY PIPELINE COMPLETED SUCCESSFULLY")

        print({
            "run_id": run_id,
            "records_extracted": records_extracted,
            "records_validated": len(valid_df),
            "records_rejected": len(rejected_df),
            "products_loaded": records_loaded,
            "images_loaded": images_loaded,
            "prices_loaded": prices_loaded
        })

    except Exception as error:

        print(f"\nRECOVERY PIPELINE FAILED: {error}")

        try:
            finish_etl_run(
                run_id=run_id,
                status="failed",
                records_extracted=records_extracted,
                records_loaded=records_loaded,
                error_message=str(error)[:2000]
            )
        except Exception as log_error:
            print(f"Could not update run status: {log_error}")

        raise


if __name__ == "__main__":
    run_recovery()
