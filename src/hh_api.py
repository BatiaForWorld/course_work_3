from typing import Any, Dict, List

import requests


class HHApi:
    """Минимальный клиент для публичного API hh.ru."""

    BASE_URL = "https://api.hh.ru"

    def get_employer(self, employer_id: int) -> Dict[str, Any]:
        """Получить информацию о работодателе по id."""
        url = f"{self.BASE_URL}/employers/{employer_id}"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        return resp.json()

    def get_vacancies(
        self, employer_id: int, per_page: int = 100
    ) -> List[Dict[str, Any]]:
        """Получить все вакансии работодателя (постранично)."""
        items: List[Dict[str, Any]] = []
        page = 0
        while True:
            url = f"{self.BASE_URL}/vacancies"
            params = {"employer_id": employer_id, "per_page": per_page, "page": page}
            resp = requests.get(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            items.extend(data.get("items", []))
            if page >= data.get("pages", 0) - 1:
                break
            page += 1
        return items
