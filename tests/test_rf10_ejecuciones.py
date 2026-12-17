"""Pruebas de RF-10: registrar y consultar versión, parámetros y rango
de cada ejecución.

Criterio de aceptación:
    Cada ejecución es consultable con su versión, parámetros y rango.
"""

from __future__ import annotations

from fastapi.testclient import TestClient


def _preparar(api: TestClient) -> int:
    api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente Ejecuciones",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 0},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 0},
            ],
        },
    )
    lote = api.post(
        "/simulador/lotes",
        json={
            "cantidad": 20,
            "inicio": "2026-03-01T00:00:00",
            "fin": "2026-03-08T00:00:00",
            "tasa_anomalias": 0.1,
            "semilla": 2,
        },
    ).json()
    return lote["id"]


def test_listar_y_obtener_ejecucion(api: TestClient) -> None:
    lote_id = _preparar(api)
    creada = api.post(
        "/deteccion/ejecutar",
        json={"lote_id": lote_id, "semilla": 8, "k_alertas": 4},
    ).json()

    detalle = api.get(f"/deteccion/ejecuciones/{creada['ejecucion_id']}")

    assert detalle.status_code == 200
    cuerpo = detalle.json()
    assert cuerpo["version_modelo"].startswith("isolation_forest")
    assert cuerpo["parametros"]["semilla"] == 8
    assert cuerpo["parametros"]["k_alertas"] == 4
    assert cuerpo["rango_inicio"] <= cuerpo["rango_fin"]
    assert cuerpo["n_transacciones"] == 20
    assert cuerpo["n_alertas"] == 4

    lista = api.get("/deteccion/ejecuciones")
    assert lista.status_code == 200
    assert len(lista.json()) == 1


def test_ejecucion_inexistente_da_404(api: TestClient) -> None:
    assert api.get("/deteccion/ejecuciones/9999").status_code == 404
