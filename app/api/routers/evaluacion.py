"""Endpoint de evaluación del detector (RF-14).

Este router NO importa `verdad_referencia` (RNF-02): la consulta la
realiza `app/evaluacion/` y la API solo recibe el dict resultante.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.esquemas import (
    EvaluacionEntrada,
    EvaluacionSalida,
    OperativaSalida,
)
from app.api.seguridad import ROL_AUDITOR
from app.db.sesion import obtener_sesion
from app.evaluacion import evaluar as servicio_evaluacion
from app.evaluacion import operativa as servicio_operativa
from app.simulador.errores import ErrorDeRegla, RegistroNoEncontrado

router = APIRouter(prefix="/evaluacion", tags=["evaluacion"])


def _traducir(error: ValueError) -> HTTPException:
    if isinstance(error, RegistroNoEncontrado):
        return HTTPException(status_code=404, detail=str(error))
    return HTTPException(status_code=400, detail=str(error))


@router.post("/ejecutar", response_model=EvaluacionSalida)
def evaluar(
    datos: EvaluacionEntrada,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_AUDITOR),
) -> EvaluacionSalida:
    """Métricas frente a la verdad y a las líneas base con el mismo k (RF-14)."""
    try:
        resultado = servicio_evaluacion.evaluar_ejecucion(
            sesion, datos.ejecucion_id
        )
    except (ErrorDeRegla, RegistroNoEncontrado) as error:
        raise _traducir(error) from error

    return EvaluacionSalida(**resultado)


@router.get("/operativa", response_model=OperativaSalida)
def operativa(
    ejecucion_id: int,
    tasa_base: float = servicio_operativa.TASA_BASE_DEFECTO,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_AUDITOR),
) -> OperativaSalida:
    """% a revisar, tiempo medio y reducción vs muestreo (RF-15)."""
    try:
        resultado = servicio_operativa.indicadores_operativos(
            sesion, ejecucion_id, tasa_base=tasa_base
        )
    except (ErrorDeRegla, RegistroNoEncontrado) as error:
        raise _traducir(error) from error

    return OperativaSalida(**resultado)
