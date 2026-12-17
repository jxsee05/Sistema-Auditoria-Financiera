"""Pruebas de RF-11: revisar alertas (confirmar, descartar, comentar).

Criterio de aceptación:
    La decisión y el comentario quedan guardados. Se registra el tiempo
    de revisión de cada alerta.
"""

from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.modelos import Revision

ESCENARIO = {
    "cantidad": 25,
    "inicio": "2026-03-01T00:00:00",
    "fin": "2026-03-08T00:00:00",
    "tasa_anomalias": 0.1,
    "semilla": 4,
}


def _alerta_pendiente(api: TestClient) -> int:
    """Prepara datos, ejecuta la detección y devuelve el id de una alerta."""
    api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente Auditor",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 0},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 0},
            ],
        },
    )
    lote = api.post("/simulador/lotes", json=ESCENARIO).json()
    ejecucion = api.post(
        "/deteccion/ejecutar", json={"lote_id": lote["id"], "k_alertas": 3}
    ).json()
    alertas = api.get(
        f"/deteccion/alertas?ejecucion_id={ejecucion['ejecucion_id']}"
    ).json()
    return alertas[0]["id"]


def test_confirmar_alerta_guarda_decision_y_tiempo(
    api: TestClient, bd: Session
) -> None:
    alerta_id = _alerta_pendiente(api)

    respuesta = api.post(
        f"/auditoria/alertas/{alerta_id}/revisiones",
        json={
            "auditor": "Maria Lopez",
            "decision": "confirmada",
            "comentario": "Monto inusual sin justificación aparente.",
            "segundos_revision": 45,
        },
    )

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["auditor"] == "Maria Lopez"
    assert cuerpo["decision"] == "confirmada"
    assert cuerpo["segundos_revision"] == 45
    assert "justificación" in cuerpo["comentario"]


def test_descartar_alerta_cambia_estado(api: TestClient) -> None:
    alerta_id = _alerta_pendiente(api)

    api.post(
        f"/auditoria/alertas/{alerta_id}/revisiones",
        json={
            "auditor": "Juan Perez",
            "decision": "descartada",
            "comentario": "Transferencia habitual del cliente.",
        },
    )

    historial = api.get(f"/auditoria/alertas/{alerta_id}/revisiones")

    assert historial.status_code == 200
    assert historial.json()[0]["decision"] == "descartada"
    assert historial.json()[0]["comentario"] == "Transferencia habitual del cliente."


def test_revisiones_solo_se_agregan(api: TestClient, bd: Session) -> None:
    """RN-04: dos revisiones sobre la misma alerta conviven (append-only)."""
    alerta_id = _alerta_pendiente(api)

    primera = api.post(
        f"/auditoria/alertas/{alerta_id}/revisiones",
        json={"auditor": "Auditor 1", "decision": "descartada",
              "comentario": "Primera revisión", "segundos_revision": 30},
    )
    segunda = api.post(
        f"/auditoria/alertas/{alerta_id}/revisiones",
        json={"auditor": "Auditor 2", "decision": "confirmada",
              "comentario": "Segunda revisión", "segundos_revision": 60},
    )

    assert primera.status_code == 201
    assert segunda.status_code == 201

    filas = bd.execute(
        select(Revision).where(Revision.alerta_id == alerta_id)
    ).scalars().all()
    assert len(filas) == 2

    # La alerta refleja la última decisión, pero nada se borró
    alertas = api.get("/deteccion/alertas?ejecucion_id=1")
    estados = [a["estado"] for a in alertas.json() if a["id"] == alerta_id]
    assert estados == ["confirmada"]


def test_decision_invalida_rechazada(api: TestClient) -> None:
    alerta_id = _alerta_pendiente(api)

    respuesta = api.post(
        f"/auditoria/alertas/{alerta_id}/revisiones",
        json={"auditor": "Auditor", "decision": "tal_vez"},
    )

    assert respuesta.status_code == 400
    assert "Decisión inválida" in respuesta.json()["detail"]


def test_auditor_vacio_rechazado(api: TestClient) -> None:
    alerta_id = _alerta_pendiente(api)

    respuesta = api.post(
        f"/auditoria/alertas/{alerta_id}/revisiones",
        json={"auditor": "  ", "decision": "confirmada"},
    )

    assert respuesta.status_code == 400
    assert "auditor" in respuesta.json()["detail"]


def test_alerta_inexistente_da_404(api: TestClient) -> None:
    respuesta = api.post(
        "/auditoria/alertas/9999/revisiones",
        json={"auditor": "Auditor", "decision": "confirmada"},
    )

    assert respuesta.status_code == 404


def test_tiempo_negativo_rechazado(api: TestClient) -> None:
    alerta_id = _alerta_pendiente(api)

    respuesta = api.post(
        f"/auditoria/alertas/{alerta_id}/revisiones",
        json={"auditor": "Auditor", "decision": "confirmada",
              "segundos_revision": -5},
    )

    assert respuesta.status_code == 400
    assert "negativo" in respuesta.json()["detail"]
