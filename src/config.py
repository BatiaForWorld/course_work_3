import os
from configparser import ConfigParser
from typing import Dict

try:
    from dotenv import load_dotenv
except Exception:
    load_dotenv = None


class Config:
    """Утилитный класс для чтения конфигурации базы данных."""

    @staticmethod
    def config(
        filename: str = "database.ini", section: str = "postgresql"
    ) -> Dict[str, str]:
        if load_dotenv is not None:
            base = os.path.dirname(os.path.dirname(__file__))
            dotenv_path = os.path.join(base, ".env")
            if os.path.exists(dotenv_path):
                try:
                    load_dotenv(dotenv_path)
                except Exception:
                    pass

        env_host = os.getenv("DATABASE_HOST") or os.getenv("PGHOST")
        env_user = os.getenv("DATABASE_USER") or os.getenv("PGUSER")
        env_pass = os.getenv("DATABASE_PASSWORD") or os.getenv("PGPASSWORD")
        env_db = os.getenv("DATABASE_NAME") or os.getenv("PGDATABASE")
        env_port = os.getenv("DATABASE_PORT") or os.getenv("PGPORT")

        if env_host and env_user and env_pass and env_db:
            params: Dict[str, str] = {
                "host": env_host,
                "user": env_user,
                "password": env_pass,
                "database": env_db,
            }
            if env_port:
                params["port"] = env_port
            return params

        parser = ConfigParser()

        if not os.path.isabs(filename) and not os.path.exists(filename):
            base = os.path.dirname(os.path.dirname(__file__))
            candidate = os.path.join(base, filename)
            filename = candidate

        if not os.path.exists(filename):
            raise FileNotFoundError(f"Config file not found: {filename}")

        parser.read(filename)
        db: Dict[str, str] = {}
        if parser.has_section(section):
            params = parser.items(section)
            for param in params:
                db[param[0]] = param[1]
        else:
            raise Exception(f"Section {section} is not found in the {filename} file.")
        return db
