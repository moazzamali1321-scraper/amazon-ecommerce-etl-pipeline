
from src.loading import image_loader


class FakeCursor:

    def __init__(self):
        self.rowcount = 0
        self.executed_queries = []
        self.image_records = []

    def execute(self, query, params):
        self.executed_queries.append((query, params))

    def fetchone(self):
        return (101,)

    def executemany(self, query, records):
        self.image_records.extend(records)
        self.rowcount = len(records)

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


def test_load_product_images_success(monkeypatch):

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        image_loader,
        "get_db_connection",
        lambda: fake_connection
    )

    records = [
        {
            "asin": "B0FRMXP7YZ",
            "image_urls": [
                "https://example.com/image1.jpg",
                "https://example.com/image2.jpg"
            ]
        }
    ]

    result = image_loader.load_product_images(records)

    assert result == 2
    assert fake_connection.committed is True
    assert fake_connection.rolled_back is False
    assert fake_connection.closed is True

    saved_images = fake_connection.cursor_instance.image_records

    assert saved_images == [
        (101, "https://example.com/image1.jpg", 1),
        (101, "https://example.com/image2.jpg", 2)
    ]


def test_load_product_images_empty(monkeypatch):

    def connection_should_not_open():
        raise AssertionError("Database should not connect")

    monkeypatch.setattr(
        image_loader,
        "get_db_connection",
        connection_should_not_open
    )

    result = image_loader.load_product_images([])

    assert result == 0


def test_load_product_images_rollback(monkeypatch):

    fake_connection = FakeConnection()

    def raise_error(query, records):
        raise Exception("Image insertion failed")

    fake_connection.cursor_instance.executemany = raise_error

    monkeypatch.setattr(
        image_loader,
        "get_db_connection",
        lambda: fake_connection
    )

    records = [
        {
            "asin": "B0FRMXP7YZ",
            "image_urls": [
                "https://example.com/image1.jpg"
            ]
        }
    ]

    try:
        image_loader.load_product_images(records)
        assert False, "Expected error was not raised"

    except Exception as error:
        assert str(error) == "Image insertion failed"

    assert fake_connection.rolled_back is True
    assert fake_connection.committed is False
    assert fake_connection.closed is True
