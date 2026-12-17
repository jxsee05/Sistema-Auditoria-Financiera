"""Pruebas de RF-15: indicadores operativos de la auditoría.

Criterio de aceptación:
    Muestra el porcentaje de transacciones a revisar, el tiempo
    promedio de revisión y la reducción frente a una revisión por
    muestreo.
"""

from __future__ import annotations

from fastapi.testclient import TestClient

ESCENARIO = {
    "cantidad": 60,
    "inicio": "2026-03-01T00:00:00",
    "fin": "2026-03-08T00:00:00",
    "tasa_anomalias": 0.2,
    "semilla": 15,
}


def _preparar(api: TestClient) -> int:
    api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente Operativa",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 0},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 0},
            ],
        },
    )
    lote = api.post("/simulador/lotes", json=ESCENARIO).json()
    ejecucion = api.post(
        "/deteccion/ejecutar", json={"lote_id": lote["id"], "k_alertas": 8}
    ).json()
    return ejecucion["ejecucion_id"]


def test_indicadores_completos(api: TestClient) -> None:
    ejecucion_id = _preparar(api)

    # Dos revisiones: 40 s y 80 s → promedio 60 s.
    alertas = api.get(
        f"/deteccion/alertas?ejecucion_id={ejecucion_id}"
    ).json()
    for indice, segundos in enumerate((40, 80)):
        respuesta = api.post(
            f"/auditoria/alertas/{alertas[indice]['id']}/revisiones",
            json={
                "auditor": "Auditor RF15",
                "decision": "confirmada",
                "segundos_revision": segundos,
            },
        )
        assert respuesta.status_code == 201

    respuesta = api.get(
        f"/evaluacion/operativa?ejecucion_id={ejecucion_id}&tasa_base=0.1"
    )

    assert respuesta.status_code == 200, respuesta.text
    datos = respuesta.json()

    assert datos["n_transacciones"] == 60
    assert datos["k_alertas"] == 8
    assert datos["pct_transacciones_a_revisar"] == 13.33
    assert datos["tiempo_revision_promedio_seg"] == 60.0
    assert datos["tasa_base"] == 0.1

    # La reducción se calcula con el TP real de la evaluación (RF-14).
    evaluacion = api.post(
        "/evaluacion/ejecutar", json={"ejecucion_id": ejecucion_id}
    ).json()
    tp = evaluacion["detector"]["verdaderos_positivos"]
    assert datos["tp_detector"] == tp
    assert datos["esfuerzo_muestreo"] == round(tp / 0.1, 1)
    if tp > 0:
        esperado = 1 - 8 / (tp / 0.1)
        assert datos["reduccion_vs_muestreo"] == round(esperado, 4)
    else:
        assert datos["reduccion_vs_muestreo"] is None


def test_sin_revisiones_el_tiempo_dice_sin_datos(api: TestClient) -> None:
    ejecucion_id = _preparar(api)

    respuesta = api.get(f"/evaluacion/operativa?ejecucion_id={ejecucion_id}")
    datos = respuesta.json()

    assert respuesta.status_code == 200
    assert datos["tiempo_revision_promedio_seg"] is None
    assert "sin datos de tiempo de revisión" in datos["nota"]


def test_tasa_base_invalida_rechazada(api: TestClient) -> None:
    ejecucion_id = _preparar(api)

    for tasa in (0.0, 1.5):
        respuesta = api.get(
            f"/evaluacion/operativa?ejecucion_id={ejecucion_id}&tasa_base={tasa}"
        )
        assert respuesta.status_code == 400
        assert "entre 0 y 1" in respuesta.json()["detail"]


def test_ejecucion_inexistente_da_404(api: TestClient) -> None:
    respuesta = api.get("/evaluacion/operativa?ejecucion_id=9999")

    assert respuesta.status_code == 404
