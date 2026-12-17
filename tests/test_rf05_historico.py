"""Pruebas de RF-05: histórico persistente de solo agregación.

Criterio de aceptación:
    Un nuevo lote se suma al histórico sin borrar datos previos.
    Cada transacción registra su lote y su origen (manual, simulado,
    importado).

Regla RN-04: el histórico es de solo agregación; la API no expone
borrado de transacciones.
"""

from __future__ import annotations

from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api import main as api_main
from app.db.modelos import Cliente, Cuenta, Lote, Transaccion
from app.simulador.generador import Escenario, generar_lote
from app.simulador.transacciones import registrar_transaccion


def _dos_cuentas(sesion: Session) -> tuple[int, int]:
    cliente = Cliente(nombre_simulado="Cliente Histórico")
    sesion.add(cliente)
    sesion.flush()
    cuentas = []
    for banco in ("Banco A", "Banco B"):
        cuenta = Cuenta(
            cliente_id=cliente.id, banco=banco, moneda="PEN", saldo_inicial=0
        )
        sesion.add(cuenta)
        cuentas.append(cuenta)
    sesion.flush()
    return cuentas[0].id, cuentas[1].id


def test_nuevo_lote_suma_sin_borrar(bd: Session) -> None:
    """RF-05: lote 1 (50) + lote 2 (30) = 80 transacciones acumuladas."""
    _dos_cuentas(bd)

    generar_lote(bd, Escenario(cantidad=50, inicio=datetime(2026, 3, 1),
                               fin=datetime(2026, 3, 8)))
    generar_lote(bd, Escenario(cantidad=30, inicio=datetime(2026, 3, 9),
                               fin=datetime(2026, 3, 16)))

    total = bd.execute(select(func.count()).select_from(Transaccion)).scalar()
    lotes = bd.execute(select(func.count()).select_from(Lote)).scalar()

    assert total == 80
    assert lotes == 2


def test_transaccion_manual_y_simulada_conviven(bd: Session) -> None:
    """RF-05: cada transacción conserva su lote y su origen."""
    origen, destino = _dos_cuentas(bd)

    manual = registrar_transaccion(
        bd,
        cuenta_origen_id=origen,
        cuenta_destino_id=destino,
        monto=100,
        moneda="PEN",
        canal="web",
        fecha_hora=datetime(2026, 3, 1, 9, 0),
    )
    resultado = generar_lote(
        bd, Escenario(cantidad=10, inicio=datetime(2026, 3, 1),
                      fin=datetime(2026, 3, 8))
    )

    assert manual.origen_dato == "manual"
    assert manual.lote_id != resultado.lote.id
    assert {t.origen_dato for t in resultado.transacciones} == {"simulado"}
    assert {t.lote_id for t in resultado.transacciones} == {resultado.lote.id}


def test_no_hay_borrado_de_transacciones_en_la_api(api: TestClient) -> None:
    """RN-04: la API no expone DELETE sobre el histórico."""
    rutas_transacciones = [
        ruta
        for ruta in api.app.routes
        if getattr(ruta, "path", "").startswith("/simulador/transacciones")
    ]

    assert rutas_transacciones
    assert all("DELETE" not in getattr(ruta, "methods", set()) for ruta in rutas_transacciones)
    # Ni DELETE genérico sobre el simulador completo:
    assert all(
        "DELETE" not in getattr(ruta, "methods", set())
        for ruta in api.app.routes
        if getattr(ruta, "path", "").startswith("/simulador/")
    )


def test_api_acumula_lotes_consecutivos(api: TestClient) -> None:
    """RF-05 de punta a punta: dos lotes seguidos, nada se pierde."""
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
    escenario = {
        "cantidad": 20,
        "inicio": "2026-03-01T00:00:00",
        "fin": "2026-03-08T00:00:00",
        "tasa_anomalias": 0.0,
        "semilla": 1,
    }

    api.post("/simulador/lotes", json=escenario)
    api.post("/simulador/lotes", json={**escenario, "semilla": 2})

    historial = api.get("/simulador/transacciones?limite=500")

    assert len(historial.json()) == 40
    assert len({t["lote_id"] for t in historial.json()}) == 2
