"""Indicadores operativos de la auditoría (RF-15).

Criterio de aceptación:
    Muestra el porcentaje de transacciones a revisar, el tiempo
    promedio de revisión y la reducción frente a una revisión por
    muestreo.

Fórmulas (ajuste del S4):
    - % a revisar            = k / n × 100
    - esfuerzo por muestreo  = TP / tasa_base
      (transacciones que habría que revisar al azar para esperar los
      mismos TP que encontró el detector)
    - reducción              = 1 − k / esfuerzo_muestreo
    - tiempo promedio        = media de `segundos_revision`; sin
      revisiones registradas se reporta `null` ("sin datos").

Este módulo NO lee `verdad_referencia` directamente: reutiliza la
evaluación de `app/evaluacion/evaluar.py` (único lector, RNF-02).
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.modelos import Alerta, Revision
from app.evaluacion.evaluar import evaluar_ejecucion
from app.simulador.errores import ErrorDeRegla

# Tasa base de la revisión por muestreo aleatorio (10 % por defecto).
TASA_BASE_DEFECTO = 0.1


def indicadores_operativos(
    sesion: Session,
    ejecucion_id: int,
    *,
    tasa_base: float = TASA_BASE_DEFECTO,
) -> dict:
    """% a revisar, tiempo medio y reducción frente al muestreo (RF-15)."""
    if not 0.0 < tasa_base <= 1.0:
        raise ErrorDeRegla("La tasa base debe estar entre 0 y 1.")

    base = evaluar_ejecucion(sesion, ejecucion_id)

    n = base["n_transacciones"]
    k = base["detector"]["k"]
    tp = base["detector"]["verdaderos_positivos"]

    # Tiempo promedio de revisión de las alertas de esta ejecución.
    segundos = list(
        sesion.scalars(
            select(Revision.segundos_revision)
            .join(Alerta, Revision.alerta_id == Alerta.id)
            .where(
                Alerta.ejecucion_id == ejecucion_id,
                Revision.segundos_revision.is_not(None),
            )
        )
    )
    tiempo_promedio = round(sum(segundos) / len(segundos), 1) if segundos else None

    pct_a_revisar = round(100.0 * k / n, 2) if n else 0.0
    esfuerzo_muestreo = tp / tasa_base
    reduccion = (
        round(1.0 - k / esfuerzo_muestreo, 4) if esfuerzo_muestreo > 0 else None
    )

    faltantes: list[str] = []
    if tiempo_promedio is None:
        faltantes.append("sin datos de tiempo de revisión (no hay revisiones)")
    if reduccion is None:
        faltantes.append("sin datos de reducción (sin verdaderos positivos)")

    return {
        "ejecucion_id": ejecucion_id,
        "tasa_base": tasa_base,
        "n_transacciones": n,
        "k_alertas": k,
        "tp_detector": tp,
        "pct_transacciones_a_revisar": pct_a_revisar,
        "tiempo_revision_promedio_seg": tiempo_promedio,
        "esfuerzo_muestreo": round(esfuerzo_muestreo, 1),
        "reduccion_vs_muestreo": reduccion,
        "nota": "; ".join(faltantes) if faltantes else None,
    }
