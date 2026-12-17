"""Pruebas de RF-01: registrar clientes y cuentas simuladas.

Criterio de aceptación:
    Se crea un cliente con al menos una cuenta. No se permiten cuentas
    duplicadas.
"""

from __future__ import annotations

from fastapi.testclient import TestClient


def _cuenta(banco: str = "Banco A", moneda: str = "PEN", saldo: float = 1000) -> dict:
    return {"banco": banco, "moneda": moneda, "saldo_inicial": saldo}


def test_crea_cliente_con_cuentas(api: TestClient) -> None:
    respuesta = api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente Demo",
            "segmento": "pyme",
            "cuentas": [_cuenta(), _cuenta(banco="Banco B", moneda="USD")],
        },
    )

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["nombre_simulado"] == "Cliente Demo"
    assert len(cuerpo["cuentas"]) == 2
    assert cuerpo["cuentas"][0]["saldo_inicial"] == 1000


def test_rechaza_cliente_sin_cuentas(api: TestClient) -> None:
    respuesta = api.post(
        "/simulador/clientes",
        json={"nombre_simulado": "Sin cuentas", "cuentas": []},
    )

    assert respuesta.status_code == 400
    assert "al menos una cuenta" in respuesta.json()["detail"]


def test_rechaza_cuentas_duplicadas(api: TestClient) -> None:
    respuesta = api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Duplicado",
            "cuentas": [_cuenta(), _cuenta(saldo=500)],
        },
    )

    assert respuesta.status_code == 400
    assert "duplicada" in respuesta.json()["detail"]


def test_rechaza_moneda_invalida(api: TestClient) -> None:
    respuesta = api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Mala moneda",
            "cuentas": [_cuenta(moneda="soles")],
        },
    )

    assert respuesta.status_code == 400
    assert "Moneda inválida" in respuesta.json()["detail"]


def test_listar_clientes(api: TestClient) -> None:
    api.post(
        "/simulador/clientes",
        json={"nombre_simulado": "Uno", "cuentas": [_cuenta()]},
    )

    respuesta = api.get("/simulador/clientes")

    assert respuesta.status_code == 200
    assert len(respuesta.json()) == 1
