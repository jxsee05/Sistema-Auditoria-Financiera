"""Carga de la verdad de referencia (RF-14, RNF-02).

Único punto del sistema (junto con el inyector) que LEE
`verdad_referencia`. Solo se registran las anomalías inyectadas: una
transacción sin etiqueta se considera normal.

La evaluación solo admite lotes generados por el simulador con
inyección (`lotes.modo == 'escenario'`), nunca manuales ni importados.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.modelos import Lote, ModoLote, VerdadReferencia
from app.simulador.errores import ErrorDeRegla, RegistroNoEncontrado


def obtener_lote_evaluable(sesion: Session, lote_id: int) -> Lote:
    """El lote debe existir y ser de escenario (con inyección)."""
    lote = sesion.get(Lote, lote_id)
    if lote is None:
        raise RegistroNoEncontrado(f"No existe el lote {lote_id}.")
    if lote.modo != ModoLote.escenario.value:
        raise ErrorDeRegla(
            "La evaluación solo admite lotes generados por el simulador "
            f"(modo 'escenario'); el lote {lote_id} es '{lote.modo}'."
        )
    return lote


def cargar_etiquetas(sesion: Session, lote_id: int) -> dict[int, str]:
    """Anomalías inyectadas del lote: transaccion_id → tipología (RF-14).

    Las transacciones sin etiqueta se consideran normales.
    """
    filas = sesion.execute(
        select(
            VerdadReferencia.transaccion_id,
            VerdadReferencia.tipologia,
        ).where(
            VerdadReferencia.lote_id == lote_id,
            VerdadReferencia.es_anomalia.is_(True),
        )
    ).all()
    return {
        int(transaccion_id): str(tipologia or "sin_tipologia")
        for transaccion_id, tipologia in filas
    }
