"""Dashboard de la auditoría (RF-12).

Criterio de aceptación:
    El dashboard se actualiza al ejecutar una nueva detección.

Se calcula en vivo desde la base de datos (no guarda estado aparte),
por lo que siempre refleja la última ejecución consultada.

Nota: la distribución del riesgo cubre las k alertas persistidas de la
ejecución (RF-08), no el riesgo de todas las transacciones.

Este módulo NO lee `verdad_referencia` (RNF-02).
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.modelos import Alerta, EjecucionModelo, Revision, Transaccion
from app.simulador.errores import ErrorDeRegla, RegistroNoEncontrado

# Rangos de riesgo del histograma (0–10, 10–20, … 90–100).
_RANGOS = [(inicio, inicio + 10) for inicio in range(0, 100, 10)]


def _ejecucion_a_consultar(sesion: Session, ejecucion_id: int | None) -> EjecucionModelo:
    """La indicada, o la más reciente si no se especifica."""
    if ejecucion_id is not None:
        ejecucion = sesion.get(EjecucionModelo, ejecucion_id)
        if ejecucion is None:
            raise RegistroNoEncontrado(f"No existe la ejecución {ejecucion_id}.")
        return ejecucion

    consulta = select(EjecucionModelo).order_by(
        EjecucionModelo.fecha.desc(), EjecucionModelo.id.desc()
    )
    ejecucion = sesion.scalars(consulta).first()
    if ejecucion is None:
        raise ErrorDeRegla("Todavía no hay ejecuciones de detección.")
    return ejecucion


def construir_dashboard(
    sesion: Session, *, ejecucion_id: int | None = None
) -> dict:
    """Indicadores, distribución del riesgo y alertas por canal y hora."""
    ejecucion = _ejecucion_a_consultar(sesion, ejecucion_id)

    alertas = list(
        sesion.scalars(select(Alerta).where(Alerta.ejecucion_id == ejecucion.id))
    )
    ids = [alerta.transaccion_id for alerta in alertas]
    transacciones = (
        list(sesion.scalars(select(Transaccion).where(Transaccion.id.in_(ids))))
        if ids
        else []
    )
    por_id = {transaccion.id: transaccion for transaccion in transacciones}

    # --- Indicadores ---
    por_estado = {"pendiente": 0, "confirmada": 0, "descartada": 0}
    for alerta in alertas:
        por_estado[alerta.estado] = por_estado.get(alerta.estado, 0) + 1

    n_alertas = len(alertas)
    n_transacciones = ejecucion.n_transacciones or 0
    riesgos = [float(alerta.riesgo) for alerta in alertas]

    # Tiempo medio de revisión (RF-15 lo retomará con línea base).
    alerta_ids = [alerta.id for alerta in alertas]
    segundos = (
        list(
            sesion.scalars(
                select(Revision.segundos_revision).where(
                    Revision.alerta_id.in_(alerta_ids),
                    Revision.segundos_revision.is_not(None),
                )
            )
        )
        if alerta_ids
        else []
    )

    indicadores = {
        "ejecucion_id": ejecucion.id,
        "version_modelo": ejecucion.version_modelo,
        "n_transacciones": n_transacciones,
        "n_alertas": n_alertas,
        "pct_alertas": round(100 * n_alertas / n_transacciones, 2)
        if n_transacciones
        else 0.0,
        "riesgo_promedio": round(sum(riesgos) / n_alertas, 2) if n_alertas else 0.0,
        "alertas_pendientes": por_estado.get("pendiente", 0),
        "alertas_confirmadas": por_estado.get("confirmada", 0),
        "alertas_descartadas": por_estado.get("descartada", 0),
        "tiempo_revision_promedio_seg": (
            round(sum(segundos) / len(segundos), 1) if segundos else None
        ),
    }

    # --- Distribución del riesgo (histograma de 10 rangos) ---
    conteo_rangos = {f"{inicio}-{fin}": 0 for inicio, fin in _RANGOS}
    for riesgo in riesgos:
        indice = min(int(riesgo // 10), 9)
        inicio, fin = _RANGOS[indice]
        conteo_rangos[f"{inicio}-{fin}"] += 1
    distribucion = [
        {"rango": rango, "n_alertas": n} for rango, n in conteo_rangos.items()
    ]

    # --- Alertas por canal y por hora ---
    por_canal: dict[str, int] = {}
    por_hora: dict[str, int] = {str(hora): 0 for hora in range(24)}
    for alerta in alertas:
        transaccion = por_id.get(alerta.transaccion_id)
        if transaccion is None:
            continue
        por_canal[transaccion.canal] = por_canal.get(transaccion.canal, 0) + 1
        por_hora[str(transaccion.fecha_hora.hour)] += 1

    return {
        "indicadores": indicadores,
        "distribucion_riesgo": distribucion,
        "alertas_por_canal": por_canal,
        "alertas_por_hora": {h: n for h, n in por_hora.items() if n > 0},
    }
