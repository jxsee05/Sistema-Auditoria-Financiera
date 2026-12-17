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
    velocidad_origen       operaciones previas de la misma cuenta de origen
                              dentro de la ventana configurable (sin mirar
                              el futuro: solo cuenta lo anterior a la
                              transacción; RNF-10)

`variables` es la lista canónica que se guarda en los parámetros de la
ejecución (RF-10) y que se usa para explicar cada alerta (RF-09).
"""

from __future__ import annotations

import bisect
from datetime import datetime, timedelta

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
    "velocidad_origen",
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


def velocidades_por_transaccion(
    sesion: Session,
    transacciones: list[Transaccion],
    ventana_minutos: int,
) -> dict[int, int]:
    """Operaciones previas de la misma cuenta dentro de la ventana (RNF-10).

    Para cada transacción cuenta las operaciones de su cuenta de origen
    en la ventana `[fecha − ventana, fecha)` del histórico COMPLETO:
    solo lo anterior a la transacción, nunca el futuro ni ella misma
    (se desempata por id ante empates de fecha).
    """
    velocidades = {transaccion.id: 0 for transaccion in transacciones}
    if not transacciones:
        return velocidades
    if ventana_minutos < 1:
        raise ValueError("La ventana de velocidad debe ser al menos 1 minuto.")

    filas = sesion.execute(
        select(
            Transaccion.id,
            Transaccion.cuenta_origen_id,
            Transaccion.fecha_hora,
        ).order_by(
            Transaccion.cuenta_origen_id,
            Transaccion.fecha_hora,
            Transaccion.id,
        )
    ).all()

    # Índice por cuenta: fechas e ids paralelos (orden (fecha, id)).
    fechas_por_cuenta: dict[int, list[datetime]] = {}
    ids_por_cuenta: dict[int, list[int]] = {}
    for transaccion_id, cuenta_id, fecha in filas:
        fechas_por_cuenta.setdefault(int(cuenta_id), []).append(fecha)
        ids_por_cuenta.setdefault(int(cuenta_id), []).append(int(transaccion_id))

    for transaccion in transacciones:
        fechas = fechas_por_cuenta.get(transaccion.cuenta_origen_id)
        if not fechas:
            continue
        ids = ids_por_cuenta[transaccion.cuenta_origen_id]

        # Extremo derecho: anteriores en el tiempo, excluyendo la misma
        # transacción (y las de id mayor con la misma marca de fecha).
        derecha = bisect.bisect_left(fechas, transaccion.fecha_hora)
        while (
            derecha < len(fechas)
            and fechas[derecha] == transaccion.fecha_hora
            and ids[derecha] < transaccion.id
        ):
            derecha += 1

        inicio = transaccion.fecha_hora - timedelta(minutes=ventana_minutos)
        izquierda = bisect.bisect_left(fechas, inicio)

        velocidades[transaccion.id] = max(derecha - izquierda, 0)

    return velocidades


def construir_variables(
    transacciones: list[Transaccion],
    promedios: dict[int, float],
    velocidades: dict[int, int] | None = None,
) -> pd.DataFrame:
    """DataFrame de variables con índice `transaccion_id` y orden estable.

    Las transacciones sin historial previo usan ratio 1.0 (su monto es
    su propio promedio inicial) y velocidad 0.
    """
    if velocidades is None:
        velocidades = {}

    ids: list[int] = []
    montos: list[float] = []
    horas: list[int] = []
    dias: list[int] = []
    ratios: list[float] = []
    rapides: list[int] = []

    for transaccion in transacciones:
        monto = float(transaccion.monto)
        promedio = promedios.get(transaccion.cuenta_origen_id, 0.0)
        fecha: datetime = transaccion.fecha_hora

        ids.append(transaccion.id)
        montos.append(monto)
        horas.append(fecha.hour)
        dias.append(fecha.weekday())
        ratios.append(monto / promedio if promedio > 0 else 1.0)
        rapides.append(int(velocidades.get(transaccion.id, 0)))

    marco = pd.DataFrame(
        {
            "monto": montos,
            "log_monto": np.log1p(montos),
            "hora": horas,
            "dia_semana": dias,
            "monto_vs_promedio_origen": ratios,
            "velocidad_origen": rapides,
        },
        index=pd.Index(ids, name="transaccion_id"),
    )
    return marco[list(VARIABLES)]
