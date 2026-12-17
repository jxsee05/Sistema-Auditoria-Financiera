"""Endpoints de auditoría (RF-11).

RN-03: registrar una decisión no convierte la alerta en fraude
confirmado; es el juicio del auditor registrado en el sistema.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.esquemas import RevisionEntrada, RevisionSalida
from app.api.seguridad import ROL_AUDITOR
from app.auditoria import revision as servicio_revision
from app.db.sesion import obtener_sesion
from app.simulador.errores import ErrorDeRegla, RegistroNoEncontrado

router = APIRouter(prefix="/auditoria", tags=["auditoria"])


def _traducir(error: ValueError) -> HTTPException:
    if isinstance(error, RegistroNoEncontrado):
        return HTTPException(status_code=404, detail=str(error))
    return HTTPException(status_code=400, detail=str(error))


@router.post(
    "/alertas/{alerta_id}/revisiones", status_code=201, response_model=RevisionSalida
)
def crear_revision(
    alerta_id: int,
    datos: RevisionEntrada,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_AUDITOR),
) -> RevisionSalida:
    """Confirma o descarta una alerta con comentario y tiempo (RF-11)."""
    try:
        revision = servicio_revision.revisar_alerta(
            sesion,
            alerta_id=alerta_id,
            auditor=datos.auditor,
            decision=datos.decision,
            comentario=datos.comentario,
            segundos_revision=datos.segundos_revision,
        )
        sesion.commit()
    except (ErrorDeRegla, RegistroNoEncontrado) as error:
        sesion.rollback()
        raise _traducir(error) from error

    return RevisionSalida.model_validate(revision)


@router.get(
    "/alertas/{alerta_id}/revisiones", response_model=list[RevisionSalida]
)
def listar_revisiones(
    alerta_id: int,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_AUDITOR),
) -> list[RevisionSalida]:
    """Historial de revisiones de una alerta (RN-04: solo se agregan)."""
    try:
        revisiones = servicio_revision.historial_revisiones(sesion, alerta_id)
    except RegistroNoEncontrado as error:
        raise _traducir(error) from error

    return [RevisionSalida.model_validate(revision) for revision in revisiones]
