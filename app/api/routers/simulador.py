"""Endpoints del simulador.

RF-01 clientes y cuentas | RF-02 transacción manual |
RF-03 generación de lotes | RF-04 inyección de anomalías (en generador)
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.esquemas import ClienteEntrada, ClienteSalida
from app.db.sesion import obtener_sesion
from app.simulador import clientes as servicio_clientes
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
def listar_clientes(sesion: Session = Depends(obtener_sesion)) -> list[ClienteSalida]:
    """Lista los clientes registrados (RF-01)."""
    return [
        ClienteSalida.model_validate(cliente)
        for cliente in servicio_clientes.listar_clientes(sesion)
    ]
