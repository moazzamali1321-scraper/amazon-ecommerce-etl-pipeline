
from src.database import run_logger


class FakeCursor:

    def __init__(self):
        self.rowcount = 1
        self.query = None
        self.params = None

    def execute(self, query, params):
        self.query = query
        self.params = params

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


def test_start_etl_run(monkeypatch):

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        run_logger,
        "get_db_connection",
        lambda: fake_connection
    )

    run_id = run_logger.start_etl_run()

    assert run_id == 101
    assert fake_connection.committed is True
    assert fake_connection.closed is True
    assert fake_connection.rolled_back is False


def test_finish_etl_run_success(monkeypatch):

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        run_logger,
        "get_db_connection",
        lambda: fake_connection
    )

    run_logger.finish_etl_run(
        run_id=101,
        status="success",
        records_extracted=504,
        records_loaded=480
    )

    assert fake_connection.committed is True
    assert fake_connection.closed is True
    assert fake_connection.rolled_back is False


def test_finish_etl_run_failed(monkeypatch):

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        run_logger,
        "get_db_connection",
        lambda: fake_connection
    )

    run_logger.finish_etl_run(
        run_id=101,
        status="failed",
        records_extracted=100,
        records_loaded=50,
        error_message="Test extraction error"
    )

    assert fake_connection.committed is True
    assert fake_connection.closed is True


def test_invalid_status():

    try:
        run_logger.finish_etl_run(
            run_id=101,
            status="running"
        )

        assert False, "Expected ValueError was not raised"

    except ValueError as error:
        assert str(error) == "Status must be success or failed."
