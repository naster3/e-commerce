"""Application-layer exceptions."""


class ServiceValidationError(Exception):
    """Raised when validated request data still needs a service-shaped error."""

    def __init__(self, errors: dict[str, list[str]]):
        self.errors = errors
        super().__init__("Validation error")
