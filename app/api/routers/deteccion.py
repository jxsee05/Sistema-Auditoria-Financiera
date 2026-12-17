"""Endpoints de detección (RF-07, RF-08).

Una alerta NO es prueba de fraude: requiere revisión de un auditor
(RN-03). Este módulo jamás consulta `verdad_referencia` (RNF-02).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.api.esquemas import (
    AlertaSalida,
    DashboardSalida,
    DeteccionEntrada,
    EjecucionDetalleSalida,
    EjecucionSalida,
)
from app.auditoria import dashboard as servicio_dashboard
from app.auditoria import exportacion as servicio_exportacion
from app.api.seguridad import ROL_AUDITOR
from app.db.sesion import obtener_sesion
from app.detector import deteccion as servicio_deteccion
from app.detector.modelo import ParametrosDeteccion
from app.simulador.errores import ErrorDeRegla, RegistroNoEncontrado

router = APIRouter(prefix="/deteccion", tags=["deteccion"])


def _traducir(error: ValueError) -> HTTPException:
    """Errores del dominio → HTTP con mensaje en español (RNF-05)."""
    if isinstance(error, RegistroNoEncontrado):
        return HTTPException(status_code=404, detail=str(error))
    return HTTPException(status_code=400, detail=str(error))


@router.post("/ejecutar", status_code=201, response_model=EjecucionSalida)
def ejecutar(
    datos: DeteccionEntrada,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_AUDITOR),
) -> EjecucionSalida:
    """Ejecuta el detector sobre un lote o rango (RF-07) y genera las
    k alertas de mayor riesgo (RF-08)."""
    parametros = ParametrosDeteccion(
        semilla=datos.semilla,
        n_estimators=datos.n_estimators,
        contamination=datos.contamination,
        k_alertas=datos.k_alertas,
        ventana_velocidad_min=datos.ventana_velocidad_min,
    )
    try:
        resultado = servicio_deteccion.ejecutar_deteccion(
            sesion,
            lote_id=datos.lote_id,
            rango_inicio=datos.rango_inicio,
            rango_fin=datos.rango_fin,
            parametros=parametros,
        )
        sesion.commit()
    except (ErrorDeRegla, RegistroNoEncontrado, ValueError) as error:
        sesion.rollback()
        raise _traducir(error) from error

    ejecucion = resultado.ejecucion
    return EjecucionSalida(
        ejecucion_id=ejecucion.id,
        version_modelo=ejecucion.version_modelo,
        n_transacciones=resultado.n_transacciones,
        n_alertas=len(resultado.alertas),
        rango_inicio=ejecucion.rango_inicio,
        rango_fin=ejecucion.rango_fin,
    )


@router.get("/alertas", response_model=list[AlertaSalida])
def listar_alertas(
    ejecucion_id: int,
    limite: int = 100,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_AUDITOR),
) -> list[AlertaSalida]:
    """Las k alertas de mayor riesgo, ordenadas de mayor a menor (RF-08).

    Incluye la explicación de cada una: valor, valor típico y desviación
    de las variables (RF-09). Requieren revisión humana (RN-03).
    """
    try:
        alertas = servicio_deteccion.listar_alertas(
            sesion, ejecucion_id=ejecucion_id, limite=limite
        )
    except RegistroNoEncontrado as error:
        raise _traducir(error) from error

    return [AlertaSalida.model_validate(alerta) for alerta in alertas]


@router.get("/alertas/exportar")
def exportar_alertas(
    ejecucion_id: int,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_AUDITOR),
) -> Response:
    """Descarga las alertas de la ejecución en CSV (RF-13)."""
    try:
        contenido = servicio_exportacion.alertas_a_csv(sesion, ejecucion_id)
    except RegistroNoEncontrado as error:
        raise _traducir(error) from error

    return Response(
        content=contenido.encode("utf-8"),
        media_type="text/csv",
        headers={
            "Content-Disposition": (
                f"attachment; filename=alertas_ejecucion_{ejecucion_id}.csv"
            )
        },
    )


# ---------------------------------------------------------------------------
# RF-10: consulta de ejecuciones
# ---------------------------------------------------------------------------

def _a_detalle(sesion: Session, ejecucion) -> EjecucionDetalleSalida:
    return EjecucionDetalleSalida(
        ejecucion_id=ejecucion.id,
        fecha=ejecucion.fecha,
        version_modelo=ejecucion.version_modelo,
        parametros=ejecucion.parametros,
        rango_inicio=ejecucion.rango_inicio,
        rango_fin=ejecucion.rango_fin,
        n_transacciones=ejecucion.n_transacciones,
        n_alertas=servicio_deteccion.contar_alertas(sesion, ejecucion.id),
    )


@router.get("/ejecuciones", response_model=list[EjecucionDetalleSalida])
def listar_ejecuciones(
    limite: int = 50,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_AUDITOR),
) -> list[EjecucionDetalleSalida]:
    """Lista las ejecuciones del detector con sus parámetros (RF-10)."""
    return [
        _a_detalle(sesion, ejecucion)
        for ejecucion in servicio_deteccion.listar_ejecuciones(sesion, limite=limite)
    ]


@router.get("/ejecuciones/{ejecucion_id}", response_model=EjecucionDetalleSalida)
def obtener_ejecucion(
    ejecucion_id: int,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_AUDITOR),
) -> EjecucionDetalleSalida:
    """Detalle de una ejecución: versión, parámetros y rango (RF-10)."""
    try:
        ejecucion = servicio_deteccion.obtener_ejecucion(sesion, ejecucion_id)
    except RegistroNoEncontrado as error:
        raise _traducir(error) from error
    return _a_detalle(sesion, ejecucion)


# ---------------------------------------------------------------------------
# RF-12: dashboard
# ---------------------------------------------------------------------------

@router.get("/dashboard", response_model=DashboardSalida)
def obtener_dashboard(
    ejecucion_id: int | None = None,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_AUDITOR),
) -> DashboardSalida:
    """Indicadores, distribución del riesgo y alertas por canal y hora (RF-12).

    Sin `ejecucion_id` muestra la última ejecución; se recalcula en cada
    consulta, por lo que se actualiza al ejecutar una nueva detección.
    """
    try:
        datos = servicio_dashboard.construir_dashboard(
            sesion, ejecucion_id=ejecucion_id
        )
    except (ErrorDeRegla, RegistroNoEncontrado) as error:
        raise _traducir(error) from error

    return DashboardSalida(**datos)
