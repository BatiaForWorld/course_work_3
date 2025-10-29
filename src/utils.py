import time
from typing import List

import psycopg2
from requests import exceptions as req_exceptions

from .config import Config
from .dbmanager import DBManager
from .hh_api import HHApi


def create_database(config_file: str = "database.ini") -> None:
    """Создаёт базу данных, указанную в секции [postgresql] файла конфигурации.

    Подключается к базе 'postgres' и выполняет CREATE DATABASE, если БД ещё не создана.
    Требуются права на создание баз данных у пользователя.
    """
    params = Config.config(config_file)
    dbname = params.get("database")
    conn_params = params.copy()
    if "database" in conn_params:
        conn_params.pop("database")

    conn = psycopg2.connect(dbname="postgres", **conn_params)
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (dbname,))
        if not cur.fetchone():
            cur.execute("CREATE DATABASE %s;" % psycopg2.extensions.AsIs(dbname))
    conn.close()


def create_tables(config_file: str = "database.ini") -> None:
    """Создаёт таблицы companies и vacancies, если они ещё не существуют."""
    db = DBManager(config_file)
    with db.conn.cursor() as cur:
        cur.execute(
            """
			CREATE TABLE IF NOT EXISTS companies (
				id INTEGER PRIMARY KEY,
				name TEXT NOT NULL
			);
			"""
        )
        cur.execute(
            """
			CREATE TABLE IF NOT EXISTS vacancies (
				id INTEGER PRIMARY KEY,
				company_id INTEGER REFERENCES companies(id),
				name TEXT,
				salary_from INTEGER,
				salary_to INTEGER,
				salary_currency TEXT,
				url TEXT
			);
			"""
        )

        cur.execute(
            """
			ALTER TABLE public.vacancies
			ADD COLUMN IF NOT EXISTS salary_currency TEXT;
			"""
        )
        db.close()


def fill_tables(
    employer_ids: List[int],
    config_file: str = "database.ini",
    retries: int = 3,
    backoff_factor: float = 1.0,
    rate_limit_delay: float = 0.2,
) -> None:
    """Заполняет таблицы данными о компаниях и их вакансиях через API hh.ru."""
    hh = HHApi()
    db = DBManager(config_file)

    def _call_with_retries(func, *args, **kwargs):
        last_exc = None
        for attempt in range(1, retries + 1):
            try:
                return func(*args, **kwargs)
            except req_exceptions.HTTPError as e:
                resp = getattr(e, "response", None)
                status = getattr(resp, "status_code", None)
                if status == 404:
                    return None
                last_exc = e
            except req_exceptions.RequestException as e:
                last_exc = e
            sleep_time = backoff_factor * (2 ** (attempt - 1))
            time.sleep(sleep_time)

        if last_exc:
            raise last_exc

    try:
        with db.conn.cursor() as cur:
            cur.execute(
                """
				ALTER TABLE IF EXISTS public.vacancies
				ADD COLUMN IF NOT EXISTS salary_currency TEXT;
				"""
            )
            for eid in employer_ids:
                print(f"Processing employer {eid}...")
                try:
                    emp = _call_with_retries(hh.get_employer, eid)
                except Exception as e:
                    print(f"Warning: не удалось получить работодателя {eid}: {e}")
                    continue

                if not emp:
                    print(f"Info: работодатель {eid} не найден (404), пропускаю")
                    continue

                cur.execute(
                    "INSERT INTO companies (id, name) VALUES (%s, %s) ON CONFLICT (id) DO NOTHING;",
                    (emp.get("id"), emp.get("name")),
                )

                time.sleep(rate_limit_delay)

                try:
                    vacancies = _call_with_retries(hh.get_vacancies, eid)
                except Exception as e:
                    print(
                        f"Warning: не удалось получить вакансии работодателя {eid}: {e}"
                    )
                    vacancies = []

                if not vacancies:
                    print(f"Done {eid}: 0 vacancies")
                    continue

                processed_vacancies = 0
                try:
                    for v in vacancies:
                        salary = v.get("salary") or {}
                        sal_from = salary.get("from")
                        sal_to = salary.get("to")
                        sal_cur = (
                            salary.get("currency") if isinstance(salary, dict) else None
                        )
                        cur.execute(
                            """
							INSERT INTO vacancies (id, company_id, name, salary_from, salary_to, salary_currency, url)
							VALUES (%s, %s, %s, %s, %s, %s, %s)
							ON CONFLICT (id) DO NOTHING;
							""",
                            (
                                v.get("id"),
                                emp.get("id"),
                                v.get("name"),
                                sal_from,
                                sal_to,
                                sal_cur,
                                v.get("alternate_url"),
                            ),
                        )
                        processed_vacancies += 1
                        time.sleep(rate_limit_delay)
                except KeyboardInterrupt:
                    print(
                        f"Interrupted while processing vacancies for employer {eid}. Processed so far: {processed_vacancies}"
                    )
                    raise

                print(f"Done {eid}: {processed_vacancies} vacancies processed")
    finally:
        db.close()
