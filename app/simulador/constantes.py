"""Constantes de validación del simulador.

`CANALES_VALIDOS` es la fuente única de canales admitidos por RN-01.
Para agregar un canal basta con añadirlo a esta tupla (no cambia el
resto del sistema, RNF-10).
"""

from __future__ import annotations

import re

CANALES_VALIDOS: tuple[str, ...] = (
    "web",
    "app",
    "cajero",
    "ventanilla",
    "agente",
)

# Moneda: código de tres letras mayúsculas (ISO 4217), p. ej. PEN, USD, EUR.
_PATTERN_MONEDA = re.compile(r"^[A-Z]{3}$")


def moneda_valida(moneda: str) -> bool:
    """True si `moneda` tiene formato de código ISO 4217."""
    return bool(_PATTERN_MONEDA.match(moneda))


def canal_valido(canal: str) -> bool:
    """True si `canal` está en la lista de canales admitidos (RN-01)."""
    return canal in CANALES_VALIDOS
