# MIT License - Shopping Cart Service
"""Database configuration for shopping cart service."""

import os
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict

from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker

from .models import Base

APP_ENV = os.getenv("APP_ENV", os.getenv("ENVIRONMENT", "development"))
REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SQLITE_URL = f"sqlite:///{(REPO_ROOT / '.runtime' / 'data' / 'cart_service.db').as_posix()}"


class DatabaseConfig:
    """Database engine/session configuration."""

    def __init__(self):
        self.database_url = os.getenv("DATABASE_URL", DEFAULT_SQLITE_URL)
        is_prod = APP_ENV == "production"

        engine_args: Dict[str, Any] = {
            "echo": os.getenv("SQL_ECHO", "false").lower() == "true"
        }

        if self.database_url.startswith("sqlite"):
            engine_args["connect_args"] = {"check_same_thread": False}
        else:
            engine_args.update(
                {
                    "pool_pre_ping": True,
                    "pool_size": int(os.getenv("DB_POOL_SIZE", "20" if is_prod else "10")),
                    "max_overflow": int(os.getenv("DB_MAX_OVERFLOW", "40" if is_prod else "20")),
                    "pool_recycle": int(os.getenv("DB_POOL_RECYCLE", "1800" if is_prod else "3600")),
                    "pool_timeout": int(os.getenv("DB_POOL_TIMEOUT", "30")),
                    "connect_args": {
                        "connect_timeout": int(
                            os.getenv("DB_CONNECT_TIMEOUT", "5" if is_prod else "10")
                        )
                    },
                }
            )

        self.engine = create_engine(self.database_url, **engine_args)
        self.SessionLocal = scoped_session(
            sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine,
            )
        )

    def create_tables(self):
        """Create all tables."""
        Base.metadata.create_all(bind=self.engine)

    def drop_tables(self):
        """Drop all tables."""
        Base.metadata.drop_all(bind=self.engine)

    @contextmanager
    def get_session(self):
        """Context manager for db sessions."""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


db_config = DatabaseConfig()


def get_db_session():
    """Dependency helper to obtain db session."""
    session = db_config.SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
