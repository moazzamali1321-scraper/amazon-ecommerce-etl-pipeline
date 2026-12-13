
import pandas as pd

from src.validation.validator import (
    validate_products,
    save_rejected_records
)

def test_valid_product():

    df = pd.DataFrame([
        {
            "asin": "B0FRMXP7YZ",
            "title": "Stainless Steel Water Bottle",
            "product_url": "https://www.amazon.com/product/dp/B0FRMXP7YZ",
            "rating": 4.5
        }
    ])

    valid_df, rejected_df = validate_products(df)

    assert len(valid_df) == 1
    assert len(rejected_df) == 0


def test_missing_title():

    df = pd.DataFrame([
        {
            "asin": "B0FRMXP7YZ",
            "title": None,
            "product_url": "https://www.amazon.com/product/dp/B0FRMXP7YZ",
            "rating": 4.5
        }
    ])

    valid_df, rejected_df = validate_products(df)

    assert len(valid_df) == 0
    assert len(rejected_df) == 1
    assert "Missing product title" in rejected_df.iloc[0]["validation_errors"]


def test_invalid_asin():

    df = pd.DataFrame([
        {
            "asin": "INVALID",
            "title": "Water Bottle",
            "product_url": "https://www.amazon.com/product/dp/INVALID",
            "rating": 4.5
        }
    ])

    valid_df, rejected_df = validate_products(df)

    assert len(valid_df) == 0
    assert len(rejected_df) == 1


def test_invalid_rating():

    df = pd.DataFrame([
        {
            "asin": "B0FRMXP7YZ",
            "title": "Water Bottle",
            "product_url": "https://www.amazon.com/product/dp/B0FRMXP7YZ",
            "rating": 6.5
        }
    ])

    valid_df, rejected_df = validate_products(df)

    assert len(valid_df) == 0
    assert len(rejected_df) == 1


def test_duplicate_asin():

    df = pd.DataFrame([
        {
            "asin": "B0FRMXP7YZ",
            "title": "Water Bottle",
            "product_url": "https://www.amazon.com/product/dp/B0FRMXP7YZ",
            "rating": 4.5
        },
        {
            "asin": "B0FRMXP7YZ",
            "title": "Another Water Bottle",
            "product_url": "https://www.amazon.com/product/dp/B0FRMXP7YZ",
            "rating": 4.2
        }
    ])

    valid_df, rejected_df = validate_products(df)

    assert len(valid_df) == 1
    assert len(rejected_df) == 1
    assert "Duplicate ASIN" in rejected_df.iloc[0]["validation_errors"]


def test_missing_price_is_allowed():

    df = pd.DataFrame([
        {
            "asin": "B0FRMXP7YZ",
            "title": "Water Bottle",
            "product_url": "https://www.amazon.com/product/dp/B0FRMXP7YZ",
            "rating": None,
            "price": None
        }
    ])

    valid_df, rejected_df = validate_products(df)

    assert len(valid_df) == 1
    assert len(rejected_df) == 0


def test_save_rejected_records(tmp_path):

    rejected_df = pd.DataFrame([
        {
            "asin": "INVALID",
            "title": "Water Bottle",
            "validation_errors": ["Invalid or missing ASIN"]
        }
    ])

    output_file = tmp_path / "rejected" / "rejected_products.csv"

    save_rejected_records(rejected_df, output_file)

    assert output_file.exists()

    saved_df = pd.read_csv(output_file)

    assert len(saved_df) == 1
    assert saved_df.iloc[0]["asin"] == "INVALID"
