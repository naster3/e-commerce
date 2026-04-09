# MIT License - Shopping Cart Service
"""
Excepciones del dominio.
"""


class DomainException(Exception):
    """Base para excepciones de dominio"""
    def __init__(self, message: str, code: str = "DOMAIN_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class CartNotFoundException(DomainException):
    """El carrito no fue encontrado"""
    def __init__(self, cart_id: str):
        super().__init__(
            message=f"Carrito {cart_id} no encontrado",
            code="CART_NOT_FOUND"
        )


class CartItemNotFoundException(DomainException):
    """El item del carrito no fue encontrado"""
    def __init__(self, item_id: str):
        super().__init__(
            message=f"Item {item_id} no encontrado en el carrito",
            code="CART_ITEM_NOT_FOUND"
        )


class InvalidQuantityException(DomainException):
    """Cantidad inválida"""
    def __init__(self, qty: int, reason: str = ""):
        msg = f"Cantidad inválida: {qty}"
        if reason:
            msg += f" - {reason}"
        super().__init__(message=msg, code="INVALID_QUANTITY")


class MaxQuantityExceededException(DomainException):
    """Se excedió la cantidad máxima permitida"""
    def __init__(self, max_qty: int = 10):
        super().__init__(
            message=f"La cantidad máxima permitida por item es {max_qty}",
            code="MAX_QUANTITY_EXCEEDED"
        )


class CurrencyMismatchException(DomainException):
    """No se pueden mezclar diferentes currencies"""
    def __init__(self, cart_currency: str, item_currency: str):
        super().__init__(
            message=f"No se puede agregar item con currency {item_currency} a carrito con currency {cart_currency}",
            code="CURRENCY_MISMATCH"
        )


class CartAlreadyCheckedOutException(DomainException):
    """El carrito ya fue procesado en checkout"""
    def __init__(self, cart_id: str):
        super().__init__(
            message=f"El carrito {cart_id} ya fue procesado en checkout",
            code="CART_ALREADY_CHECKED_OUT"
        )


class InvalidCartStateException(DomainException):
    """El carrito está en un estado inválido para la operación"""
    def __init__(self, reason: str):
        super().__init__(
            message=f"Estado de carrito inválido: {reason}",
            code="INVALID_CART_STATE"
        )


class InvalidSKUException(DomainException):
    """SKU inválido"""
    def __init__(self, sku: str):
        super().__init__(
            message=f"SKU inválido: {sku}",
            code="INVALID_SKU"
        )
