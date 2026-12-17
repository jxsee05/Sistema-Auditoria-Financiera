"""Pruebas del esqueleto de la API (S0): /health responde 200."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.api import main as api_main


def test_health_responde_200(monkeypatch) -> None:
    # No crear el archivo de base de datos durante la prueba.
    monkeypatch.setattr(api_main, "crear_bd", lambda: None)

    with TestClient(api_main.app) as cliente:
        respuesta = cliente.get("/health")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok", "servicio": "api-auditoria"}
