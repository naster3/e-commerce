"""
Utilidades para manejo de base de datos.
Configuración de SQLAlchemy y sesiones con psycopg3.
"""
import logging
from contextlib import contextmanager
from flask import g
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, scoped_session
from ..config import settings


logger = logging.getLogger(__name__)

# Motor de base de datos
engine = None
SessionLocal = None


def init_db():
    """
    Inicializa la conexión a la base de datos.
    Usa psycopg3 como driver de PostgreSQL.
    Debe ser llamado al iniciar la aplicación.
    """
    global engine, SessionLocal
    
    try:
        db_config = settings.database
        
        # Asegurar que la URL use el driver correcto para psycopg3
        db_url = db_config.url
        if db_url.startswith('postgresql://'):
            db_url = db_url.replace('postgresql://', 'postgresql+psycopg://', 1)

        engine_kwargs = {
            "echo": db_config.echo,
        }

        # SQLite local para desarrollo: usar configuración simple/compatible.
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
                bind=engine
            )
        )
        
        logger.info("Base de datos inicializada correctamente con psycopg3")
        return True
    
    except Exception as e:
        logger.error(f"Error inicializando base de datos: {str(e)}")
        raise


def create_tables():
    """
    Crea todas las tablas en la base de datos.
    Solo para desarrollo/testing.
    """
    from ..models import Base
    Base.metadata.create_all(bind=engine)
    logger.info("Tablas creadas en la base de datos")


def get_db() -> Session:
    """
    Obtiene una sesión de base de datos.
    Usa Flask's application context para gestionar el ciclo de vida.
    
    Returns:
        Session de SQLAlchemy
    """
    if "db" not in g:
        g.db = SessionLocal()
    
    return g.db


def close_db(e=None):
    """
    Cierra la sesión de base de datos.
    Debe ser registrado como teardown_appcontext en Flask.
    """
    db = g.pop("db", None)
    
    if db is not None:
        db.close()


@contextmanager
def get_db_session():
    """
    Context manager para obtener una sesión de base de datos.
    Útil para uso fuera del contexto de Flask.
    
    Ejemplo:
        with get_db_session() as db:
            # usar db aquí
            db.commit()
    """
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
    Limpia recursos de base de datos.
    Debe ser llamado al apagar la aplicación.
    """
    if SessionLocal:
        SessionLocal.remove()
    
    if engine:
        engine.dispose()
    
    logger.info("Recursos de base de datos liberados")
