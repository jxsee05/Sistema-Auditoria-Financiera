"""Pruebas del esquema de datos (S0).

Verifica el criterio de terminado de S0: las ocho tablas del modelo (§7 del
Documento de Requisitos) se crean, y las restricciones de RN-01 aplican a
nivel de base de datos.
"""

from __future__ import annotations

from datetime import datetime

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import Session, sessionmaker

from app.db.modelos import (
    Base,
    Cliente,
    Cuenta,
    Lote,
    ModoLote,
    OrigenDato,
    Transaccion,
)

TABLAS_ESPERADAS = {
    "clientes",
    "cuentas",
    "lotes",
    "transacciones",
    "verdad_referencia",
    "ejecuciones_modelo",
    "alertas",
    "revisiones",
    "usuarios",
}


@pytest.fixture()
def sesion() -> Session:
    """Sesión sobre una base en memoria con el esquema completo."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    s = sessionmaker(bind=engine)()
    try:
        yield s
    finally:
        s.close()
        engine.dispose()


def _crear_base(sesion: Session) -> tuple[Cuenta, Cuenta]:
    """Cliente con dos cuentas y un lote; devuelve (origen, destino)."""
    cliente = Cliente(nombre_simulado="Cliente Prueba", segmento="pyme")
    sesion.add(cliente)
    sesion.flush()

    origen = Cuenta(
        cliente_id=cliente.id, banco="Banco A", moneda="PEN", saldo_inicial=1000
    )
    destino = Cuenta(
        cliente_id=cliente.id, banco="Banco B", moneda="PEN", saldo_inicial=500
    )
    lote = Lote(modo=ModoLote.manual.value, semilla=42)
    sesion.add_all([origen, destino, lote])
    sesion.flush()
    return origen, destino


def test_se_crian_las_ocho_tablas(sesion: Session) -> None:
    tablas = set(inspect(sesion.bind).get_table_names())
    assert tablas == TABLAS_ESPERADAS


def test_historico_acepta_multiples_lotes(sesion: Session) -> None:
    """RF-05: un nuevo lote se suma al histórico sin borrar datos previos."""
    origen, destino = _crear_base(sesion)
    lote2 = Lote(modo=ModoLote.escenario.value, semilla=7)
    sesion.add(lote2)
    sesion.flush()

    for lote_id in (1, lote2.id):
        sesion.add(
            Transaccion(
                fecha_hora=datetime(2026, 1, 1, 10, 0),
                cuenta_origen_id=origen.id,
                cuenta_destino_id=destino.id,
                monto=100,
                moneda="PEN",
                canal="web",
                lote_id=lote_id,
                origen_dato=OrigenDato.simulado.value,
            )
        )
    sesion.flush()

    total = sesion.execute(text("SELECT COUNT(*) FROM transacciones")).scalar()
    assert total == 2


def test_rn01_rechaza_origen_igual_a_destino(sesion: Session) -> None:
    origen, _ = _crear_base(sesion)
    sesion.add(
        Transaccion(
            fecha_hora=datetime(2026, 1, 1, 10, 0),
            cuenta_origen_id=origen.id,
            cuenta_destino_id=origen.id,
            monto=100,
            moneda="PEN",
            canal="web",
            lote_id=1,
            origen_dato=OrigenDato.manual.value,
        )
    )
    with pytest.raises(Exception) as error:
        sesion.flush()
    assert "ck_transacciones_origen_distinto" in str(error.value)


def test_rn01_rechaza_monto_no_positivo(sesion: Session) -> None:
    origen, destino = _crear_base(sesion)
    sesion.add(
        Transaccion(
            fecha_hora=datetime(2026, 1, 1, 10, 0),
            cuenta_origen_id=origen.id,
            cuenta_destino_id=destino.id,
            monto=0,
            moneda="PEN",
            canal="web",
            lote_id=1,
            origen_dato=OrigenDato.manual.value,
        )
    )
    with pytest.raises(Exception) as error:
        sesion.flush()
    assert "ck_transacciones_monto_positivo" in str(error.value)
