"""Pruebas de RF-12: dashboard con indicadores, distribución del riesgo
y alertas por canal y hora.

Criterio de aceptación:
    El dashboard se actualiza al ejecutar una nueva detección.
"""

from __future__ import annotations

from fastapi.testclient import TestClient


def _preparar(api: TestClient) -> int:
    api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente Dashboard",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 0},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 0},
            ],
        },
    )
    return api.post(
        "/simulador/lotes",
        json={
            "cantidad": 40,
            "inicio": "2026-03-01T00:00:00",
            "fin": "2026-03-08T00:00:00",
            "tasa_anomalias": 0.1,
            "semilla": 6,
        },
    ).json()["id"]


def test_dashboard_con_indicadores(api: TestClient) -> None:
    lote_id = _preparar(api)
    api.post("/deteccion/ejecutar", json={"lote_id": lote_id, "k_alertas": 10})

    respuesta = api.get("/deteccion/dashboard")

    assert respuesta.status_code == 200
    datos = respuesta.json()
    indicadores = datos["indicadores"]

    assert indicadores["n_transacciones"] == 40
    assert indicadores["n_alertas"] == 10
    assert indicadores["pct_alertas"] == 25.0
    assert indicadores["alertas_pendientes"] == 10
    assert 0 <= indicadores["riesgo_promedio"] <= 100

    # Distribución: 10 rangos de riesgo que suman el total de alertas
    assert len(datos["distribucion_riesgo"]) == 10
    assert sum(r["n_alertas"] for r in datos["distribucion_riesgo"]) == 10

    # Canal y hora presentes (el generador usa canal "web")
    assert datos["alertas_por_canal"].get("web") == 10
    assert datos["alertas_por_hora"]  # hay al menos una hora con alertas


def test_dashboard_sin_ejecuciones_da_400(api: TestClient) -> None:
    respuesta = api.get("/deteccion/dashboard")

    assert respuesta.status_code == 400
    assert "no hay ejecuciones" in respuesta.json()["detail"]


def test_dashboard_se_actualiza_con_nueva_deteccion(api: TestClient) -> None:
    """Criterio de RF-12: cambia al ejecutar una nueva detección."""
    lote_id = _preparar(api)

    api.post("/deteccion/ejecutar", json={"lote_id": lote_id, "k_alertas": 4})
    primera = api.get("/deteccion/dashboard").json()
    assert primera["indicadores"]["ejecucion_id"] == 1
    assert primera["indicadores"]["n_alertas"] == 4

    api.post("/deteccion/ejecutar", json={"lote_id": lote_id, "k_alertas": 8})
    segunda = api.get("/deteccion/dashboard").json()

    assert segunda["indicadores"]["ejecucion_id"] == 2
    assert segunda["indicadores"]["n_alertas"] == 8

    # También se puede pedir una ejecución concreta (la anterior)
    anterior = api.get("/deteccion/dashboard?ejecucion_id=1").json()
    assert anterior["indicadores"]["ejecucion_id"] == 1
    assert anterior["indicadores"]["n_alertas"] == 4


def test_dashboard_refleja_revisiones(api: TestClient) -> None:
    """El tiempo medio de revisión aparece tras revisar alertas."""
    lote_id = _preparar(api)
    ejecucion = api.post(
        "/deteccion/ejecutar", json={"lote_id": lote_id, "k_alertas": 3}
    ).json()
    alertas = api.get(
        f"/deteccion/alertas?ejecucion_id={ejecucion['ejecucion_id']}"
    ).json()

    api.post(
        f"/auditoria/alertas/{alertas[0]['id']}/revisiones",
        json={"auditor": "Auditor", "decision": "confirmada",
              "segundos_revision": 60},
    )

    datos = api.get("/deteccion/dashboard").json()

    assert datos["indicadores"]["alertas_confirmadas"] == 1
    assert datos["indicadores"]["tiempo_revision_promedio_seg"] == 60.0
