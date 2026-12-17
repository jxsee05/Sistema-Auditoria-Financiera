"""Pruebas de RF-07: ejecutar la detección sobre un rango o un lote,
con parámetros configurables y ejecución registrada.

Criterio de aceptación:
    Se elige el rango o lote y los parámetros del modelo; la ejecución
    queda registrada.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.esquemas import DeteccionEntrada
from app.api.routers.deteccion import ejecutar as endpoint_ejecutar
from app.db.modelos import EjecucionModelo
from fastapi.testclient import TestClient

ESCENARIO = {
    "cantidad": 40,
    "inicio": "2026-03-01T00:00:00",
    "fin": "2026-03-08T00:00:00",
    "tasa_anomalias": 0.1,
    "semilla": 7,
}


def _preparar(api: TestClient) -> int:
    """Cliente + dos cuentas + un lote de 40; devuelve el id del lote."""
    api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente Detección",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 0},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 0},
            ],
        },
    )
    respuesta = api.post("/simulador/lotes", json=ESCENARIO)
    return respuesta.json()["id"]


def test_ejecutar_sobre_lote(api: TestClient) -> None:
    lote_id = _preparar(api)

    respuesta = api.post(
        "/deteccion/ejecutar",
        json={"lote_id": lote_id, "k_alertas": 10, "semilla": 3},
    )

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["n_transacciones"] == 40
    assert cuerpo["n_alertas"] == 10
    assert cuerpo["version_modelo"].startswith("isolation_forest")
    assert cuerpo["rango_inicio"] is not None
    assert cuerpo["rango_fin"] is not None


def test_ejecutar_sobre_rango_de_fechas(api: TestClient) -> None:
    _preparar(api)

    respuesta = api.post(
        "/deteccion/ejecutar",
        json={
            "rango_inicio": "2026-03-01T00:00:00",
            "rango_fin": "2026-03-08T23:59:59",
            "k_alertas": 5,
        },
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["n_transacciones"] == 40


def test_requiere_lote_o_rango(api: TestClient) -> None:
    respuesta = api.post("/deteccion/ejecutar", json={})

    assert respuesta.status_code == 400
    assert "lote_id o un rango" in respuesta.json()["detail"]


def test_lote_inexistente_da_404(api: TestClient) -> None:
    respuesta = api.post("/deteccion/ejecutar", json={"lote_id": 9999})

    assert respuesta.status_code == 404


def test_rango_sin_transacciones_da_400(api: TestClient) -> None:
    _preparar(api)

    respuesta = api.post(
        "/deteccion/ejecutar",
        json={"rango_inicio": "2027-01-01T00:00:00", "rango_fin": "2027-01-02T00:00:00"},
    )

    assert respuesta.status_code == 400
    assert "No hay transacciones" in respuesta.json()["detail"]


def test_parametros_invalidos_rechazados(api: TestClient) -> None:
    lote_id = _preparar(api)

    respuesta = api.post(
        "/deteccion/ejecutar",
        json={"lote_id": lote_id, "contamination": 0.9},
    )

    assert respuesta.status_code == 400
    assert "contamination" in respuesta.json()["detail"]


def test_ejecucion_queda_registrada(api: TestClient, bd: Session) -> None:
    """RF-07/RF-10: versión, parámetros y rango consultables."""
    lote_id = _preparar(api)

    api.post(
        "/deteccion/ejecutar",
        json={
            "lote_id": lote_id,
            "semilla": 99,
            "n_estimators": 150,
            "k_alertas": 7,
        },
    )

    ejecucion = bd.execute(select(EjecucionModelo)).scalars().one()
    assert ejecucion.version_modelo.startswith("isolation_forest")
    assert ejecucion.parametros["semilla"] == 99
    assert ejecucion.parametros["n_estimators"] == 150
    assert ejecucion.parametros["k_alertas"] == 7
    assert "monto_vs_promedio_origen" in ejecucion.parametros["variables"]
    assert ejecucion.n_transacciones == 40
    assert ejecucion.rango_inicio <= ejecucion.rango_fin
