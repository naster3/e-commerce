# MIT License - Shopping Cart Service
"""
Configuración de base de datos SQLAlchemy.
"""
import os
from contextlib import contextmanager
from typing import Any, Dict

from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker

from .models import Base


class DatabaseConfig:
    """Configuración de la base de datos"""
    
    def __init__(self):
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///./cart_service.db")
        
        # Configurar engine según el tipo de base de datos
        engine_args: Dict[str, Any] = {"echo": os.getenv("SQL_ECHO", "false").lower() == "true"}
        
        if self.database_url.startswith("sqlite"):
            engine_args["connect_args"] = {"check_same_thread": False}
        
        self.engine = create_engine(self.database_url, **engine_args)
        self.SessionLocal = scoped_session(sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        ))
    
    def create_tables(self):
        """Crea todas las tablas"""
        Base.metadata.create_all(bind=self.engine)
    
    def drop_tables(self):
        """Elimina todas las tablas"""
        Base.metadata.drop_all(bind=self.engine)
    
    @contextmanager
    def get_session(self):
        """Context manager para obtener una sesión de base de datos"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


# Instancia global de configuración de base de datos
db_config = DatabaseConfig()


def get_db_session():
    """Dependency para obtener sesión de base de datos"""
    session = db_config.SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
