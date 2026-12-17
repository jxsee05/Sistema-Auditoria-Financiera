"""Explicación de alertas por desviación de variables (RF-09).

Criterio de aceptación:
    Cada alerta muestra al menos 3 variables con su valor, su valor
    típico y su desviación.

Método: para cada transacción alertada se calcula la desviación de cada
variable respecto al comportamiento típico del propio lote analizado
(media y desviación estándar de la ejecución), y se ordenan por
magnitud de desviación (valor z absoluto).

Isolation Forest no expone importancias nativas, por lo que la
explicación se basa en cuánto se desvía cada variable del patrón del
lote, que es interpretable para el auditor.
"""

from __future__ import annotations

import pandas as pd

# Mínimo de variables a mostrar (criterio de RF-09).
MINIMO_VARIABLES = 3


def explicar_transaccion(
    marco: pd.DataFrame,
    transaccion_id: int,
    *,
    maximo: int | None = None,
) -> list[dict]:
    """Variables de una transacción ordenadas por desviación del típico.

    Devuelve al menos `MINIMO_VARIABLES` entradas (si hay disponibles)
    con: variable, valor, valor_tipico, desviacion (valor − típico),
    desviacion_estandar del lote y z (|desviación| / desviación estándar).
    """
    if transaccion_id not in marco.index:
        return []

    fila = marco.loc[transaccion_id]
    tipico = marco.mean()
    estandar = marco.std(ddof=0).replace(0.0, 1e-9)

    desviaciones = fila - tipico
    z = (desviaciones.abs() / estandar).sort_values(ascending=False)

    limite = maximo or len(z)
    limite = max(limite, MINIMO_VARIABLES)

    return [
        {
            "variable": variable,
            "valor": round(float(fila[variable]), 4),
            "valor_tipico": round(float(tipico[variable]), 4),
            "desviacion": round(float(desviaciones[variable]), 4),
            "desviacion_estandar": round(float(estandar[variable]), 4),
            "z": round(float(z[variable]), 4),
        }
        for variable in z.index[:limite]
    ]


def explicar_alertas(
    marco: pd.DataFrame,
    ids_transaccion: list[int],
) -> dict[int, list[dict]]:
    """Explicación para varias transacciones (una por alerta de la ejecución)."""
    return {
        transaccion_id: explicar_transaccion(marco, transaccion_id)
        for transaccion_id in ids_transaccion
    }
