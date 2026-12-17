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
    """El lote debe existir y ser evaluable.

    Se admiten dos clases de lotes:
    - `modo == 'escenario'`: lote generado por el simulador con inyección
      de anomalías (el caso habitual).
    - `modo == 'importado'`: lote importado desde un dataset externo
      (IBM AML) que porte etiquetas de verdad (`tiene_etiquetas == True`).
    - Cualquier otro modo (``'manual'``) queda fuera de la evaluación.
    """
    lote = sesion.get(Lote, lote_id)
    if lote is None:
        raise RegistroNoEncontrado(f"No existe el lote {lote_id}.")
    if lote.modo == ModoLote.escenario.value:
        # comportamiento habitual: debe tener anomalías inyectadas
        etiquetas = cargar_etiquetas(sesion, lote.id)
        if not etiquetas:
            raise ErrorDeRegla(
                "El lote de escenario no tiene anomalías inyectadas; "
                "la evaluación requiere un lote generado con inyección."
            )
    elif lote.modo == ModoLote.importado.value:
        # lote importado: solo es evaluable si trae etiquetas
        if not lote.tiene_etiquetas:
            raise ErrorDeRegla(
                "Lote importado sin etiquetas; no puede evaluarse. "
                "Use la importación con dataset que incluya Is Laundering=1."
            )
        # Para importados, la verdad ya está en verdad_referencia (inyector),
        # así que cargar_etiquetas está disponible pero no es obligatorio
        # para que la evaluación proceda; el módulo de evaluación sabrá
        # que las tipologias son 'lavado_ibm'.
    else:
        raise ErrorDeRegla(
            f"Modo de lote '{lote.modo}' no admite evaluación (solo 'escenario' "
            "o 'importado')."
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
