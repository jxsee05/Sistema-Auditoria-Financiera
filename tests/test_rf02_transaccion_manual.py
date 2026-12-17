"""Pruebas de RF-02: registrar una transacción manualmente.

Criterio de aceptación:
    Valida monto > 0, cuentas existentes y origen distinto de destino.
    La transacción aparece de inmediato en el historial.
"""

from __future__ import annotations

from fastapi.testclient import TestClient


def _crear_cuentas(api: TestClient) -> tuple[int, int]:
    """Crea un cliente con dos cuentas y devuelve (origen, destino)."""
    respuesta = api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente Prueba",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 1000},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 500},
            ],
        },
    )
    cuentas = respuesta.json()["cuentas"]
    return cuentas[0]["id"], cuentas[1]["id"]


def _payload(origen: int, destino: int, **cambios) -> dict:
    datos = {
        "cuenta_origen_id": origen,
        "cuenta_destino_id": destino,
        "monto": 150.50,
        "moneda": "PEN",
        "canal": "web",
        "fecha_hora": "2026-03-01T10:30:00",
    }
    datos.update(cambios)
    return datos


def test_transaccion_manual_aparece_en_historial(api: TestClient) -> None:
    origen, destino = _crear_cuentas(api)

    respuesta = api.post("/simulador/transacciones", json=_payload(origen, destino))
    assert respuesta.status_code == 201
    assert respuesta.json()["origen_dato"] == "manual"
    assert respuesta.json()["lote_id"] > 0

    historial = api.get("/simulador/transacciones")
    assert historial.status_code == 200
    assert len(historial.json()) == 1
    assert historial.json()[0]["monto"] == 150.50


def test_rechaza_monto_no_positivo(api: TestClient) -> None:
    origen, destino = _crear_cuentas(api)

    respuesta = api.post(
        "/simulador/transacciones", json=_payload(origen, destino, monto=0)
    )

    assert respuesta.status_code == 400
    assert "mayor que cero" in respuesta.json()["detail"]


def test_rechaza_origen_igual_a_destino(api: TestClient) -> None:
    origen, _ = _crear_cuentas(api)

    respuesta = api.post(
        "/simulador/transacciones", json=_payload(origen, origen)
    )

    assert respuesta.status_code == 400
    assert "distinta" in respuesta.json()["detail"]


def test_rechaza_cuentas_inexistentes(api: TestClient) -> None:
    origen, destino = _crear_cuentas(api)

    respuesta = api.post(
        "/simulador/transacciones", json=_payload(9999, destino)
    )

    assert respuesta.status_code == 404
    assert "9999" in respuesta.json()["detail"]


def test_rechaza_canal_invalido(api: TestClient) -> None:
    origen, destino = _crear_cuentas(api)

    respuesta = api.post(
        "/simulador/transacciones", json=_payload(origen, destino, canal="paloma")
    )

    assert respuesta.status_code == 400
    assert "Canal inválido" in respuesta.json()["detail"]


def test_filtro_por_lote(api: TestClient) -> None:
    origen, destino = _crear_cuentas(api)
    api.post("/simulador/transacciones", json=_payload(origen, destino))
    lote_id = api.get("/simulador/transacciones").json()[0]["lote_id"]

    filtrado = api.get(f"/simulador/transacciones?lote_id={lote_id}")
    vacio = api.get("/simulador/transacciones?lote_id=9999")

    assert len(filtrado.json()) == 1
    assert vacio.json() == []
