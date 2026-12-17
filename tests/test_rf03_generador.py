"""Pruebas de RF-03: generar transacciones automáticas por escenario.

Criterio de aceptación:
    Con la misma semilla y parámetros se obtiene exactamente el mismo lote.
"""

from __future__ import annotations

from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.modelos import Cliente, Cuenta, Lote, Transaccion
from app.simulador.generador import Escenario, generar_lote

INICIO = datetime(2026, 3, 1, 0, 0)
FIN = datetime(2026, 3, 8, 0, 0)


def _escenario(**cambios) -> Escenario:
    datos = {
        "cantidad": 40,
        "inicio": INICIO,
        "fin": FIN,
        "tasa_anomalias": 0.10,
        "semilla": 1234,
    }
    datos.update(cambios)
    return Escenario(**datos)


def _dos_cuentas(sesion: Session) -> None:
    cliente = Cliente(nombre_simulado="Cliente Sim")
    sesion.add(cliente)
    sesion.flush()
    for banco in ("Banco A", "Banco B"):
        sesion.add(
            Cuenta(cliente_id=cliente.id, banco=banco, moneda="PEN", saldo_inicial=0)
        )
    sesion.flush()


def test_misma_semilla_da_el_mismo_lote(bd: Session) -> None:
    """RNF-01: misma semilla + mismos parámetros → mismo lote exacto."""
    _dos_cuentas(bd)

    lote1 = generar_lote(bd, _escenario()).lote
    lote2 = generar_lote(bd, _escenario()).lote

    filas1 = [
        (t.fecha_hora, t.cuenta_origen_id, t.cuenta_destino_id, float(t.monto), t.canal)
        for t in bd.query(Transaccion).filter_by(lote_id=lote1.id).order_by(Transaccion.id)
    ]
    filas2 = [
        (t.fecha_hora, t.cuenta_origen_id, t.cuenta_destino_id, float(t.monto), t.canal)
        for t in bd.query(Transaccion).filter_by(lote_id=lote2.id).order_by(Transaccion.id)
    ]

    assert len(filas1) == 40
    assert filas1 == filas2


def test_semilla_distinta_da_lote_distinto(bd: Session) -> None:
    _dos_cuentas(bd)

    lote1 = generar_lote(bd, _escenario()).lote
    lote2 = generar_lote(bd, _escenario(semilla=999)).lote

    montos1 = [t.monto for t in bd.query(Transaccion).filter_by(lote_id=lote1.id)]
    montos2 = [t.monto for t in bd.query(Transaccion).filter_by(lote_id=lote2.id)]

    assert montos1 != montos2


def test_lote_registra_parametros_y_semilla(bd: Session) -> None:
    """RF-10/RNF-04: trazabilidad de la configuración del lote."""
    _dos_cuentas(bd)

    lote = generar_lote(bd, _escenario()).lote

    assert lote.modo == "escenario"
    assert lote.semilla == 1234
    assert lote.parametros["cantidad"] == 40
    assert lote.parametros["tasa_anomalias"] == 0.10


def test_rechaza_tasa_invalida(bd: Session) -> None:
    _dos_cuentas(bd)

    import pytest

    from app.simulador.errores import ErrorDeRegla

    with pytest.raises(ErrorDeRegla):
        generar_lote(bd, _escenario(tasa_anomalias=1.5))


def test_endpoint_genera_lote(api: TestClient) -> None:
    api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente API",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 0},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 0},
            ],
        },
    )

    respuesta = api.post(
        "/simulador/lotes",
        json={
            "cantidad": 25,
            "inicio": "2026-03-01T00:00:00",
            "fin": "2026-03-08T00:00:00",
            "tasa_anomalias": 0.1,
            "semilla": 7,
        },
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["n_transacciones"] == 25
    assert respuesta.json()["semilla"] == 7

    historial = api.get("/simulador/transacciones")
    assert len(historial.json()) == 25
