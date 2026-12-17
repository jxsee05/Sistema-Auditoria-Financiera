"""Líneas base de reglas para comparar con el detector (RF-14).

Dos líneas base, ambas evaluadas con el MISMO número de alertas k:

1. `linea_base_monto`: ordena por monto y toma los k mayores; el monto
   es además su puntaje para el AUC.
2. `linea_base_reglas`: puntúa con reglas combinadas — monto alto
   (por encima del percentil del lote), madrugada (hora < 6) y moneda
   inusual para la cuenta de origen — y toma los k de mayor puntaje.

Este módulo NO lee `verdad_referencia` (RNF-02): solo trabaja con las
transacciones del lote.
"""

from __future__ import annotations

import numpy as np

from app.db.modelos import Transaccion

# Percentil que define "monto alto" en la línea base de reglas.
PERCENTIL_MONTO_ALTO = 95.0
# Hora límite de la regla de madrugada (00:00 a 05:59).
HORA_MADRUGADA = 6


def puntaje_monto(transacciones: list[Transaccion]) -> np.ndarray:
    """Puntaje = monto de la transacción (para el AUC de la línea base)."""
    return np.array([float(t.monto) for t in transacciones], dtype=float)


def puntaje_reglas(
    transacciones: list[Transaccion],
    monedas_cuenta: dict[int, str],
    percentil_monto: float = PERCENTIL_MONTO_ALTO,
) -> np.ndarray:
    """Suma de reglas cumplidas (0 a 3): monto alto, madrugada, moneda."""
    montos = puntaje_monto(transacciones)
    umbral = (
        float(np.percentile(montos, percentil_monto))
        if len(montos) > 1
        else float(montos[0]) if len(montos) else 0.0
    )

    puntajes = np.zeros(len(transacciones), dtype=float)
    for indice, transaccion in enumerate(transacciones):
        reglas = 0
        if float(transaccion.monto) > umbral:
            reglas += 1
        if transaccion.fecha_hora.hour < HORA_MADRUGADA:
            reglas += 1
        tipica = monedas_cuenta.get(
            transaccion.cuenta_origen_id, str(transaccion.moneda)
        ).upper()
        if str(transaccion.moneda).upper() != tipica:
            reglas += 1
        puntajes[indice] = reglas
    return puntajes
