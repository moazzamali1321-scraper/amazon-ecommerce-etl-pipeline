from pathlib import Path

from src.utils.file_reader import read_product_urls


PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = PROJECT_ROOT / "data" / "amazon pets_links.txt"


def test_read_product_urls():

    records = read_product_urls(INPUT_FILE)

    print(f"\nTotal valid records: {len(records)}")

    print("\nFirst record:")
    print(records[0])

    assert len(records) > 0
    assert "product_url" in records[0]
    assert "search_url" in records[0]
    assert "category" in records[0]