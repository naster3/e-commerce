"""Comando de aplicacion para solicitar el envio de un correo.

Este objeto no envia nada por si mismo. Solo encapsula los datos que otra capa
del sistema necesita para ejecutar el envio de forma consistente.
"""

from dataclasses import dataclass
from typing import Optional
from uuid import UUID


@dataclass
class SendEmailCommand:
    """Representa una solicitud valida de envio de email.

    La idea es separar los datos del envio de la implementacion concreta del
    proveedor. Asi el resto del sistema puede validar primero el comando y
    luego entregarlo a SMTP, SendGrid u otro adaptador.
    """

    notification_id: UUID
    to_email: str
    subject: str
    body_html: Optional[str] = None
    body_text: Optional[str] = None
    from_email: Optional[str] = None
    reply_to: Optional[str] = None

    def validate(self) -> bool:
        """Valida que el comando tenga lo minimo necesario para enviarse.

        Reglas actuales:
        - debe existir un destinatario con forma basica de email
        - debe existir asunto
        - debe existir al menos un cuerpo, HTML o texto plano
        """

        if not self.to_email or '@' not in self.to_email:
            raise ValueError("Invalid email address")

        if not self.subject:
            raise ValueError("Subject is required")

        # Permitimos uno o ambos formatos para que el proveedor pueda elegir
        # la mejor representacion disponible al enviar el mensaje.
        if not self.body_html and not self.body_text:
            raise ValueError("At least one body (HTML or text) is required")

        return True
