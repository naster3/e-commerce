"""Conexion y sesiones de base de datos para ``login_jwt``."""

from __future__ import annotations

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, scoped_session, sessionmaker

from .models import Base


class DatabaseManager:
    """Gestiona el engine y la fabrica de sesiones por request."""

    def __init__(self, database_url: str, *, echo: bool = False) -> None:
        engine_kwargs: dict[str, object] = {"echo": echo}
        if database_url.startswith("sqlite"):
            engine_kwargs["connect_args"] = {"check_same_thread": False}

        self.engine = create_engine(database_url, **engine_kwargs)
        self.SessionLocal = scoped_session(
            sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        )

    def create_all(self) -> None:
        Base.metadata.create_all(bind=self.engine)

    def drop_all(self) -> None:
        Base.metadata.drop_all(bind=self.engine)

    def remove(self) -> None:
        self.SessionLocal.remove()

    def get_session(self) -> Iterator[Session]:
        session = self.SessionLocal()
        try:
            yield session
        finally:
            self.SessionLocal.remove()
