"""
Database utilities for payment-service.
Framework-agnostic SQLAlchemy session management for FastAPI/CLI usage.
"""

from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Any

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, scoped_session, sessionmaker

from ..config import settings


logger = logging.getLogger(__name__)

engine = None
SessionLocal = None


def init_db():
    """
    Initialize the SQLAlchemy engine and scoped session factory.
    """
    global engine, SessionLocal

    try:
        db_config = settings.database
        db_url = db_config.url
        if db_url.startswith("postgresql://"):
            db_url = db_url.replace("postgresql://", "postgresql+psycopg://", 1)

        engine_kwargs: dict[str, Any] = {
            "echo": db_config.echo,
        }

        if db_url.startswith("sqlite"):
            engine_kwargs["connect_args"] = {"check_same_thread": False}
        else:
            engine_kwargs.update(
                {
                    "pool_size": db_config.pool_size,
                    "max_overflow": db_config.max_overflow,
                    "pool_pre_ping": True,
                    "pool_recycle": db_config.pool_recycle,
                    "pool_timeout": db_config.pool_timeout,
                    "connect_args": {"connect_timeout": db_config.connect_timeout},
                }
            )

        engine = create_engine(db_url, **engine_kwargs)
        SessionLocal = scoped_session(
            sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=engine,
            )
        )

        logger.info("Base de datos inicializada correctamente con psycopg3")
        return True

    except Exception as exc:
        logger.error("Error inicializando base de datos: %s", str(exc))
        raise


def create_tables():
    """
    Create all payment tables. Only intended for development/testing bootstrap.
    """
    from ..models import Base

    Base.metadata.create_all(bind=engine)
    logger.info("Tablas creadas en la base de datos")


@contextmanager
def get_db_session():
    """
    Yield a database session outside FastAPI dependency injection.
    """
    if SessionLocal is None:
        raise RuntimeError("Database session factory has not been initialized")

    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def cleanup_db():
    """
    Dispose scoped sessions and engine resources during shutdown.
    """
    if SessionLocal:
        SessionLocal.remove()

    if engine:
        engine.dispose()

    logger.info("Recursos de base de datos liberados")
