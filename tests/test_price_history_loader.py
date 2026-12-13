
from src.loading import price_history_loader


class FakeCursor:

    def __init__(self):
        self.rowcount = 1
        self.executed_queries = []

    def execute(self, query, params):
        self.executed_queries.append((query, params))

    def fetchone(self):
        return (101,)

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


def test_load_price_history_success(monkeypatch):

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        price_history_loader,
        "get_db_connection",
        lambda: fake_connection
    )

    records = [
        {
            "asin": "B0FRMXP7YZ",
            "price": 24.99,
            "discount_percentage": 10.0,
            "currency": "USD"
        }
    ]

    result = price_history_loader.load_price_history(
        records,
        run_id=101
    )

    assert result == 1
    assert fake_connection.committed is True
    assert fake_connection.rolled_back is False
    assert fake_connection.closed is True

    # Product lookup + price history insert
    assert len(fake_connection.cursor_instance.executed_queries) == 2


def test_missing_price_is_skipped(monkeypatch):

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        price_history_loader,
        "get_db_connection",
        lambda: fake_connection
    )

    records = [
        {
            "asin": "B0FRMXP7YZ",
            "price": None
        }
    ]

    result = price_history_loader.load_price_history(records)

    assert result == 0
    assert len(fake_connection.cursor_instance.executed_queries) == 0
    assert fake_connection.committed is True


def test_unknown_product_is_skipped(monkeypatch):

    fake_connection = FakeConnection()

    fake_connection.cursor_instance.fetchone = lambda: None

    monkeypatch.setattr(
        price_history_loader,
        "get_db_connection",
        lambda: fake_connection
    )

    records = [
        {
            "asin": "B0FRMX7XYZ",
            "price": 24.99
        }
    ]

    result = price_history_loader.load_price_history(records)

    assert result == 0
    assert len(fake_connection.cursor_instance.executed_queries) == 1
    assert fake_connection.committed is True


def test_price_history_rollback(monkeypatch):

    fake_connection = FakeConnection()

    def raise_error(query, params):
        raise Exception("Price history insertion failed")

    fake_connection.cursor_instance.execute = raise_error

    monkeypatch.setattr(
        price_history_loader,
        "get_db_connection",
        lambda: fake_connection
    )

    records = [
        {
            "asin": "B0FRMXP7YZ",
            "price": 24.99
        }
    ]

    try:
        price_history_loader.load_price_history(records)
        assert False, "Expected database error was not raised"

    except Exception as error:
        assert str(error) == "Price history insertion failed"

    assert fake_connection.rolled_back is True
    assert fake_connection.committed is False
    assert fake_connection.closed is True
