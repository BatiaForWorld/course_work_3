from src.hh_api import HHApi


class FakeResp:
    def __init__(self, data, status_code=200):
        self._data = data
        self.status_code = status_code

    def raise_for_status(self):
        if not (200 <= self.status_code < 300):
            raise Exception(f"HTTP {self.status_code}")

    def json(self):
        return self._data


def test_get_employer(monkeypatch):
    api = HHApi()

    def fake_get(url, timeout=10, params=None):
        assert str(url).startswith(HHApi.BASE_URL)
        return FakeResp({"id": 1, "name": "TestCo"})

    monkeypatch.setattr("requests.get", fake_get)
    emp = api.get_employer(1)
    assert emp["name"] == "TestCo"


def test_get_vacancies_pagination(monkeypatch):
    api = HHApi()

    first = {"items": [{"id": 10}], "pages": 2}
    second = {"items": [{"id": 11}], "pages": 2}

    calls = []

    def fake_get(url, params=None, timeout=10):
        calls.append((url, params))
        page = params.get("page", 0)
        if page == 0:
            return FakeResp(first)
        return FakeResp(second)

    monkeypatch.setattr("requests.get", fake_get)
    items = api.get_vacancies(employer_id=123, per_page=1)
    assert isinstance(items, list)
    assert {i["id"] for i in items} == {10, 11}
