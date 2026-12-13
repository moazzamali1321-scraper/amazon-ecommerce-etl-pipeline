
import pandas as pd

from src.loading import product_loader


class FakeCursor:

    rowcount = 1

    def executemany(self, query, records):
        self.query = query
        self.records = records

    def close(self):
        pass


class FakeConnection:

    def __init__(self):
        self.cursor_instance = FakeCursor()
        self.committed = False
        self.rolled_back = False
        self.closed = False

    def cursor(self):
        return self.cursor_instance

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def close(self):
        self.closed = True


def test_load_products_success(monkeypatch):

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        product_loader,
        "get_db_connection",
        lambda: fake_connection
    )

    df = pd.DataFrame([
        {
            "asin": "B0FRMXP7YZ",
            "title": "Water Bottle",
            "description": "Stainless steel bottle",
            "category": "Sports",
            "price": 24.99,
            "rating": 4.5,
            "brand": "YETI",
            "thumbnail": "https://example.com/image.jpg",
            "product_url": "https://www.amazon.com/product/dp/B0FRMXP7YZ",
            "review_count": 1250,
            "availability": "In Stock",
            "currency": "USD",
            "scraped_at": pd.Timestamp.now(tz="UTC")
        }
    ])

    result = product_loader.load_products(df)

    assert result == 1
    assert fake_connection.committed is True
    assert fake_connection.rolled_back is False
    assert fake_connection.closed is True


def test_load_products_empty_dataframe(monkeypatch):

    def connection_should_not_open():
        raise AssertionError("Database should not connect")

    monkeypatch.setattr(
        product_loader,
        "get_db_connection",
        connection_should_not_open
    )

    df = pd.DataFrame()

    result = product_loader.load_products(df)

    assert result == 0


def test_load_products_rollback(monkeypatch):

    fake_connection = FakeConnection()

    def raise_database_error(query, records):
        raise Exception("Database insertion failed")

    fake_connection.cursor_instance.executemany = raise_database_error

    monkeypatch.setattr(
        product_loader,
        "get_db_connection",
        lambda: fake_connection
    )

    df = pd.DataFrame([
        {
            "asin": "B0FRMXP7YZ",
            "title": "Water Bottle",
            "description": None,
            "category": "Sports",
            "price": 24.99,
            "rating": 4.5,
            "brand": "YETI",
            "thumbnail": None,
            "product_url": "https://www.amazon.com/product/dp/B0FRMXP7YZ",
            "review_count": 1250,
            "availability": "In Stock",
            "currency": "USD",
            "scraped_at": pd.Timestamp.now(tz="UTC")
        }
    ])

    try:
        product_loader.load_products(df)
        assert False, "Expected database error was not raised"

    except Exception as error:
        assert str(error) == "Database insertion failed"

    assert fake_connection.rolled_back is True
    assert fake_connection.committed is False
    assert fake_connection.closed is True
