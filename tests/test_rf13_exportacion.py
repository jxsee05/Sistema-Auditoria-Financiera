"""Pruebas de RF-13: exportar alertas a CSV.

Criterio de aceptación:
    Las alertas se descargan en CSV.
"""

from __future__ import annotations

import csv
import io

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auditoria.exportacion import COLUMNAS, alertas_a_csv
from app.db.modelos import EjecucionModelo

ESCENARIO = {
    "cantidad": 40,
    "inicio": "2026-03-01T00:00:00",
    "fin": "2026-03-08T00:00:00",
    "tasa_anomalias": 0.2,
    "semilla": 13,
}


def _preparar(api: TestClient, k_alertas: int = 5) -> int:
    api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente Exportación",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 0},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 0},
            ],
        },
    )
    lote = api.post("/simulador/lotes", json=ESCENARIO).json()
    respuesta = api.post(
        "/deteccion/ejecutar", json={"lote_id": lote["id"], "k_alertas": k_alertas}
    )
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()["ejecucion_id"]


def _filas(contenido: str) -> tuple[list[str], list[list[str]]]:
    """Cabecera y filas del CSV (quita el BOM de UTF-8)."""
    lector = csv.reader(io.StringIO(contenido.lstrip("\ufeff")))
    filas = list(lector)
    return filas[0], filas[1:]


def test_csv_con_cabecera_y_una_fila_por_alerta(api: TestClient) -> None:
    ejecucion_id = _preparar(api)
    esperadas = api.get(f"/deteccion/alertas?ejecucion_id={ejecucion_id}").json()

    respuesta = api.get(
        f"/deteccion/alertas/exportar?ejecucion_id={ejecucion_id}"
    )

    assert respuesta.status_code == 200
    cabecera, filas = _filas(respuesta.text)

    assert cabecera == list(COLUMNAS)
    assert len(filas) == len(esperadas)
    assert len(filas) == 5

    # Ordenado de mayor a menor riesgo (columna 11).
    riesgos = [float(fila[10]) for fila in filas]
    assert riesgos == sorted(riesgos, reverse=True)

    # Los ids coinciden con los de la API, en el mismo orden.
    ids_api = [str(a["id"]) for a in esperadas]
    assert [fila[0] for fila in filas] == ids_api


def test_csv_incluye_columnas_de_auditoria_y_origen(api: TestClient) -> None:
    ejecucion_id = _preparar(api)

    respuesta = api.get(
        f"/deteccion/alertas/exportar?ejecucion_id={ejecucion_id}"
    )
    cabecera, filas = _filas(respuesta.text)

    # RN-05: origen_dato distingue simulado/manual/importado.
    assert "origen_dato" in cabecera
    assert "estado_alerta" in cabecera
    assert "n_revisiones" in cabecera
    assert all(fila[cabecera.index("origen_dato")] == "simulado" for fila in filas)
    assert all(fila[cabecera.index("n_revisiones")] == "0" for fila in filas)


def test_csv_cuenta_las_revisiones(api: TestClient) -> None:
    ejecucion_id = _preparar(api)
    alertas = api.get(f"/deteccion/alertas?ejecucion_id={ejecucion_id}").json()
    api.post(
        f"/auditoria/alertas/{alertas[0]['id']}/revisiones",
        json={"auditor": "Auditor RF13", "decision": "confirmada",
              "segundos_revision": 45},
    )

    respuesta = api.get(
        f"/deteccion/alertas/exportar?ejecucion_id={ejecucion_id}"
    )
    cabecera, filas = _filas(respuesta.text)

    assert filas[0][cabecera.index("n_revisiones")] == "1"
    assert filas[0][cabecera.index("estado_alerta")] == "confirmada"
    assert all(fila[cabecera.index("n_revisiones")] == "0" for fila in filas[1:])


def test_csv_tiene_headers_de_descarga(api: TestClient) -> None:
    ejecucion_id = _preparar(api)

    respuesta = api.get(
        f"/deteccion/alertas/exportar?ejecucion_id={ejecucion_id}"
    )

    assert "text/csv" in respuesta.headers["content-type"]
    assert (
        f"attachment; filename=alertas_ejecucion_{ejecucion_id}.csv"
        in respuesta.headers["content-disposition"]
    )
    # BOM UTF-8 para Excel.
    assert respuesta.text.startswith("\ufeff")


def test_ejecucion_inexistente_da_404(api: TestClient) -> None:
    respuesta = api.get("/deteccion/alertas/exportar?ejecucion_id=9999")

    assert respuesta.status_code == 404
    assert "ejecución" in respuesta.json()["detail"]


def test_ejecucion_sin_alertas_solo_cabecera(bd: Session) -> None:
    """Una ejecución sin alertas genera el CSV con la cabecera únicamente."""
    ejecucion = EjecucionModelo(
        version_modelo="isolation_forest-1.1",
        parametros={"semilla": 1},
        n_transacciones=10,
    )
    bd.add(ejecucion)
    bd.flush()

    contenido = alertas_a_csv(bd, ejecucion.id)
    cabecera, filas = _filas(contenido)

    assert cabecera == list(COLUMNAS)
    assert filas == []
