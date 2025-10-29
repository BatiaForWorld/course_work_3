from unittest.mock import MagicMock, patch

import pytest

from src import dbmanager


def test_get_companies_and_vacancies_count(monkeypatch, fake_conn):
    monkeypatch.setattr(
        dbmanager, "psycopg2", MagicMock(connect=MagicMock(return_value=fake_conn))
    )

    fake_conn.cursor().fetchall.return_value = [("Company A", 5), ("Company B", 2)]

    mgr = dbmanager.DBManager(config_file="database.ini")
    res = mgr.get_companies_and_vacancies_count()
    assert isinstance(res, list)
    assert res[0] == ("Company A", 5)


def test_get_avg_salary_and_higher(monkeypatch, fake_conn):
    monkeypatch.setattr(
        dbmanager, "psycopg2", MagicMock(connect=MagicMock(return_value=fake_conn))
    )

    fake_conn.cursor().fetchone.side_effect = [(50000.0,), (50000.0,)]

    mgr = dbmanager.DBManager(config_file="database.ini")
    avg = mgr.get_avg_salary()
    assert avg == 50000.0

    fake_conn.cursor().fetchall.return_value = [
        (1, "Company A", "Senior", 60000, 70000, "http://")
    ]
    res = mgr.get_vacancies_with_higher_salary()
    assert res and res[0][2] == "Senior"


def test_get_vacancies_with_keyword(monkeypatch, fake_conn):
    monkeypatch.setattr(
        dbmanager, "psycopg2", MagicMock(connect=MagicMock(return_value=fake_conn))
    )
    fake_conn.cursor().fetchall.return_value = [(10, "Co", "Python dev", "http://")]
    mgr = dbmanager.DBManager(config_file="database.ini")
    res = mgr.get_vacancies_with_keyword("python")
    assert res and "Python" in res[0][2]
