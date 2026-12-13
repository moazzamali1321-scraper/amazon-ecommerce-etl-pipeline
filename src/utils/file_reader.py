from pathlib import Path


def read_product_urls(file_path: Path) -> list[dict]:
    """
    Read Amazon product URLs from a text file.

    Expected format:
    product_url####search_url####category
    """

    records = []

    with file_path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            line = line.strip()

            if not line:
                continue

            parts = line.split("####")

            if len(parts) != 3:
                print(f"Invalid record at line {line_number}")
                continue

            product_url, search_url, category = parts

            records.append({
                "product_url": product_url.strip(),
                "search_url": search_url.strip(),
                "category": category.strip()
            })

    return records