"""
Outbox Pattern - Persiste eventos de dominio de forma transaccional
"""
from sqlalchemy.orm import Session
from typing import List
import json
from datetime import datetime, UTC

from domain.events import DomainEvent
from .models import OutboxEventModel


class OutboxRepository:
    """Repositorio para eventos en el outbox"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def save_events(self, events: List[DomainEvent]) -> None:
        """Guarda eventos de dominio en el outbox"""
        for event in events:
            model = OutboxEventModel(
                event_id=event.event_id,
                event_type=event.__class__.__name__,
                aggregate_id=event.aggregate_id,
                payload=json.dumps(event.to_dict()),
                occurred_at=event.occurred_at
            )
            self.db.add(model)
    
    def get_unprocessed_events(self, limit: int = 100) -> List[OutboxEventModel]:
        """Obtiene eventos no procesados"""
        return self.db.query(OutboxEventModel).filter(
            OutboxEventModel.processed_at.is_(None)
        ).order_by(
            OutboxEventModel.occurred_at
        ).limit(limit).all()
    
    def mark_as_processed(self, event_id: str) -> None:
        """Marca un evento como procesado"""
        event = self.db.query(OutboxEventModel).filter(
            OutboxEventModel.event_id == event_id
        ).first()
        
        if event is not None:
            setattr(event, "processed_at", datetime.now(UTC))
    
    def get_events_by_aggregate(self, aggregate_id: str) -> List[dict]:
        """Obtiene todos los eventos de un agregado (timeline)"""
        events = self.db.query(OutboxEventModel).filter(
            OutboxEventModel.aggregate_id == aggregate_id
        ).order_by(
            OutboxEventModel.occurred_at
        ).all()

        parsed_events: List[dict] = []
        for event in events:
            payload_raw = getattr(event, "payload", "")
            payload_text = payload_raw if isinstance(payload_raw, str) else str(payload_raw)
            parsed_events.append(json.loads(payload_text))

        return parsed_events
