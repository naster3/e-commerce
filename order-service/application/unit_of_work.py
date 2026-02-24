"""
Unit of Work - Gestiona transacciones y coordinación entre repositorios
"""
from sqlalchemy.orm import Session

from infrastructure.repositories import OrderRepository
from infrastructure.outbox import OutboxRepository
from .idempotency import IdempotencyService


class UnitOfWork:
    """
    Unit of Work pattern - coordina transacciones entre múltiples repositorios
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.orders = OrderRepository(db)
        self.outbox = OutboxRepository(db)
        self.idempotency = IdempotencyService(db)
        self._committed = False
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.rollback()
        elif not self._committed:
            self.rollback()
    
    def commit(self):
        """Confirma la transacción"""
        self.db.commit()
        self._committed = True
    
    def rollback(self):
        """Revierte la transacción"""
        self.db.rollback()
