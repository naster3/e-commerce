"""
Excepciones específicas del dominio
"""


class DomainException(Exception):
    """Excepción base del dominio"""
    pass


class InvalidOrderStateTransition(DomainException):
    """Se intenta una transición de estado inválida"""
    def __init__(self, current_status, target_status):
        super().__init__(
            f"No se puede transicionar de {current_status.value} a {target_status.value}"
        )


class OrderAlreadyCancelled(DomainException):
    """Orden ya está cancelada"""
    def __init__(self):
        super().__init__("La orden ya está cancelada")


class OrderCannotBeCancelled(DomainException):
    """Orden no puede ser cancelada en su estado actual"""
    def __init__(self, status):
        super().__init__(
            f"No se puede cancelar una orden en estado {status.value}"
        )


class InvalidOrderTotal(DomainException):
    """Total de orden inválido"""
    def __init__(self):
        super().__init__("El total de la orden no coincide con la suma de items")
