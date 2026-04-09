"""Paquete HTTP del servicio de notificaciones.

Se evita importar `app` aquí para que el paquete no tenga side effects al
resolverse y para que el entrypoint standalone pueda cargar `http_api.app`
sin ciclos de import innecesarios.
"""

__all__: list[str] = []
