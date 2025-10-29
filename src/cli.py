import argparse
from typing import List

from src.dbmanager import DBManager
from src.default_employers import DEFAULT_EMPLOYER_IDS
from src.utils import create_database, create_tables, fill_tables


def _print_report(db: DBManager) -> None:
    print("\nКомпании и количество вакансий:")
    for name, cnt in db.get_companies_and_vacancies_count():
        print(f"- {name}: {cnt} вакансий")

    CURRENCY_LABELS = {
        "RUR": "рублей",
        "RUB": "рублей",
        "USD": "USD",
        "EUR": "EUR",
    }

    def _format_salary(sfrom, sto, currency):
        if sfrom and sto:
            base = f"{int(sfrom)}–{int(sto)}"
        elif sfrom:
            base = f"от {int(sfrom)}"
        elif sto:
            base = f"до {int(sto)}"
        else:
            return "не указана"
        label = CURRENCY_LABELS.get(currency, currency) if currency else ""
        return f"{base} {label}".strip()

    print("\nВсе вакансии (часть полей):")
    for v in db.get_all_vacancies():
        if len(v) == 7:
            vid, comp, title, sfrom, sto, sal_cur, url = v
        elif len(v) == 6:
            vid, comp, title, sfrom, sto, url = v
            sal_cur = None
        else:
            vid, comp, title = v[:3]
            sfrom = v[3] if len(v) > 3 else None
            sto = v[4] if len(v) > 4 else None
            sal_cur = v[5] if len(v) > 5 else None
            url = v[6] if len(v) > 6 else ""
        salary = _format_salary(sfrom, sto, sal_cur)
        print(f"- [{vid}] {comp} — {title} — {salary} — {url}")

    avg = db.get_avg_salary()
    if avg is None:
        print("\nСредняя зарплата (примерно): не доступна")
    else:
        print("\nСредняя зарплата (примерно):", int(round(avg)))

    print("\nВакансии с зарплатой выше средней:")
    for v in db.get_vacancies_with_higher_salary():
        if len(v) == 7:
            vid, comp, title, sfrom, sto, sal_cur, url = v
        elif len(v) == 6:
            vid, comp, title, sfrom, sto, url = v
            sal_cur = None
        else:
            vid, comp, title = v[:3]
            sfrom = v[3] if len(v) > 3 else None
            sto = v[4] if len(v) > 4 else None
            sal_cur = v[5] if len(v) > 5 else None
            url = v[6] if len(v) > 6 else ""
        salary = _format_salary(sfrom, sto, sal_cur)
        print(f"- [{vid}] {comp} — {title} — {salary} — {url}")

    print('\nВакансии с ключевым словом "python":')
    for v in db.get_vacancies_with_keyword("python"):
        if len(v) >= 7:
            vid, comp, title, sfrom, sto, sal_cur, url = v[:7]
            salary = _format_salary(sfrom, sto, sal_cur)
            print(f"- [{vid}] {comp} — {title} — {salary} — {url}")
        else:
            if len(v) == 4:
                vid, comp, title, url = v
                print(f"- [{vid}] {comp} — {title} — {url}")
            else:
                vid, comp, title = v[:3]
                url = v[3] if len(v) > 3 else ""
                print(f"- [{vid}] {comp} — {title} — {url}")


def interactive_menu() -> None:
    print("Запущен интерактивный режим. Выберите действия:")
    print("1) Создать базу данных (если есть права)")
    print("2) Создать таблицы")
    print("3) Заполнить таблицы (сеть, hh.ru)")
    print("4) Показать отчёт (данные из БД)")
    print("5) Выйти")
    while True:
        choice = input("Введите номер действия (нажмите Enter для выхода): ").strip()
        if choice == "" or choice == "5":
            print("Выход")
            return
        if choice == "1":
            try:
                create_database()
                print("create_database: ok")
            except Exception as e:
                print(f"Ошибка создания БД: {e}")
        elif choice == "2":
            try:
                create_tables()
                print("create_tables: ok")
            except Exception as e:
                print(f"Ошибка создания таблиц: {e}")
        elif choice == "3":
            ids = input(
                "Введите через запятую список employer_id (10 штук рекомендуется) (Enter — использовать default): "
            ).strip()
            if not ids:
                employer_ids = DEFAULT_EMPLOYER_IDS.copy()
                if not employer_ids:
                    print("Список пуст и DEFAULT_EMPLOYER_IDS не задан. Отмена.")
                    continue
                print(f"Будут использованы DEFAULT_EMPLOYER_IDS: {employer_ids}")
            else:
                try:
                    employer_ids = [int(x.strip()) for x in ids.split(",") if x.strip()]
                except ValueError:
                    print("Некорректные id")
                    continue
            try:
                fill_tables(employer_ids)
                print("fill_tables: ok")
            except Exception as e:
                print(f"Ошибка заполнения таблиц: {e}")
        elif choice == "4":
            try:
                with DBManager() as db:
                    _print_report(db)
            except Exception as e:
                print(f"Ошибка получения отчёта: {e}")
        else:
            print("Неверный выбор")


def run_noninteractive(actions: List[str], employer_ids: List[int]) -> None:
    if "create-db" in actions:
        create_database()
    if "create-tables" in actions:
        create_tables()
    if "fill" in actions:
        if not employer_ids:
            employer_ids = DEFAULT_EMPLOYER_IDS.copy()
            if employer_ids:
                print(f"Используются DEFAULT_EMPLOYER_IDS: {employer_ids}")
            else:
                print(
                    "Warning: список employers пуст и DEFAULT_EMPLOYER_IDS не задан. Пропускаю fill."
                )
                employer_ids = []
        if employer_ids:
            try:
                fill_tables(employer_ids)
            except Exception as e:
                print(f"Warning: не удалось заполнить таблицы: {e}")
    if "report" in actions:
        try:
            with DBManager() as db:
                _print_report(db)
        except Exception as e:
            print(f"Ошибка получения отчёта: {e}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Утилита для работы с БД вакансий hh.ru"
    )
    parser.add_argument(
        "--auto",
        action="store_true",
        help="Выполнить весь пайплайн автоматически (create-db, create-tables, fill, report)",
    )
    parser.add_argument(
        "--no-fill", action="store_true", help="Не выполнять сетевое заполнение таблиц"
    )
    parser.add_argument(
        "--actions",
        type=str,
        help="Запустить указанные через запятую действия: create-db,create-tables,fill,report",
    )
    parser.add_argument(
        "--employers",
        type=str,
        help="Список employer_id через запятую для заполнения (при необходимости)",
    )
    args = parser.parse_args()

    if args.auto:
        employer_ids = []
        if args.employers:
            employer_ids = [
                int(x.strip()) for x in args.employers.split(",") if x.strip()
            ]
        actions = ["create-db", "create-tables", "fill", "report"]
        if args.no_fill:
            actions.remove("fill")
        run_noninteractive(actions, employer_ids)
        return

    if args.actions:
        actions = [a.strip() for a in args.actions.split(",") if a.strip()]
        employer_ids = []
        if args.employers:
            employer_ids = [
                int(x.strip()) for x in args.employers.split(",") if x.strip()
            ]
        run_noninteractive(actions, employer_ids)
        return

    interactive_menu()
