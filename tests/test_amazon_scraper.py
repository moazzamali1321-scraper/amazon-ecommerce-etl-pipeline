import json
import pytest
from src.extraction.amazon_scraper import (
    check_access_restriction,
    save_product,
    select_product_records
)

from src.extraction import amazon_scraper

def test_run_extraction_success(monkeypatch, tmp_path):

    # Fake product input
    fake_records = [
        {
            "product_url": "https://www.amazon.com/example/dp/B0FRMXP7YZ",
            "search_url": "https://www.amazon.com/s?k=water+bottle",
            "category": "Sports"
        }
    ]

    # Fake browser
    class FakeDriver:

        page_source = """
        <html>
            <body>
                <h1>Stainless Steel Water Bottle</h1>
            </body>
        </html>
        """

        current_url = "https://www.amazon.com/example/dp/B0FRMXP7YZ"

        def get(self, url):
            self.current_url = url

    fake_driver = FakeDriver()

    # Mock external dependencies
    monkeypatch.setattr(
        amazon_scraper,
        "read_product_urls",
        lambda file_path: fake_records
    )

    monkeypatch.setattr(
        amazon_scraper,
        "create_browser",
        lambda: fake_driver
    )
    monkeypatch.setattr(
        amazon_scraper,
        "set_delivery_zip_code",
        lambda driver, zip_code: None
    )
    monkeypatch.setattr(
        amazon_scraper,
        "close_browser",
        lambda driver: None
    )

    monkeypatch.setattr(
        amazon_scraper,
        "parse_product_page",
        lambda html, product_url, category: {
            "asin": "B0FRMXP7YZ",
            "title": "Stainless Steel Water Bottle",
            "category": category,
            "product_url": product_url
        }
    )

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: ""
    )

    output_file = tmp_path / "output" / "products.jsonl"

    monkeypatch.setattr(
        amazon_scraper,
        "OUTPUT_FILE",
        output_file
    )

    # Run extraction
    results = amazon_scraper.run_extraction(product_limit=1)

    # Verify results
    assert len(results) == 1

    assert results[0]["asin"] == "B0FRMXP7YZ"

    assert output_file.exists()

    assert "Stainless Steel Water Bottle" in output_file.read_text(
        encoding="utf-8"
    )

def test_detect_captcha():

    html = """
    <html>
        <body>
            <h1>Robot Check</h1>
            <p>Please verify that you are human.</p>
        </body>
    </html>
    """

    result = check_access_restriction(
        html=html,
        current_url="https://www.amazon.com/"
    )

    assert result is not None
    assert "robot check" in result.lower()


def test_detect_access_denied():

    html = """
    <html>
        <body>
            <h1>Access Denied</h1>
        </body>
    </html>
    """

    result = check_access_restriction(
        html=html,
        current_url="https://www.amazon.com/"
    )

    assert result is not None
    assert "access denied" in result.lower()


def test_normal_page_has_no_restriction():

    html = """
    <html>
        <body>
            <h1>Stainless Steel Water Bottle</h1>
        </body>
    </html>
    """

    result = check_access_restriction(
        html=html,
        current_url="https://www.amazon.com/example"
    )

    assert result is None


def test_save_product(tmp_path):

    output_file = tmp_path / "products.jsonl"

    product = {
        "asin": "B0FRMXP7YZ",
        "title": "Stainless Steel Water Bottle",
        "price": "$24.99"
    }

    save_product(product, output_file)

    with output_file.open("r", encoding="utf-8") as file:
        saved_product = json.loads(file.readline())

    assert saved_product["asin"] == "B0FRMXP7YZ"
    assert saved_product["title"] == "Stainless Steel Water Bottle"


def test_select_one_product():
    records = [
        {"asin": "PRODUCT001"},
        {"asin": "PRODUCT002"},
        {"asin": "PRODUCT003"}
    ]

    selected = select_product_records(
        records,
        product_limit=1
    )

    assert len(selected) == 1
    assert selected[0]["asin"] == "PRODUCT001"


def test_select_five_products():
    records = [
        {"asin": f"PRODUCT{i:03d}"}
        for i in range(1, 11)
    ]

    selected = select_product_records(
        records,
        product_limit=5
    )

    assert len(selected) == 5


def test_select_all_products():
    records = [
        {"asin": f"PRODUCT{i:03d}"}
        for i in range(1, 505)
    ]

    selected = select_product_records(records)

    assert len(selected) == 504


def test_invalid_product_limit():
    records = [{"asin": "PRODUCT001"}]

    with pytest.raises(ValueError):
        select_product_records(
            records,
            product_limit=0
        )
