"""Pruebas de la variable de velocidad (RNF-10, ajustes del S4).

- Ventana configurable por ejecución.
- Sin mirar el futuro: solo cuenta operaciones anteriores a la
  transacción (y de su misma cuenta de origen).
- `version_modelo` sube al cambiar las variables.
- `contamination` nunca se fija con la tasa real de anomalías.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.modelos import Cliente, Cuenta, Transaccion
from app.detector.modelo import VERSION_MODELO
from app.detector.variables import (
    VARIABLES,
    construir_variables,
    velocidades_por_transaccion,
)


def _preparar_transacciones(bd: Session) -> list[Transaccion]:
    """Una cuenta origen con operaciones cada 5 minutos y una a las 10 horas."""
    cliente = Cliente(nombre_simulado="Cliente Velocidad")
    bd.add(cliente)
    bd.flush()
    cuenta = Cuenta(
        cliente_id=cliente.id, banco="Banco A", moneda="PEN", saldo_inicial=0
    )
    destino = Cuenta(
        cliente_id=cliente.id, banco="Banco B", moneda="PEN", saldo_inicial=0
    )
    bd.add_all([cuenta, destino])
    bd.flush()

    base = datetime(2026, 3, 1, 0, 0)
    momentos = [base + timedelta(minutes=5 * i) for i in range(4)]
    momentos.append(base + timedelta(hours=10))

    transacciones = [
        Transaccion(
            fecha_hora=momento,
            cuenta_origen_id=cuenta.id,
            cuenta_destino_id=destino.id,
            monto=100.0,
            moneda="PEN",
            canal="web",
            lote_id=1,
            origen_dato="simulado",
        )
        for momento in momentos
    ]
    bd.add_all(transacciones)
    bd.flush()
    return transacciones


def test_velocidad_cuenta_solo_lo_anterior(bd: Session) -> None:
    """RNF-10: ventana de 60 min, sin futuro ni la transacción misma."""
    transacciones = _preparar_transacciones(bd)

    velocidades = velocidades_por_transaccion(bd, transacciones, 60)

    assert velocidades[transacciones[0].id] == 0  # la primera no tiene previas
    assert velocidades[transacciones[1].id] == 1
    assert velocidades[transacciones[2].id] == 2
    assert velocidades[transacciones[3].id] == 3
    # A las 10 horas la ventana (60 min) ya no cubre a las 00:15.
    assert velocidades[transacciones[4].id] == 0


def test_velocidad_con_ventana_configurable(bd: Session) -> None:
    transacciones = _preparar_transacciones(bd)

    velocidades = velocidades_por_transaccion(bd, transacciones, 5)

    # Con ventana de 5 minutos solo cuenta la inmediatamente anterior.
    assert velocidades[transacciones[2].id] == 1
    assert velocidades[transacciones[3].id] == 1


def test_velocidad_no_cuenta_operaciones_de_otra_cuenta(bd: Session) -> None:
    cliente = Cliente(nombre_simulado="Cliente Dos Cuentas")
    bd.add(cliente)
    bd.flush()
    cuenta_a = Cuenta(
        cliente_id=cliente.id, banco="Banco A", moneda="PEN", saldo_inicial=0
    )
    cuenta_b = Cuenta(
        cliente_id=cliente.id, banco="Banco B", moneda="PEN", saldo_inicial=0
    )
    bd.add_all([cuenta_a, cuenta_b])
    bd.flush()

    base = datetime(2026, 3, 1, 0, 0)
    transacciones = [
        Transaccion(
            fecha_hora=base + timedelta(minutes=i),
            cuenta_origen_id=cuenta_a.id if i % 2 == 0 else cuenta_b.id,
            cuenta_destino_id=cuenta_b.id if i % 2 == 0 else cuenta_a.id,
            monto=50.0,
            moneda="PEN",
            canal="web",
            lote_id=1,
            origen_dato="simulado",
        )
        for i in range(4)
    ]
    bd.add_all(transacciones)
    bd.flush()

    velocidades = velocidades_por_transaccion(bd, transacciones, 60)

    # La tercera (cuenta A) solo ve a la primera (cuenta A), no a la segunda.
    assert velocidades[transacciones[2].id] == 1
    assert velocidades[transacciones[3].id] == 1


def test_version_del_modelo_sube_con_las_variables() -> None:
    assert VERSION_MODELO == "isolation_forest-1.1"
    assert "velocidad_origen" in VARIABLES


def test_construir_variables_incluye_velocidad(bd: Session) -> None:
    transacciones = _preparar_transacciones(bd)
    velocidades = velocidades_por_transaccion(bd, transacciones, 60)

    marco = construir_variables(transacciones, {}, velocidades)

    assert list(marco.columns) == list(VARIABLES)
    assert marco.loc[transacciones[3].id, "velocidad_origen"] == 3


def test_ejecucion_registra_version_y_ventana(api: TestClient) -> None:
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
    lote = api.post(
        "/simulador/lotes",
        json={
            "cantidad": 30,
            "inicio": "2026-03-01T00:00:00",
            "fin": "2026-03-08T00:00:00",
            "tasa_anomalias": 0.1,
            "semilla": 3,
        },
    ).json()
    creada = api.post(
        "/deteccion/ejecutar",
        json={
            "lote_id": lote["id"],
            "semilla": 11,
            "ventana_velocidad_min": 30,
        },
    ).json()

    detalle = api.get(f"/deteccion/ejecuciones/{creada['ejecucion_id']}").json()

    assert detalle["version_modelo"] == "isolation_forest-1.1"
    assert detalle["parametros"]["ventana_velocidad_min"] == 30
    assert "velocidad_origen" in detalle["parametros"]["variables"]


def test_contamination_no_se_deriva_de_la_tasa(api: TestClient) -> None:
    """Ajuste S4: la contamination no se fija con la tasa real (0.30)."""
    api.post(
        "/simulador/clientes",
        json={
            "nombre_simulado": "Cliente Tasa",
            "cuentas": [
                {"banco": "Banco A", "moneda": "PEN", "saldo_inicial": 0},
                {"banco": "Banco B", "moneda": "PEN", "saldo_inicial": 0},
            ],
        },
    )
    lote = api.post(
        "/simulador/lotes",
        json={
            "cantidad": 40,
            "inicio": "2026-03-01T00:00:00",
            "fin": "2026-03-08T00:00:00",
            "tasa_anomalias": 0.30,
            "semilla": 9,
        },
    ).json()
    creada = api.post(
        "/deteccion/ejecutar", json={"lote_id": lote["id"]}
    ).json()

    detalle = api.get(f"/deteccion/ejecuciones/{creada['ejecucion_id']}").json()

    assert detalle["parametros"]["contamination"] == 0.05
    assert detalle["parametros"]["contamination"] != 0.30
