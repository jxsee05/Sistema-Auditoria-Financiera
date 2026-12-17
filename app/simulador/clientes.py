"""Alta de clientes y cuentas simuladas (RF-01).

Criterio de aceptación:
    Se crea un cliente con al menos una cuenta. No se permiten cuentas
    duplicadas (mismo banco y moneda dentro del mismo cliente).
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.modelos import Cliente, Cuenta
from app.simulador.constantes import moneda_valida
from app.simulador.errores import ErrorDeRegla


@dataclass
class CuentaNueva:
    """Datos de una cuenta a crear (RF-01)."""

    banco: str
    moneda: str
    saldo_inicial: float = 0.0


def crear_cliente(
    sesion: Session,
    *,
    nombre_simulado: str,
    cuentas: list[CuentaNueva],
    segmento: str | None = None,
) -> Cliente:
    """Crea un cliente con una o más cuentas y lo persiste.

    Validaciones (RN-01):
        - nombre no vacío;
        - al menos una cuenta;
        - banco no vacío, moneda con formato ISO 4217, saldo >= 0;
        - sin cuentas duplicadas (banco + moneda repetidos).
    """
    if not nombre_simulado or not nombre_simulado.strip():
        raise ErrorDeRegla("El nombre del cliente no puede estar vacío.")

    if not cuentas:
        raise ErrorDeRegla(
            "El cliente debe tener al menos una cuenta (RF-01)."
        )

    vistos: set[tuple[str, str]] = set()
    for cuenta in cuentas:
        if not cuenta.banco or not cuenta.banco.strip():
            raise ErrorDeRegla("El banco de la cuenta no puede estar vacío.")
        if not moneda_valida(cuenta.moneda):
            raise ErrorDeRegla(
                f"Moneda inválida: '{cuenta.moneda}'. Use tres letras "
                "mayúsculas, por ejemplo PEN o USD."
            )
        if cuenta.saldo_inicial < 0:
            raise ErrorDeRegla("El saldo inicial no puede ser negativo.")

        clave = (cuenta.banco.strip().lower(), cuenta.moneda)
        if clave in vistos:
            raise ErrorDeRegla(
                f"Cuenta duplicada: ya se registró {cuenta.banco} "
                f"en {cuenta.moneda} para este cliente."
            )
        vistos.add(clave)

    cliente = Cliente(
        nombre_simulado=nombre_simulado.strip(),
        segmento=segmento.strip() if segmento else None,
    )
    sesion.add(cliente)
    sesion.flush()

    for cuenta in cuentas:
        sesion.add(
            Cuenta(
                cliente_id=cliente.id,
                banco=cuenta.banco.strip(),
                moneda=cuenta.moneda,
                saldo_inicial=cuenta.saldo_inicial,
            )
        )
    sesion.flush()
    return cliente


def listar_clientes(sesion: Session) -> list[Cliente]:
    """Todos los clientes ordenados por alta reciente primero."""
    return list(sesion.scalars(select(Cliente).order_by(Cliente.id.desc())))


def cuentas_del_cliente(sesion: Session, cliente_id: int) -> list[Cuenta]:
    """Cuentas de un cliente (vacío si el cliente no existe)."""
    return list(
        sesion.scalars(
            select(Cuenta).where(Cuenta.cliente_id == cliente_id).order_by(Cuenta.id)
        )
    )
