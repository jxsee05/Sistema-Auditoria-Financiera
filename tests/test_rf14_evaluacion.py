"""Pruebas de RF-14: evaluar el detector contra la verdad y líneas base.

Criterio de aceptación:
    Calcula precisión, recall, F1, AUC-ROC, AUC-PR y falsos positivos, y
    compara con la regla estática usando el mismo número de alertas k.
"""

from __future__ import annotations

import numpy as np
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.modelos import EjecucionModelo
from app.evaluacion.linea_base import puntaje_reglas
from app.evaluacion.metricas import metricas_generales, recall_por_tipologia

ESCENARIO = {
    "cantidad": 60,
    "inicio": "2026-03-01T00:00:00",
    "fin": "2026-03-08T00:00:00",
    "tasa_anomalias": 0.2,
    "semilla": 12,
    "tipologia": "monto_atipico",
}


# ---------------------------------------------------------------------------
# Métricas puras
# ---------------------------------------------------------------------------

def test_metricas_conocidas() -> None:
    verdad = np.array([1, 1, 0, 0])
    puntajes = np.array([0.9, 0.8, 0.7, 0.1])

    metricas = metricas_generales(verdad, puntajes, k=2)

    assert metricas["verdaderos_positivos"] == 2
    assert metricas["falsos_positivos"] == 0
    assert metricas["precision"] == 1.0
    assert metricas["recall"] == 1.0
    assert metricas["f1"] == 1.0
    assert metricas["auc_roc"] == 1.0
    assert metricas["auc_pr"] == 1.0


def test_auc_roc_conocida() -> None:
    verdad = np.array([1, 0, 1, 0])
    puntajes = np.array([0.9, 0.8, 0.4, 0.1])

    metricas = metricas_generales(verdad, puntajes, k=2)

    # P(pos > neg) = 3 de 4 pares = 0.75
    assert metricas["auc_roc"] == 0.75
    # Top-2 = {0.9 (pos), 0.8 (neg)} → 1 TP, 1 FP
    assert metricas["verdaderos_positivos"] == 1
    assert metricas["falsos_positivos"] == 1
    assert metricas["precision"] == 0.5


def test_recall_por_tipologia() -> None:
    tipologias = ["monto_atipico", None, "monto_atipico", None]

    resultado = recall_por_tipologia(tipologias, indices_alerta=[0, 3])

    assert resultado == {"monto_atipico": 0.5}


# ---------------------------------------------------------------------------
# Flujo completo vía API
# ---------------------------------------------------------------------------

def _preparar(api: TestClient, **cambios) -> int:
    api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente Evaluación",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 0},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 0},
            ],
        },
    )
    escenario = {**ESCENARIO, **cambios}
    lote = api.post("/simulador/lotes", json=escenario).json()
    return lote["id"]


def _ejecutar(api: TestClient, lote_id: int, **cambios) -> int:
    respuesta = api.post(
        "/deteccion/ejecutar", json={"lote_id": lote_id, **cambios}
    )
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()["ejecucion_id"]


def test_evaluar_calcula_metricas_y_compara_lineas_base(api: TestClient) -> None:
    lote_id = _preparar(api)
    ejecucion_id = _ejecutar(api, lote_id, k_alertas=8, semilla=21)

    respuesta = api.post(
        "/evaluacion/ejecutar", json={"ejecucion_id": ejecucion_id}
    )

    assert respuesta.status_code == 200, respuesta.text
    datos = respuesta.json()

    assert datos["n_transacciones"] == 60
    assert datos["n_anomalias"] == 12
    assert datos["version_coincide"] is True
    assert datos["alertas_guardadas_coinciden"] is True
    assert datos["aviso"] is None

    for nombre in ("detector", "linea_base_monto", "linea_base_reglas"):
        metricas = datos[nombre]
        assert metricas["k"] == 8
        for clave in (
            "precision", "recall", "f1", "auc_roc", "auc_pr",
            "falsos_positivos",
        ):
            assert clave in metricas, f"{nombre} sin {clave}"
        assert 0.0 <= metricas["precision"] <= 1.0
        assert 0.0 <= metricas["recall"] <= 1.0
        assert metricas["auc_roc"] is None or 0.0 <= metricas["auc_roc"] <= 1.0

    # Recall por tipología del detector (y de las líneas base).
    recall = datos["recall_por_tipologia"]["detector"]
    assert "monto_atipico" in recall
    assert 0.0 <= recall["monto_atipico"] <= 1.0
    assert "linea_base_monto" in datos["recall_por_tipologia"]

    # La contamination viene de la ejecución, no de la tasa real (0.20).
    assert datos["parametros"]["contamination"] == 0.05
    assert datos["parametros"]["contamination"] != ESCENARIO["tasa_anomalias"]
    assert datos["parametros"]["ventana_velocidad_min"] == 60


