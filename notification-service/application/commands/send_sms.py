"""Comando de aplicacion para solicitar el envio de un SMS.

Este objeto encapsula los datos del mensaje sin acoplarse a Twilio, SNS u otro
proveedor. Su responsabilidad es validar que el payload sea enviable.
"""

from dataclasses import dataclass
from typing import Optional
from uuid import UUID
import re


@dataclass
class SendSMSCommand:
    """Representa una solicitud valida de envio de SMS.

    La capa de aplicacion construye este comando y luego un proveedor concreto
    decide como enviarlo. Asi el contrato del mensaje queda separado del
    transporte real.
    """

    notification_id: UUID
    to_phone: str  # Formato E.164
    message: str
    from_phone: Optional[str] = None

    def validate(self) -> bool:
        """Valida que el comando tenga un SMS enviable.

        Reglas actuales:
        - numero destino en formato E.164
        - mensaje no vacio
        - longitud maxima compatible con SMS concatenado
        """

        # E.164 evita ambiguedad de pais y mantiene el contrato uniforme entre
        # proveedores distintos.
        if not self.to_phone or not re.match(r'^\+[1-9]\d{1,14}$', self.to_phone):
            raise ValueError(f"Invalid phone number format. Must be E.164 format: {self.to_phone}")

        if not self.message:
            raise ValueError("Message is required")

        # Hasta 1600 caracteres permite soportar SMS concatenado sin aceptar
        # mensajes arbitrariamente grandes en esta capa.
        if len(self.message) > 1600:
            raise ValueError("Message too long (max 1600 characters)")

        return True

    def get_segment_count(self) -> int:
        """Calcula cuantos segmentos SMS requiere el mensaje actual."""

        if len(self.message) <= 160:
            return 1

        # En SMS concatenado se pierden algunos caracteres por segmento para
        # la metadata de union, por eso se usa 153 en vez de 160.
        return (len(self.message) + 152) // 153
