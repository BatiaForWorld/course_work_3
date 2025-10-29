
# Проект 3 — Поиск вакансий с подключением БД (hh.ru)

Кратко: приложение получает данные о работодателях и вакансиях с публичного API hh.ru, сохраняет их в PostgreSQL и предоставляет отчёты через класс `DBManager` и консольный интерфейс.

Требования из ТЗ
- Получить данные о работодателях и их вакансиях с hh.ru (через публичный API и `requests`).
- Собрать данные не менее чем по 10 работодателям (используйте реальные employer_id).
- Спроектировать таблицы PostgreSQL и загрузить в них данные (использовать `psycopg2`).
- Реализовать класс `DBManager` с методами из ТЗ (см. ниже).

Что реализовано в этом репозитории
- HTTP-клиент для hh.ru (`src/hh_api.py`) с пагинацией и обработкой ответов.
- Скрипты для создания БД и таблиц, а также заполнения данными (`src/utils.py`).
- Класс `DBManager` в `src/dbmanager.py` с методами:
  - `get_companies_and_vacancies_count()` — список компаний и число вакансий у каждой;
  - `get_all_vacancies()` — все вакансии с названием компании, вакансии, зарплатой и ссылкой;
  - `get_avg_salary()` — средняя зарплата по вакансиям;
  - `get_vacancies_with_higher_salary()` — вакансии с зарплатой выше средней;
  - `get_vacancies_with_keyword(keyword)` — вакансии, содержащие ключевое слово в названии.
- CLI (`main.py` / `src/cli.py`) с интерактивным меню и флагами `--auto`, `--employers`, `--no-fill`.
- При заполнении таблицы `vacancies` сохраняется также `salary_currency` (и есть защитная миграция, если колонка отсутствует).
- Тесты используют mock'и для API и подключения к БД — unit‑тесты не требуют реальной сети или Postgres.

Ключевые модули
- `main.py` — точка входа (запуск CLI).
- `src/config.py` — чтение `database.ini` (по умолчанию `src/database.ini`).
- `src/hh_api.py` — взаимодействие с hh.ru.
- `src/utils.py` — создание БД, создание таблиц и `fill_tables()` (загрузка данных из hh_api и запись в БД).
- `src/dbmanager.py` — SQL-запросы и методы-отчёты (использует `psycopg2`).
- `src/vacancy.py` — модель вакансии / утилиты по зарплате.
- `src/default_employers.py` — дефолтный список employer_id (10 id).

Пример конфигурации БД
Создайте `src/database.ini` (или `database.ini` в корне) со секцией `[postgresql]`:
```ini
[postgresql]
host=localhost
user=postgres
password=your_password
port=5432
database=your_database
```

Замечания по архитектуре (из ТЗ)
- DBManager отвечает только за чтение/запросы к БД; запись (заполнение) выполняется отдельной функцией/модулем (`utils.fill_tables()`).
- Рекомендуется использовать оригинальные id работодателей и вакансий — так данные совпадут с источником.

Рекомендуемые employer_id (пример, 10 id из ТЗ):
`60377, 63558, 1740, 10842295, 126211114, 126875700, 126794177, 126530273, 1721871, 2657840`

Установка
- Вариант с pip / virtualenv:
```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Установка и запуск

### С Poetry (рекомендуется)

1. Клонируйте репозиторий:
```bash
https://github.com/BatiaForWorld/course_work_3.git
```

2. Установите Poetry (если еще не установлен):
```bash
pip install poetry
```

3. Установите зависимостей через Poetry:
```bash
poetry add --group dev pytest flake8 pytest--cov
poetry sdd --group lint isort black mypy
poetry sdd dotenv
```

4. Запустите приложение через Poetry:
```bash
poetry run python3 main.py
```
5. Запуск тестов:
```bash
    poetry run pytest --cov --cov-report term-missing
```

Схема базы данных (итоговая)
- `companies(id INTEGER PRIMARY KEY, name TEXT)`
- `vacancies(id INTEGER PRIMARY KEY, company_id INTEGER REFERENCES companies(id), name TEXT, salary_from INTEGER, salary_to INTEGER, salary_currency TEXT, url TEXT)`

Полезные примечания
- При внесении изменений в схему (`salary_currency`) реализована защитная миграция в `utils.create_tables()` — столбец добавляется, если отсутствует.
- Для интеграционных тестов можно добавить `docker-compose.yml` с Postgres.
- DB-операции реализованы с использованием `psycopg2` и безопасного получения параметров подключения из `database.ini` / переменных окружения.

Контакты / автор
- Казанцев Андрей

Лицензия
- MIT
