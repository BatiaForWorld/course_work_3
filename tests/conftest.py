from unittest.mock import MagicMock

import pytest


@pytest.fixture
def fake_conn():
    """MagicMock-подключение с контекстным курсором."""
    conn = MagicMock()
    cursor = MagicMock()
    cursor.__enter__.return_value = cursor
    cursor.__exit__.return_value = None
    conn.cursor.return_value = cursor
    return conn


@pytest.fixture
def fake_db_factory():
    """Фабрика для создания FakeDB/FakeManager с настраиваемыми возвратами."""

    def _factory(
        companies=None,
        all_vacancies=None,
        avg=None,
        higher=None,
        keyword=None,
        as_manager=True,
    ):
        class FakeDB:
            def get_companies_and_vacancies_count(self):
                return companies or []

            def get_all_vacancies(self):
                return all_vacancies or []

            def get_avg_salary(self):
                return avg

            def get_vacancies_with_higher_salary(self):
                return higher or []

            def get_vacancies_with_keyword(self, kw):
                return keyword or []

        class FakeManager:
            def __enter__(self):
                return FakeDB()

            def __exit__(self, exc_type, exc, tb):
                return False

        return FakeManager if as_manager else FakeDB()

    return _factory
