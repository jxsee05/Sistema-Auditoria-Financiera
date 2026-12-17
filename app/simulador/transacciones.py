"""Registro de transacciones manuales (RF-02) sobre el histórico (RF-05).

Criterio de aceptación de RF-02:
    Valida monto > 0, cuentas existentes y origen distinto de destino.
    La transacción aparece de inmediato en el historial.

Cada transacción manual crea su propio lote (modo `manual`) para cumplir
RF-05: toda transacción registra su lote y su origen.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.modelos import Cuenta, Lote, ModoLote, OrigenDato, Transaccion
from app.simulador.constantes import canal_valido, moneda_valida
from app.simulador.errores import ErrorDeRegla, RegistroNoEncontrado


def _cuenta_o_falla(sesion: Session, cuenta_id: int) -> Cuenta:
    cuenta = sesion.get(Cuenta, cuenta_id)
    if cuenta is None:
        raise RegistroNoEncontrado(
            f"No existe la cuenta con id {cuenta_id}."
        )
    return cuenta


def registrar_transaccion(
    sesion: Session,
    *,
    cuenta_origen_id: int,
    cuenta_destino_id: int,
    monto: float,
    moneda: str,
    canal: str,
    fecha_hora: datetime,
    tipo_operacion: str | None = None,
) -> Transaccion:
    """Valida (RN-01) y guarda una transacción manual en el histórico."""
    # RN-01: monto > 0
    if monto <= 0:
        raise ErrorDeRegla("El monto debe ser mayor que cero.")

    # RN-01: origen distinto de destino
    if cuenta_origen_id == cuenta_destino_id:
        raise ErrorDeRegla(
            "La cuenta de origen debe ser distinta de la de destino."
        )

    # RN-01: cuentas existentes
    origen = _cuenta_o_falla(sesion, cuenta_origen_id)
    destino = _cuenta_o_falla(sesion, cuenta_destino_id)

    # RN-01: moneda y canal válidos
    if not moneda_valida(moneda):
        raise ErrorDeRegla(
            f"Moneda inválida: '{moneda}'. Use tres letras mayúsculas."
        )
    if not canal_valido(canal):
        raise ErrorDeRegla(
            f"Canal inválido: '{canal}'. Canales admitidos: "
            + ", ".join(sorted({c for c in __import__("app.simulador.constantes", fromlist=["CANALES_VALIDOS"]).CANALES_VALIDOS}))
            + "."
        )

    # RF-05: lote propio de la transacción manual.
    lote = Lote(modo=ModoLote.manual.value)
    sesion.add(lote)
    sesion.flush()

    transaccion = Transaccion(
        fecha_hora=fecha_hora,
        cuenta_origen_id=origen.id,
        cuenta_destino_id=destino.id,
        monto=monto,
        moneda=moneda,
        canal=canal,
        tipo_operacion=tipo_operacion,
        lote_id=lote.id,
        origen_dato=OrigenDato.manual.value,
    )
    sesion.add(transaccion)
    sesion.flush()
    return transaccion


def historial(
    sesion: Session,
    *,
    lote_id: int | None = None,
    desde: datetime | None = None,
    hasta: datetime | None = None,
    limite: int = 100,
) -> list[Transaccion]:
    """Histórico de transacciones con filtros opcionales (RF-05)."""
    consulta = select(Transaccion).order_by(
        Transaccion.fecha_hora.desc(), Transaccion.id.desc()
    )
    if lote_id is not None:
        consulta = consulta.where(Transaccion.lote_id == lote_id)
    if desde is not None:
        consulta = consulta.where(Transaccion.fecha_hora >= desde)
    if hasta is not None:
        consulta = consulta.where(Transaccion.fecha_hora <= hasta)
    consulta = consulta.limit(limite)
    return list(sesion.scalars(consulta))
