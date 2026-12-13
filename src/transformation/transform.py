
import re
import pandas as pd

def clean_price(price):
    """
    Convert a raw price string into a numeric float.

    Examples:
        "$24.99"     -> 24.99
        "$1,299.00"  -> 1299.00
        None         -> None
    """

    if not price:
        return None

    # Remove currency symbols, commas and other characters.
    cleaned_price = re.sub(r"[^\d.]", "", str(price))

    if not cleaned_price:
        return None

    try:
        return round(float(cleaned_price), 2)
    except ValueError:
        return None

def clean_rating(rating):
    """
    Extract numeric rating from Amazon rating text.

    Examples:
        "4.5 out of 5 stars" -> 4.5
        "3.8 out of 5 stars" -> 3.8
        None                 -> None
    """

    if not rating:
        return None

    match = re.search(r"\d+(?:\.\d+)?", str(rating))

    if not match:
        return None

    try:
        value = float(match.group())

        if 0 <= value <= 5:
            return round(value, 2)

        return None

    except ValueError:
        return None


def clean_review_count(review_count):
    """
    Extract numeric review count from Amazon text.

    Examples:
        "1,250 ratings"  -> 1250
        "25,430 ratings" -> 25430
        "987 ratings"    -> 987
        None             -> None
    """

    if not review_count:
        return None

    cleaned_count = re.sub(r"[^\d]", "", str(review_count))

    if not cleaned_count:
        return None

    try:
        return int(cleaned_count)
    except ValueError:
        return None

def clean_brand(brand):
    """
    Clean Amazon brand text.

    Examples:
        "Visit the YETI Store" -> "YETI"
        "Brand: Nike"          -> "Nike"
        None                   -> None
    """

    if not brand:
        return None

    brand = str(brand).strip()

    brand = re.sub(
        r"^Visit the\s+",
        "",
        brand,
        flags=re.IGNORECASE
    )

    brand = re.sub(
        r"\s+Store$",
        "",
        brand,
        flags=re.IGNORECASE
    )

    brand = re.sub(
        r"^Brand:\s*",
        "",
        brand,
        flags=re.IGNORECASE
    )

    return brand.strip() or None


def transform_products(records):
    """
    Clean raw Amazon product records using Pandas.
    """

    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records)

    # Clean individual columns
    if "price" in df.columns:
        df["price"] = df["price"].apply(clean_price)

    if "rating" in df.columns:
        df["rating"] = df["rating"].apply(clean_rating)

    if "review_count" in df.columns:
        df["review_count"] = df["review_count"].apply(
            clean_review_count
        )

    if "brand" in df.columns:
        df["brand"] = df["brand"].apply(clean_brand)

    # Add extraction timestamp if missing
    if "scraped_at" not in df.columns:
        df["scraped_at"] = pd.Timestamp.now(tz="UTC")

    return df
