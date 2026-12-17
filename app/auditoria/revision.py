"""Revisión de alertas por el auditor (RF-11, RN-03, RN-04).

Criterio de aceptación:
    La decisión y el comentario quedan guardados. Se registra el tiempo
    de revisión de cada alerta.

Reglas aplicadas:
    - RN-03: una alerta no es prueba de fraude; la decisión es del
      auditor.
    - RN-04: las decisiones se agregan como `revisiones` nuevas y nunca
      se sobrescriben. El campo `alertas.estado` solo refleja la última
      decisión para poder mostrarla; el historial es la tabla
      `revisiones`.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.modelos import (
    Alerta,
    DecisionRevision,
    EstadoAlerta,
    Revision,
)
from app.simulador.errores import ErrorDeRegla, RegistroNoEncontrado

# Decisión → estado resultante de la alerta.
_ESTADO_POR_DECISION = {
    DecisionRevision.confirmada.value: EstadoAlerta.confirmada.value,
    DecisionRevision.descartada.value: EstadoAlerta.descartada.value,
}


def revisar_alerta(
    sesion: Session,
    *,
    alerta_id: int,
    auditor: str,
    decision: str,
    comentario: str | None = None,
    segundos_revision: int | None = None,
) -> Revision:
    """Registra una revisión del auditor sobre una alerta (RF-11).

    - `decision` debe ser `confirmada` o `descartada`.
    - `segundos_revision` (>= 0) mide el tiempo que tardó la revisión.
    - Siempre agrega una fila nueva a `revisiones` (RN-04).
    """
    if not auditor or not auditor.strip():
        raise ErrorDeRegla("Indique el nombre del auditor.")
    if decision not in _ESTADO_POR_DECISION:
        raise ErrorDeRegla(
            f"Decisión inválida: '{decision}'. Use "
            + " o ".join(sorted(_ESTADO_POR_DECISION))
            + "."
        )
    if segundos_revision is not None and segundos_revision < 0:
        raise ErrorDeRegla("El tiempo de revisión no puede ser negativo.")

    alerta = sesion.get(Alerta, alerta_id)
    if alerta is None:
        raise RegistroNoEncontrado(f"No existe la alerta {alerta_id}.")

    revision = Revision(
        alerta_id=alerta.id,
        auditor=auditor.strip(),
        decision=decision,
        comentario=comentario.strip() if comentario else None,
        segundos_revision=segundos_revision,
    )
    sesion.add(revision)

    # RN-04: el estado es un espejo de la última decisión; el historial
    # completo queda en `revisiones` y jamás se borra.
    alerta.estado = _ESTADO_POR_DECISION[decision]
    sesion.flush()
    return revision


def historial_revisiones(sesion: Session, alerta_id: int) -> list[Revision]:
    """Todas las revisiones de una alerta, de la más reciente a la más
    antigua (append-only, RN-04)."""
    existe = sesion.get(Alerta, alerta_id)
    if existe is None:
        raise RegistroNoEncontrado(f"No existe la alerta {alerta_id}.")

    consulta = (
        select(Revision)
        .where(Revision.alerta_id == alerta_id)
        .order_by(Revision.fecha.desc(), Revision.id.desc())
    )
    return list(sesion.scalars(consulta))