def test_linea_base_monto_ordena_por_monto() -> None:
    from types import SimpleNamespace

    def _t(monto, hora, moneda, origen=1):
        return SimpleNamespace(
            monto=monto,
            fecha_hora=SimpleNamespace(hour=hora),
            moneda=moneda,
            cuenta_origen_id=origen,
        )

    transacciones = [
        _t(10.0, 12, "PEN"),
        _t(999.0, 12, "PEN"),
        _t(20.0, 3, "PEN"),    # madrugada
        _t(30.0, 12, "USD"),   # moneda inusual para la cuenta PEN
    ]
    puntajes = puntaje_reglas(transacciones, monedas_cuenta={1: "PEN"})

    assert puntajes[1] == 1.0  # solo monto alto (por encima del percentil 95)
    assert puntajes[2] == 1.0  # solo madrugada
    assert puntajes[3] == 1.0  # solo moneda inusual
    assert puntajes[0] == 0.0


def test_lote_manual_no_es_evaluable(api: TestClient) -> None:
    api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente Manual",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 0},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 0},
            ],
        },
    )
    cuentas = api.get("/simulador/clientes").json()[0]["cuentas"]
    manual = api.post(
        "/simulador/transacciones",
        json={
            "cuenta_origen_id": cuentas[0]["id"],
            "cuenta_destino_id": cuentas[1]["id"],
            "monto": 100.0,
            "moneda": "PEN",
            "canal": "web",
            "fecha_hora": "2026-03-02T10:00:00",
        },
    ).json()
    ejecucion_id = _ejecutar(api, manual["lote_id"])

    respuesta = api.post(
        "/evaluacion/ejecutar", json={"ejecucion_id": ejecucion_id}
    )

    assert respuesta.status_code == 400
    assert "escenario" in respuesta.json()["detail"]


def test_ejecucion_por_rango_no_es_evaluable(api: TestClient) -> None:
    _preparar(api)
    respuesta = api.post(
        "/deteccion/ejecutar",
        json={
            "rango_inicio": "2026-03-01T00:00:00",
            "rango_fin": "2026-03-08T00:00:00",
        },
    )
    ejecucion_id = respuesta.json()["ejecucion_id"]

    evaluacion = api.post(
        "/evaluacion/ejecutar", json={"ejecucion_id": ejecucion_id}
    )

    assert evaluacion.status_code == 400
    assert "lote" in evaluacion.json()["detail"]


def test_lote_sin_inyeccion_no_es_evaluable(api: TestClient) -> None:
    lote_id = _preparar(api, tasa_anomalias=0.0)
    ejecucion_id = _ejecutar(api, lote_id)

    respuesta = api.post(
        "/evaluacion/ejecutar", json={"ejecucion_id": ejecucion_id}
    )

    assert respuesta.status_code == 400
    assert "inyectadas" in respuesta.json()["detail"]


def test_ejecucion_inexistente_da_404(api: TestClient) -> None:
    respuesta = api.post(
        "/evaluacion/ejecutar", json={"ejecucion_id": 9999}
    )

    assert respuesta.status_code == 404


def test_version_antigua_genera_aviso(api: TestClient, bd: Session) -> None:
    """Si la ejecución quedó con otra versión se avisa en la respuesta."""
    lote_id = _preparar(api)
    ejecucion_id = _ejecutar(api, lote_id)

    ejecucion = bd.get(EjecucionModelo, ejecucion_id)
    ejecucion.version_modelo = "isolation_forest-1.0"
    bd.commit()

    respuesta = api.post(
        "/evaluacion/ejecutar", json={"ejecucion_id": ejecucion_id}
    )

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["version_coincide"] is False
    assert "isolation_forest-1.0" in datos["aviso"]
