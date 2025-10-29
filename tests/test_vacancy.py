import pytest

from src.vacancy import Vacancy


def test_salary_average_and_string():
    v = Vacancy(
        id="1",
        name="Dev",
        alternate_url="u",
        salary_from=100,
        salary_to=200,
        salary_currency="RUB",
        requirement="r",
    )
    assert v.get_salary_average() == 150
    s = str(v)
    assert "Dev" in s and "100-200" in s


def test_salary_partial():
    v1 = Vacancy(
        id="2",
        name="A",
        alternate_url="u",
        salary_from=50,
        salary_to=None,
        salary_currency=None,
        requirement="r",
    )
    assert v1.get_salary_average() == 50
    v2 = Vacancy(
        id="3",
        name="B",
        alternate_url="u",
        salary_from=None,
        salary_to=80,
        salary_currency=None,
        requirement="r",
    )
    assert v2.get_salary_average() == 80


def test_comparisons_and_eq():
    a = Vacancy(
        id="a",
        name="A",
        alternate_url="u",
        salary_from=10,
        salary_to=20,
        salary_currency=None,
        requirement="r",
    )
    b = Vacancy(
        id="b",
        name="B",
        alternate_url="u",
        salary_from=30,
        salary_to=40,
        salary_currency=None,
        requirement="r",
    )
    assert a < b
    assert b > a
    assert a != b
    a2 = Vacancy(
        id="a",
        name="A2",
        alternate_url="u",
        salary_from=10,
        salary_to=20,
        salary_currency=None,
        requirement="r",
    )
    assert a == a2


def test_to_dict_and_cast():
    raw = [
        {
            "id": "10",
            "name": "X",
            "alternate_url": "u",
            "salary": {"from": 10, "to": 20, "currency": "RUB"},
            "snippet": {"requirement": "req"},
        },
        {
            "id": "11",
            "name": "Y",
            "alternate_url": "u2",
            "salary_from": 5,
            "salary_to": 15,
            "salary_currency": "RUB",
        },
    ]
    lst = Vacancy.cast_to_object_list(raw)
    assert len(lst) == 2
    assert lst[0].id == "10" and lst[1].id == "11"
    d = lst[0].to_dict()
    assert d["id"] == "10"


def test_invalid_fields():
    with pytest.raises(ValueError):
        Vacancy(
            id="",
            name="N",
            alternate_url="u",
            salary_from=None,
            salary_to=None,
            salary_currency=None,
            requirement="r",
        )
