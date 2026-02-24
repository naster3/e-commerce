"""
Idempotency - Manejo de claves de idempotencia
"""
from sqlalchemy.orm import Session
from typing import Optional, Tuple, cast
import json
from datetime import datetime, timedelta, UTC

from infrastructure.models import IdempotencyKeyModel


class IdempotencyService:
    """Servicio para manejar idempotencia de requests"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def check_idempotency_key(
        self,
        idempotency_key: str,
        method: str,
        path: str
    ) -> Optional[Tuple[int, dict]]:
        """
        Verifica si existe una respuesta previa para esta clave de idempotencia
        
        Returns:
            Tuple[status, body] si existe, None si no existe
        """
        record = (
            self.db.query(IdempotencyKeyModel)
            .filter(IdempotencyKeyModel.idempotency_key == idempotency_key)
            .first()
        )
        
        if not record:
            return None
        
        # Validar que el método y path sean los mismos
        stored_method = str(record.request_method)
        stored_path = str(record.request_path)
        if stored_method != method or stored_path != path:
            raise ValueError(
                f"La clave de idempotencia '{idempotency_key}' ya fue usada "
                f"para una solicitud diferente"
            )
        
        # Retornar respuesta guardada
        response_status = cast(int, record.response_status)
        response_body = cast(str, record.response_body)
        return (response_status, json.loads(response_body))
    
    def save_response(
        self,
        idempotency_key: str,
        method: str,
        path: str,
        status: int,
        body: dict
    ) -> None:
        """Guarda la respuesta para una clave de idempotencia"""
        existing = (
            self.db.query(IdempotencyKeyModel)
            .filter(IdempotencyKeyModel.idempotency_key == idempotency_key)
            .first()
        )
        if existing:
            stored_method = str(existing.request_method)
            stored_path = str(existing.request_path)
            if stored_method != method or stored_path != path:
                raise ValueError(
                    f"La clave de idempotencia '{idempotency_key}' ya fue usada "
                    f"para una solicitud diferente"
                )
            return

        record = IdempotencyKeyModel(
            idempotency_key=idempotency_key,
            request_method=method,
            request_path=path,
            response_status=status,
            response_body=json.dumps(body)
        )
        self.db.add(record)
    
    def cleanup_old_keys(self, days: int = 7) -> int:
        """
        Limpia claves de idempotencia antiguas
        
        Returns:
            Cantidad de registros eliminados
        """
        cutoff_date = datetime.now(UTC) - timedelta(days=days)
        deleted = self.db.query(IdempotencyKeyModel).filter(
            IdempotencyKeyModel.created_at < cutoff_date
        ).delete()
        return deleted
