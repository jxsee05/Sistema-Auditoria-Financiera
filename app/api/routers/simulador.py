"""Endpoints del simulador.

RF-01 clientes y cuentas | RF-02 transacción manual |
RF-03 generación de lotes | RF-04 inyección de anomalías (en generador)
"""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, File, HTTPException
from sqlalchemy.orm import Session

from app.api.esquemas import (
    ClienteEntrada,
    ClienteSalida,
    EscenarioEntrada,
    LoteSalida,
    TransaccionEntrada,
    TransaccionSalida,
)
from app.api.seguridad import CUALQUIER_ROL, ROL_OPERADOR
from app.db.sesion import obtener_sesion
from app.simulador import clientes as servicio_clientes
from app.simulador import generador as servicio_generador
from app.simulador import importador as servicio_importador
from app.simulador import transacciones as servicio_transacciones
from app.simulador.errores import ErrorDeRegla, RegistroNoEncontrado

router = APIRouter(prefix="/simulador", tags=["simulador"])


def _traducir_error(error: ValueError) -> HTTPException:
    """Mapea errores del dominio a HTTP con mensaje en español (RNF-05)."""
    if isinstance(error, RegistroNoEncontrado):
        return HTTPException(status_code=404, detail=str(error))
    return HTTPException(status_code=400, detail=str(error))


# ---------------------------------------------------------------------------
# RF-01: clientes y cuentas
# ---------------------------------------------------------------------------

@router.post("/clientes", status_code=201, response_model=ClienteSalida)
def crear_cliente(
    datos: ClienteEntrada,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_OPERADOR),
) -> ClienteSalida:
    """Registra un cliente con al menos una cuenta (RF-01)."""
    try:
        cliente = servicio_clientes.crear_cliente(
            sesion,
            nombre_simulado=datos.nombre_simulado,
            segmento=datos.segmento,
            cuentas=[
                servicio_clientes.CuentaNueva(
                    banco=cuenta.banco,
                    moneda=cuenta.moneda,
                    saldo_inicial=cuenta.saldo_inicial,
                )
                for cuenta in datos.cuentas
            ],
        )
        sesion.commit()
    except ErrorDeRegla as error:
        sesion.rollback()
        raise _traducir_error(error) from error

    # Recarga con las cuentas para la respuesta.
    sesion.refresh(cliente, attribute_names=["cuentas"])
    return ClienteSalida.model_validate(cliente)


@router.get("/clientes", response_model=list[ClienteSalida])
def listar_clientes(
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(CUALQUIER_ROL),
) -> list[ClienteSalida]:
    """Lista los clientes registrados (RF-01)."""
    return [
        ClienteSalida.model_validate(cliente)
        for cliente in servicio_clientes.listar_clientes(sesion)
    ]


# ---------------------------------------------------------------------------
# RF-02: transacción manual
# ---------------------------------------------------------------------------

@router.post("/transacciones", status_code=201, response_model=TransaccionSalida)
def registrar_transaccion(
    datos: TransaccionEntrada,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_OPERADOR),
) -> TransaccionSalida:
    """Registra una transacción manual validando RN-01 (RF-02)."""
    try:
        transaccion = servicio_transacciones.registrar_transaccion(
            sesion,
            cuenta_origen_id=datos.cuenta_origen_id,
            cuenta_destino_id=datos.cuenta_destino_id,
            monto=datos.monto,
            moneda=datos.moneda,
            canal=datos.canal,
            fecha_hora=datos.fecha_hora,
            tipo_operacion=datos.tipo_operacion,
        )
        sesion.commit()
    except (ErrorDeRegla, RegistroNoEncontrado) as error:
        sesion.rollback()
        raise _traducir_error(error) from error

    return TransaccionSalida.model_validate(transaccion)


@router.get("/transacciones", response_model=list[TransaccionSalida])
def listar_transacciones(
    lote_id: int | None = None,
    desde: str | None = None,
    hasta: str | None = None,
    limite: int = 100,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(CUALQUIER_ROL),
) -> list[TransaccionSalida]:
    """Histórico de transacciones con filtros opcionales (RF-02, RF-05)."""
    desde_dt = datetime.fromisoformat(desde) if desde else None
    hasta_dt = datetime.fromisoformat(hasta) if hasta else None
    return [
        TransaccionSalida.model_validate(transaccion)
        for transaccion in servicio_transacciones.historial(
            sesion,
            lote_id=lote_id,
            desde=desde_dt,
            hasta=hasta_dt,
            limite=limite,
        )
    ]


# ---------------------------------------------------------------------------
# RF-03: generación de lotes por escenario
# ---------------------------------------------------------------------------

@router.post("/lotes", status_code=201, response_model=LoteSalida)
def generar_lote(
    datos: EscenarioEntrada,
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_OPERADOR),
) -> LoteSalida:
    """Genera un lote automático determinista con la semilla dada (RF-03)."""
    escenario = servicio_generador.Escenario(
        cantidad=datos.cantidad,
        inicio=datos.inicio,
        fin=datos.fin,
        tasa_anomalias=datos.tasa_anomalias,
        semilla=datos.semilla,
        canal=datos.canal,
        tipo_operacion=datos.tipo_operacion,
        tipologia=datos.tipologia,
        proporcion_noche=datos.proporcion_noche,
        proporcion_monto_alto=datos.proporcion_monto_alto,
        parametros_tipologia=datos.parametros_tipologia,
    )
    try:
        resultado = servicio_generador.generar_lote(sesion, escenario)
        sesion.commit()
    except ErrorDeRegla as error:
        sesion.rollback()
        raise _traducir_error(error) from error

    lote = resultado.lote
    return LoteSalida(
        id=lote.id,
        creado_en=lote.creado_en,
        modo=lote.modo,
        parametros=lote.parametros,
        semilla=lote.semilla,
        n_transacciones=len(resultado.transacciones),
        n_anomalias=len(resultado.etiquetas),
    )


@router.post(
    "/importar",
    status_code=201,
    response_model=dict,
    summary="Importar dataset IBM AML (RF-06)",
)
def importar_ibm_aml(
    archivo: bytes = File(...),
    sesion: Session = Depends(obtener_sesion),
    _: dict = Depends(ROL_OPERADOR),
) -> dict:
    """Importar un CSV formato IBM Transactions for AML.

    Sube un archivo CSV con las columnas esperadas por el dataset IBM AML.
    Crea clientes, cuentas y transacciones; devuelve el ``lote_id`` y la
    cantidad de etiquetas ``lavado_ibm`` generadas. El caller debe invocar
    ``POST /auth/login`` y usar el token en la cabecera ``Authorization``
    para las operaciones subsiguientes.

    Retorna un diccionario con ``n_filas``, ``n_etiquetas`` y ``lote_id``.
    """
    import io
    from fastapi import File

    archivo_text = io.TextIOWrapper(io.BytesIO(archivo), encoding="utf-8-sig")
    try:
        resultado = servicio_importador.importar_ibm_aml(sesion, archivo_text)
    except ErrorDeRegla as error:
        sesion.rollback()
        raise _traducir_error(error) from error

    return {"lote_id": resultado["lote_id"], "n_filas": resultado["n_filas"], "n_etiquetas": resultado["n_etiquetas"], "mensaje": resultado["mensaje"]}
