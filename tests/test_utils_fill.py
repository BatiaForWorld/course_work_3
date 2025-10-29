from unittest.mock import MagicMock

from src import utils


class FakeCursor:
    def __init__(self, store):
        self.store = store

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self.store.append((sql.strip(), params))


class FakeConn:
    def __init__(self, store):
        self.store = store

    def cursor(self):
        return FakeCursor(self.store)

    def close(self):
        pass


def test_fill_tables_calls_inserts(monkeypatch):
    fake_employer = {"id": 123, "name": "TestCo"}
    fake_vacancy = {
        "id": 999,
        "name": "Python dev",
        "salary": {"from": 50000, "to": 80000},
        "alternate_url": "http://example.com",
    }

    monkeypatch.setattr(
        utils,
        "HHApi",
        lambda: MagicMock(
            get_employer=lambda eid: fake_employer,
            get_vacancies=lambda eid: [fake_vacancy],
        ),
    )

    calls = []
    fake_conn = FakeConn(calls)

    class FakeDBManager:
        def __init__(self, config_file="database.ini"):
            self.conn = fake_conn

        def close(self):
            pass

    monkeypatch.setattr(utils, "DBManager", FakeDBManager)

    utils.fill_tables([123])

    inserts = [c for c in calls if c[0].lower().startswith("insert")]
    assert len(inserts) >= 2
