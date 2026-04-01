from __future__ import annotations

from configparser import ConfigParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ALEMBIC_INI = ROOT / "order-service" / "alembic.ini"


def test_order_alembic_logger_sections_define_qualname() -> None:
    parser = ConfigParser()
    read_files = parser.read(ALEMBIC_INI, encoding="utf-8")

    assert read_files == [str(ALEMBIC_INI)]
    assert parser.get("logger_sqlalchemy", "qualname") == "sqlalchemy.engine"
    assert parser.get("logger_alembic", "qualname") == "alembic"
