
import pandas as pd
import re
from pathlib import Path

def validate_products(df):
    """
    Validate transformed product records.

    Returns:
        valid_df: Records that pass validation.
        rejected_df: Records that fail validation with reasons.
    """

    if df.empty:
        return df.copy(), df.copy()

    df = df.copy()

    rejection_reasons = []

    for _, row in df.iterrows():

        reasons = []

        asin = row.get("asin")
        title = row.get("title")
        product_url = row.get("product_url")
        rating = row.get("rating")

        # ASIN validation
        if pd.isna(asin) or not re.fullmatch(
            r"[A-Z0-9]{10}", str(asin).strip()
        ):
            reasons.append("Invalid or missing ASIN")

        # Title validation
        if pd.isna(title) or not str(title).strip():
            reasons.append("Missing product title")

        # Amazon product URL validation
        if (
            pd.isna(product_url)
            or not re.match(
                r"^https://www\.amazon\.com/(?:.*/)?dp/[A-Z0-9]{10}(?:[/?#]|$)",
                str(product_url).strip()
            )
        ):
            reasons.append("Invalid Amazon product URL")

        # Rating validation
        if pd.notna(rating):
            if not 0 <= rating <= 5:
                reasons.append("Rating outside 0-5 range")

        rejection_reasons.append(reasons)

    df["validation_errors"] = rejection_reasons

    # Separate valid and rejected records
    rejected_df = df[df["validation_errors"].apply(bool)].copy()
    valid_df = df[~df["validation_errors"].apply(bool)].copy()

    # Remove duplicate ASINs from valid records
    duplicate_mask = valid_df.duplicated(
        subset=["asin"],
        keep="first"
    )

    duplicates = valid_df[duplicate_mask].copy()
    duplicates["validation_errors"] = duplicates[
        "validation_errors"
    ].apply(lambda errors: errors + ["Duplicate ASIN"])

    rejected_df = pd.concat(
        [rejected_df, duplicates],
        ignore_index=True
    )

    valid_df = valid_df[~duplicate_mask].copy()

    return valid_df, rejected_df
def save_rejected_records(rejected_df, output_path):
    """
    Save rejected product records into a CSV file.
    """

    if rejected_df.empty:
        print("No rejected records found.")
        return

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rejected_df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"Rejected records saved: {len(rejected_df)}")
    print(f"Output file: {output_path}")