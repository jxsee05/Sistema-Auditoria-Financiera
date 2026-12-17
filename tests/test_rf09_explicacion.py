"""Pruebas de RF-09: explicación de cada alerta.

Criterio de aceptación:
    Cada alerta muestra al menos 3 variables con su valor, su valor
    típico y su desviación.
"""

from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.modelos import Cliente, Cuenta, Transaccion
from app.detector.explicacion import explicar_transaccion
from app.detector.variables import VARIABLES, construir_variables

ESCENARIO = {
    "cantidad": 30,
    "inicio": "2026-03-01T00:00:00",
    "fin": "2026-03-08T00:00:00",
    "tasa_anomalias": 0.1,
    "semilla": 3,
}


def test_explicacion_con_al_menos_tres_variables(bd: Session) -> None:
    """RF-09 a nivel unitario: 5 variables con valor, típico y desviación."""
    cliente = Cliente(nombre_simulado="Cliente Explicación")
    bd.add(cliente)
    bd.flush()
    cuentas = [
        Cuenta(cliente_id=cliente.id, banco=f"Banco {i}", moneda="PEN", saldo_inicial=0)
        for i in (1, 2)
    ]
    bd.add_all(cuentas)
    bd.flush()

    from datetime import datetime

    transacciones = [
        Transaccion(
            fecha_hora=datetime(2026, 3, 1, 3, 0),  # hora inusual
            cuenta_origen_id=cuentas[0].id,
            cuenta_destino_id=cuentas[1].id,
            monto=9999.99,  # monto atípico
            moneda="PEN",
            canal="web",
            lote_id=1,
            origen_dato="simulado",
        )
        for _ in range(10)
    ]
    bd.add_all(transacciones)
    bd.flush()

    marco = construir_variables(transacciones, {})
    explicacion = explicar_transaccion(marco, transacciones[0].id)

    assert len(explicacion) >= 3
    assert len(explicacion) == len(VARIABLES)
    for entrada in explicacion:
        assert {"variable", "valor", "valor_tipico", "desviacion"} <= set(entrada)
    # La variable con mayor desviación va primero (orden descendente por z)
    z_vals = [entrada["z"] for entrada in explicacion]
    assert z_vals == sorted(z_vals, reverse=True)


def test_alertas_incluyen_explicacion(api: TestClient) -> None:
    """RF-09 de punta a punta: la API devuelve la explicación."""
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
    lote = api.post("/simulador/lotes", json=ESCENARIO).json()
    ejecucion = api.post(
        "/deteccion/ejecutar", json={"lote_id": lote["id"], "k_alertas": 5}
    ).json()

    alertas = api.get(
        f"/deteccion/alertas?ejecucion_id={ejecucion['ejecucion_id']}"
    ).json()

    assert alertas
    for alerta in alertas:
        variables = alerta["explicacion"]["variables"]
        assert len(variables) >= 3
        for entrada in variables:
            assert isinstance(entrada["valor"], (int, float))
            assert isinstance(entrada["valor_tipico"], (int, float))
            assert isinstance(entrada["desviacion"], (int, float))
        # Aviso de RN-03 incluido en la explicación
        assert "requiere revisión humana" in alerta["explicacion"]["nota"]
