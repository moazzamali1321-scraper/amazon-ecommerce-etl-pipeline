
from src.transformation.transform import (
    clean_price,
    clean_rating,
    clean_review_count,
    clean_brand
)

from src.transformation.transform import transform_products

def test_clean_price():

    assert clean_price("$24.99") == 24.99
    assert clean_price("$1,299.00") == 1299.00
    assert clean_price(None) is None
    assert clean_price("") is None
    assert clean_price("Price unavailable") is None


def test_clean_rating():

    assert clean_rating("4.5 out of 5 stars") == 4.5
    assert clean_rating("3.8 out of 5 stars") == 3.8
    assert clean_rating("5.0 out of 5 stars") == 5.0
    assert clean_rating(None) is None
    assert clean_rating("") is None
    assert clean_rating("Rating unavailable") is None
    assert clean_rating("8 out of 5 stars") is None


def test_clean_review_count():

    assert clean_review_count("1,250 ratings") == 1250
    assert clean_review_count("25,430 ratings") == 25430
    assert clean_review_count("987 ratings") == 987
    assert clean_review_count(None) is None
    assert clean_review_count("") is None
    assert clean_review_count("No ratings") is None


def test_clean_brand():

    assert clean_brand("Visit the YETI Store") == "YETI"
    assert clean_brand("Visit the Nike Store") == "Nike"
    assert clean_brand("Brand: Nike") == "Nike"
    assert clean_brand("YETI") == "YETI"
    assert clean_brand(None) is None
    assert clean_brand("") is None


def test_transform_products():

    records = [
        {
            "asin": "B0FRMXP7YZ",
            "title": "Stainless Steel Water Bottle",
            "brand": "Visit the YETI Store",
            "price": "$24.99",
            "rating": "4.5 out of 5 stars",
            "review_count": "1,250 ratings",
            "category": "Sports"
        }
    ]

    df = transform_products(records)

    assert len(df) == 1
    assert df.iloc[0]["price"] == 24.99
    assert df.iloc[0]["rating"] == 4.5
    assert df.iloc[0]["review_count"] == 1250
    assert df.iloc[0]["brand"] == "YETI"
    assert "scraped_at" in df.columns
