"""Helpers para imprimir banners simples de arranque standalone."""

from __future__ import annotations

from typing import Any, Iterable


def print_startup_banner(title: str, lines: Iterable[str | tuple[str, Any]]) -> None:
    """Imprime un bloque corto y uniforme de informacion de arranque."""

    divider = "=" * 50
    print(divider)
    print(title)
    print(divider)
    for line in lines:
        if isinstance(line, tuple):
            label, value = line
            print(f"{label}: {value}")
        else:
            print(line)
    print(divider)
