from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from contextlib import contextmanager
from typing import Any

from config.settings import settings
from infrastructure.db.models import Base


class Database:
    """Database connection manager"""
    
    def __init__(self):
        engine_kwargs: dict[str, Any] = {"echo": settings.DEBUG}
        if settings.DB_URL.startswith("sqlite"):
            engine_kwargs["connect_args"] = {"check_same_thread": False}
        else:
            engine_kwargs.update(
                {
                    "pool_pre_ping": True,
                    "pool_size": settings.DB_POOL_SIZE,
                    "max_overflow": settings.DB_MAX_OVERFLOW,
                    "pool_recycle": settings.DB_POOL_RECYCLE,
                    "pool_timeout": settings.DB_POOL_TIMEOUT,
                    "connect_args": {"connect_timeout": settings.DB_CONNECT_TIMEOUT},
                }
            )

        self.engine = create_engine(settings.DB_URL, **engine_kwargs)
        self.SessionLocal = scoped_session(
            sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        )
    
    def create_tables(self):
        """Create all database tables"""
        Base.metadata.create_all(bind=self.engine)
    
    def drop_tables(self):
        """Drop all database tables (use with caution)"""
        Base.metadata.drop_all(bind=self.engine)
    
    @contextmanager
    def get_session(self):
        """Context manager for database sessions"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


# Global database instance
db = Database()


