# MIT License - Shopping Cart Service
"""
Unit of Work pattern para manejo de transacciones.
"""
from abc import ABC, abstractmethod
from typing import Callable, Optional

from sqlalchemy.orm import Session

from .repositories import CartRepository, SQLAlchemyCartRepository


class UnitOfWork(ABC):
    """Interfaz abstracta para Unit of Work"""
    
    carts: CartRepository
    
    @abstractmethod
    def __enter__(self):
        pass
    
    @abstractmethod
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass
    
    @abstractmethod
    def commit(self):
        """Confirma la transacción"""
        pass
    
    @abstractmethod
    def rollback(self):
        """Revierte la transacción"""
        pass


class SQLAlchemyUnitOfWork(UnitOfWork):
    """Implementación de Unit of Work con SQLAlchemy"""
    
    def __init__(self, session_factory: Callable[[], Session]):
        self.session_factory = session_factory
        self.session: Optional[Session] = None
    
    def __enter__(self):
        session = self.session_factory()
        self.session = session
        self.carts = SQLAlchemyCartRepository(session)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.rollback()
        session = self.session
        if session is not None:
            session.close()
    
    def commit(self):
        """Confirma la transacción"""
        if self.session is None:
            raise RuntimeError("Session not initialized")
        self.session.commit()
    
    def rollback(self):
        """Revierte la transacción"""
        if self.session is None:
            raise RuntimeError("Session not initialized")
        self.session.rollback()
