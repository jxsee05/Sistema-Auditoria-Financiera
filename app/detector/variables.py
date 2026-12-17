"""Construcción de variables interpretables para el detector (S2).

El detector de la tesis usa variables que el auditor puede entender
(documento formal §2.2: "Isolation Forest con variables interpretables"),
no componentes PCA opacos.

Variables (nombre → significado):
    monto                  monto de la transacción
    log_monto              logaritmo del monto (reduce el sesgo de cola)
    hora                   hora del día (0–23)
    dia_semana             día de la semana (0 = lunes … 6 = domingo)
    monto_vs_promedio_origen   monto / monto promedio histórico de la cuenta
                              de origen (>1 = más grande de lo habitual)

`variables` es la lista canónica que se guarda en los parámetros de la
ejecución (RF-10) y que S3 usará para explicar cada alerta (RF-09).
"""

from __future__ import annotations

from datetime import datetime

import numpy as np
import pandas as pd
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.modelos import Transaccion

VARIABLES: tuple[str, ...] = (
    "monto",
    "log_monto",
    "hora",
    "dia_semana",
    "monto_vs_promedio_origen",
)


def promedios_por_cuenta(sesion: Session) -> dict[int, float]:
    """Monto promedio histórico por cuenta de origen (valor típico, RF-09)."""
    filas = sesion.execute(
        select(
            Transaccion.cuenta_origen_id,
            func.avg(Transaccion.monto),
        ).group_by(Transaccion.cuenta_origen_id)
    ).all()
    return {int(cuenta_id): float(promedio) for cuenta_id, promedio in filas}


def construir_variables(
    transacciones: list[Transaccion],
    promedios: dict[int, float],
) -> pd.DataFrame:
    """DataFrame de variables con índice `transaccion_id` y orden estable.

    Las transacciones sin historial previo usan ratio 1.0 (su monto es
    su propio promedio inicial).
    """
    ids: list[int] = []
    montos: list[float] = []
    horas: list[int] = []
    dias: list[int] = []
    ratios: list[float] = []

    for transaccion in transacciones:
        monto = float(transaccion.monto)
        promedio = promedios.get(transaccion.cuenta_origen_id, 0.0)
        fecha: datetime = transaccion.fecha_hora

        ids.append(transaccion.id)
        montos.append(monto)
        horas.append(fecha.hour)
        dias.append(fecha.weekday())
        ratios.append(monto / promedio if promedio > 0 else 1.0)

    marco = pd.DataFrame(
        {
            "monto": montos,
            "log_monto": np.log1p(montos),
            "hora": horas,
            "dia_semana": dias,
            "monto_vs_promedio_origen": ratios,
        },
        index=pd.Index(ids, name="transaccion_id"),
    )
    return marco[list(VARIABLES)]
