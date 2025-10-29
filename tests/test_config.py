from src.config import Config


def test_config_reads_database_ini():
    params = Config.config("database.ini")
    assert "host" in params
    assert "user" in params
    assert "password" in params
    assert "database" in params
