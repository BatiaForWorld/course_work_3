from typing import Any, List, Optional, Tuple

import psycopg2

from .config import Config


class DBManager:
    """Класс для работы с базой данных PostgreSQL."""

    def __init__(self, config_file: str = "database.ini") -> None:
        params = Config.config(config_file)
        self._params = params
        self.conn = psycopg2.connect(**params)
        self.conn.autocommit = True

    def __enter__(self) -> "DBManager":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def close(self) -> None:
        if self.conn:
            try:
                self.conn.close()
            except Exception:
                pass

    def get_companies_and_vacancies_count(self) -> List[Tuple[str, int]]:
        """Получает список (company_name, vacancies_count)."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
				SELECT c.name, COUNT(v.id) AS vacancies_count
				FROM companies c
				LEFT JOIN vacancies v ON c.id = v.company_id
				GROUP BY c.name
				ORDER BY vacancies_count DESC;
				"""
            )
            return cur.fetchall()

    def get_all_vacancies(self) -> List[Tuple[Any, ...]]:
        """Возвращает все вакансии: (vacancy_id, company_name, vacancy_name, salary_from, salary_to, url)."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
				SELECT v.id, c.name, v.name, v.salary_from, v.salary_to, v.salary_currency, v.url
				FROM vacancies v
				JOIN companies c ON v.company_id = c.id;
				"""
            )
            return cur.fetchall()

    def get_avg_salary(self) -> Optional[float]:
        """Вычисляет среднюю зарплату по вакансиям (по среднему значению from/to для записей, где обе части заданы)."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
				SELECT AVG((salary_from + salary_to)/2.0) FROM vacancies
				WHERE salary_from IS NOT NULL AND salary_to IS NOT NULL;
				"""
            )
            res = cur.fetchone()
            return res[0] if res else None

    def get_vacancies_with_higher_salary(self) -> List[Tuple[Any, ...]]:
        """Возвращает вакансии с зарплатой выше средней по всем вакансиям."""
        avg = self.get_avg_salary()
        if avg is None:
            return []
        with self.conn.cursor() as cur:
            cur.execute(
                """
				SELECT v.id, c.name, v.name, v.salary_from, v.salary_to, v.salary_currency, v.url
				FROM vacancies v
				JOIN companies c ON v.company_id = c.id
				WHERE ((v.salary_from + v.salary_to)/2.0) > %s;
				""",
                (avg,),
            )
            return cur.fetchall()

    def get_vacancies_with_keyword(self, keyword: str) -> List[Tuple[Any, ...]]:
        """Возвращает вакансии, в названии которых содержится keyword (регистронезависимо)."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
				SELECT v.id, c.name, v.name, v.salary_from, v.salary_to, v.salary_currency, v.url
				FROM vacancies v
				JOIN companies c ON v.company_id = c.id
				WHERE v.name ILIKE %s;
				""",
                (f"%{keyword}%",),
            )
            return cur.fetchall()
