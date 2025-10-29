import src.cli as cli


def test_run_noninteractive_calls_create_and_tables_and_fill(monkeypatch):
    calls = {}

    def fake_create_db():
        calls["create_db"] = True

    def fake_create_tables():
        calls["create_tables"] = True

    def fake_fill(ids):
        calls["fill"] = ids

    monkeypatch.setattr(cli, "create_database", fake_create_db)
    monkeypatch.setattr(cli, "create_tables", fake_create_tables)
    monkeypatch.setattr(cli, "fill_tables", fake_fill)

    cli.run_noninteractive(["create-db", "create-tables", "fill"], [1, 2, 3])

    assert calls.get("create_db") is True
    assert calls.get("create_tables") is True
    assert calls.get("fill") == [1, 2, 3]


def test_run_noninteractive_uses_default_employers(monkeypatch, capsys):
    used = {}

    monkeypatch.setattr(cli, "fill_tables", lambda ids: used.setdefault("ids", ids))
    monkeypatch.setattr(cli, "DEFAULT_EMPLOYER_IDS", [42, 43])

    cli.run_noninteractive(["fill"], [])

    assert used.get("ids") == [42, 43]


def test_run_noninteractive_report_prints(monkeypatch, capsys, fake_db_factory):
    mgr_cls = fake_db_factory(
        companies=[("A", 1)],
        all_vacancies=[(1, "A", "Vacancy", None, None, "http://vac/1")],
        avg=123.0,
        higher=[(2, "A", "High", 200, 300, "http://vac/2")],
        keyword=[(3, "A", "Keyword", "http://vac/3")],
        as_manager=True,
    )

    monkeypatch.setattr(cli, "DBManager", lambda: mgr_cls())

    cli.run_noninteractive(["report"], [])
    captured = capsys.readouterr()
    assert "Компании и количество вакансий" in captured.out
    assert "Средняя зарплата" in captured.out


def test_print_report_format(capsys, fake_db_factory):
    fake_db = fake_db_factory(
        companies=[("A Corp", 2)],
        all_vacancies=[(101, "A Corp", "Dev", 100000, 200000, "http://job/101")],
        avg=311208.784267241379,
        higher=[(102, "B Corp", "Senior Dev", 400000, 500000, "http://job/102")],
        keyword=[(103, "C Corp", "Python Dev", "http://job/103")],
        as_manager=False,
    )

    cli._print_report(fake_db)
    out = capsys.readouterr().out
    assert "- A Corp: 2 вакансий" in out
    assert "[101] A Corp — Dev" in out
    assert "Средняя зарплата (примерно): 311209" in out
    assert "[102] B Corp — Senior Dev" in out
    assert "Python Dev" in out
