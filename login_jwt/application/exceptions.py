"""Excepciones propias de la capa de aplicacion.

Estas excepciones permiten que la capa de negocio exprese errores con un
contrato estable sin depender de FastAPI, HTTPException ni detalles del borde
web. Luego los routers traducen estas excepciones a respuestas HTTP.
"""


class ServiceValidationError(Exception):
    """Error de validacion con shape estable para la capa de aplicacion.

    Se usa cuando Pydantic o una validacion manual detectan errores, pero el
    servicio necesita devolverlos agrupados por campo en el formato que esperan
    routers, tests y clientes del dominio.
    """

    def __init__(self, errors: dict[str, list[str]]):
        # ``errors`` mantiene el contrato ``campo -> lista de mensajes`` para
        # que el borde HTTP no tenga que reinterpretar errores del framework.
        self.errors = errors
        super().__init__("Validation error")
