"""Pruebas de RF-08: puntaje de riesgo 0–100 y alertas priorizadas.

Criterio de aceptación:
    Cada transacción recibe un riesgo de 0 a 100. Se listan las k
    alertas de mayor riesgo, ordenadas.
"""

from __future__ import annotations

import numpy as np
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.modelos import Alerta
from app.detector.modelo import riesgo_0_a_100

ESCENARIO = {
    "cantidad": 30,
    "inicio": "2026-03-01T00:00:00",
    "fin": "2026-03-08T00:00:00",
    "tasa_anomalias": 0.1,
    "semilla": 11,
}


def _ejecutar(api: TestClient, **extra) -> dict:
    api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente Alertas",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 0},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 0},
            ],
        },
    )
    lote = api.post("/simulador/lotes", json=ESCENARIO).json()
    cuerpo = {"lote_id": lote["id"], "k_alertas": 8, **extra}
    return api.post("/deteccion/ejecutar", json=cuerpo).json()


def test_riesgo_cubre_la_escala() -> None:
    """RF-08: todos los valores caen en [0, 100] y respeta el orden."""
    scores = np.array([-2.0, -1.0, -0.5, 0.0, 0.3, 1.7])

    riesgos = riesgo_0_a_100(scores)

    assert riesgos.min() == 0.0
    assert riesgos.max() == 100.0
    assert np.all((riesgos >= 0) & (riesgos <= 100))
    # Orden monotónico: mayor score → mayor o igual riesgo
    assert np.all(np.diff(riesgos[np.argsort(scores)]) >= 0)


def test_riesgo_casos_limite() -> None:
    assert riesgo_0_a_100(np.array([])).size == 0
    assert list(riesgo_0_a_100(np.array([5.0]))) == [100.0]


def test_alertas_mayor_riesgo_primero(api: TestClient) -> None:
    ejecucion = _ejecutar(api)

    respuesta = api.get(
        f"/deteccion/alertas?ejecucion_id={ejecucion['ejecucion_id']}"
    )

    assert respuesta.status_code == 200
    alertas = respuesta.json()
    assert len(alertas) == 8
    riesgos = [alerta["riesgo"] for alerta in alertas]
    assert riesgos == sorted(riesgos, reverse=True)
    assert all(0 <= riesgo <= 100 for riesgo in riesgos)
    assert all(alerta["estado"] == "pendiente" for alerta in alertas)


def test_alertas_de_ejecucion_inexistente(api: TestClient) -> None:
    respuesta = api.get("/deteccion/alertas?ejecucion_id=9999")

    assert respuesta.status_code == 404


def test_misma_semilla_mismo_riesgo(api: TestClient, bd: Session) -> None:
    """RNF-01: mismos datos y parámetros → mismas alertas y riesgos."""
    primera = _ejecutar(api, semilla=5)
    lote_id = _ultimo_lote(bd)

    segunda = api.post(
        "/deteccion/ejecutar",
        json={"lote_id": lote_id, "k_alertas": 8, "semilla": 5},
    ).json()

    primera_alertas = _riesgos_por_transaccion(bd, primera["ejecucion_id"])
    segundas_alertas = _riesgos_por_transaccion(bd, segunda["ejecucion_id"])

    assert primera_alertas == segundas_alertas


def _ultimo_lote(bd: Session) -> int:
    from app.db.modelos import Lote

    lotes = list(bd.scalars(select(Lote).order_by(Lote.id.desc())))
    return lotes[0].id


def _riesgos_por_transaccion(bd: Session, ejecucion_id: int) -> dict[int, float]:
    alertas = bd.scalars(
        select(Alerta).where(Alerta.ejecucion_id == ejecucion_id)
    ).all()
    return {a.transaccion_id: float(a.riesgo) for a in alertas}
