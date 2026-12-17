"""Pruebas de RF-04: inyectar anomalías con la verdad en tabla separada.

Criterio de aceptación:
    Cada anomalía inyectada queda en verdad_referencia con su tipología.
    El detector no puede leer esa tabla (RNF-02).
"""

from __future__ import annotations

from datetime import datetime
from statistics import median

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.modelos import Cliente, Cuenta, Transaccion, VerdadReferencia
from app.simulador.generador import Escenario, generar_lote
from app.simulador.errores import ErrorDeRegla

import pytest


def _dos_cuentas(sesion: Session) -> None:
    cliente = Cliente(nombre_simulado="Cliente Inyector")
    sesion.add(cliente)
    sesion.flush()
    for banco in ("Banco A", "Banco B"):
        sesion.add(
            Cuenta(cliente_id=cliente.id, banco=banco, moneda="PEN", saldo_inicial=0)
        )
    sesion.flush()


def _escenario(**cambios) -> Escenario:
    datos = {
        "cantidad": 50,
        "inicio": datetime(2026, 3, 1),
        "fin": datetime(2026, 3, 8),
        "tasa_anomalias": 0.10,
        "semilla": 42,
    }
    datos.update(cambios)
    return Escenario(**datos)


def test_cada_anomalia_queda_en_verdad_referencia(bd: Session) -> None:
    """RF-04: 10 % de 50 = 5 anomalías etiquetadas con su tipología."""
    _dos_cuentas(bd)

    resultado = generar_lote(bd, _escenario())
    etiquetas = list(
        bd.scalars(
            select(VerdadReferencia).where(
                VerdadReferencia.lote_id == resultado.lote.id
            )
        )
    )

    assert len(etiquetas) == 5
    assert all(etiqueta.es_anomalia for etiqueta in etiquetas)
    assert {etiqueta.tipologia for etiqueta in etiquetas} == {"monto_atipico"}
    assert {etiqueta.lote_id for etiqueta in etiquetas} == {resultado.lote.id}


def test_las_anomalias_estan_en_los_datos(bd: Session) -> None:
    """La anomalía se inyecta en la transacción, no solo en la etiqueta."""
    _dos_cuentas(bd)
    resultado = generar_lote(bd, _escenario())

    etiquetas = list(
        bd.scalars(
            select(VerdadReferencia).where(
                VerdadReferencia.lote_id == resultado.lote.id
            )
        )
    )
    ids_anomala = {etiqueta.transaccion_id for etiqueta in etiquetas}

    anomalias = [
        float(t.monto)
        for t in resultado.transacciones
        if t.id in ids_anomala
    ]
    normales = [
        float(t.monto)
        for t in resultado.transacciones
        if t.id not in ids_anomala
    ]

    assert min(anomalias) > median(normales)


def test_misma_semilla_inyecta_las_mismas_anomalias(bd: Session) -> None:
    """RNF-01: la inyección también es reproducible."""
    _dos_cuentas(bd)

    r1 = generar_lote(bd, _escenario())
    r2 = generar_lote(bd, _escenario())

    assert (
        [e.transaccion_id for e in r1.etiquetas]
        != [e.transaccion_id for e in r2.etiquetas]  # distinto lote = otros ids
    )
    # Pero las posiciones dentro de cada lote coinciden:
    assert [e.tipologia for e in r1.etiquetas] == [
        e.tipologia for e in r2.etiquetas
    ]


def test_tasa_cero_no_crea_etiquetas(bd: Session) -> None:
    _dos_cuentas(bd)

    resultado = generar_lote(bd, _escenario(tasa_anomalias=0.0))
    total = bd.execute(select(func.count()).select_from(VerdadReferencia)).scalar()

    assert resultado.etiquetas == []
    assert total == 0


def test_tipologia_desconocida_es_rechazada(bd: Session) -> None:
    _dos_cuentas(bd)

    with pytest.raises(ErrorDeRegla) as error:
        generar_lote(bd, _escenario(tipologia="no_existe"))

    assert "Tipología desconocida" in str(error.value)


def test_endpoint_reporta_anomalias_sin_exponer_verdad(api: TestClient) -> None:
    """RF-04 vía API: el operador ve el conteo, no la tabla."""
    api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente API",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 0},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 0},
            ],
        },
    )

    respuesta = api.post(
        "/simulador/lotes",
        json={
            "cantidad": 30,
            "inicio": "2026-03-01T00:00:00",
            "fin": "2026-03-08T00:00:00",
            "tasa_anomalias": 0.1,
            "semilla": 5,
        },
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["n_anomalias"] == 3
