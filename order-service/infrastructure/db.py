"""Database configuration for order-service."""

import os
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


SERVICE_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SQLITE_URL = f"sqlite:///{(SERVICE_ROOT / 'orders_dev.db').as_posix()}"
DEFAULT_POSTGRES_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/orders_db"

APP_ENV = os.getenv("APP_ENV", os.getenv("ENVIRONMENT", "development"))

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    DEFAULT_POSTGRES_URL if APP_ENV == "production" else DEFAULT_SQLITE_URL,
)

engine_kwargs = {}
if DATABASE_URL.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    is_prod = APP_ENV == "production"
    engine_kwargs.update(
        {
            "pool_pre_ping": True,
            "pool_size": int(os.getenv("DB_POOL_SIZE", "20" if is_prod else "10")),
            "max_overflow": int(os.getenv("DB_MAX_OVERFLOW", "40" if is_prod else "20")),
            "pool_recycle": int(os.getenv("DB_POOL_RECYCLE", "1800" if is_prod else "3600")),
            "pool_timeout": int(os.getenv("DB_POOL_TIMEOUT", "30")),
            "connect_args": {"connect_timeout": int(os.getenv("DB_CONNECT_TIMEOUT", "5" if is_prod else "10"))},
        }
    )

engine = create_engine(DATABASE_URL, **engine_kwargs)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Iterator[Session]:
    """Yield a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context() -> Iterator[Session]:
    """Context manager for database session."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
