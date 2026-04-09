"""Helpers compartidos para parsear query params simples."""

from __future__ import annotations


def parse_int_query_value(
    raw_value: str | None,
    *,
    default: int,
    min_value: int = 0,
    max_value: int | None = None,
    invalid_message: str = "must be an integer",
    min_message_template: str = "must be >= {min_value}",
    max_message_template: str = "must be <= {max_value}",
) -> tuple[int | None, str | None]:
    """Parsea un entero opcional y devuelve `(valor, error)`."""

    if raw_value in (None, ""):
        return default, None
    try:
        value = int(raw_value)
    except ValueError:
        return None, invalid_message
    if value < min_value:
        return None, min_message_template.format(min_value=min_value)
    if max_value is not None and value > max_value:
        return None, max_message_template.format(max_value=max_value)
    return value, None
