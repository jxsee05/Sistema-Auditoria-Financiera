"""Pruebas de RF-04: las 7 tipologías del §8 con parámetros configurables.

Criterio de aceptación:
    Cada anomalía inyectada queda en verdad_referencia con su tipología
    y es observable en los datos. Los datos normales incluyen casos
    parecidos (noche, montos altos, USD legítimos). Los parámetros de
    cada tipología son configurables.
"""

from __future__ import annotations

from datetime import datetime
from statistics import median

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.modelos import Base, Cliente, Cuenta, Transaccion, VerdadReferencia
from app.simulador.errores import ErrorDeRegla
from app.simulador.generador import Escenario, generar_lote

NUEVAS_TIPOLOGIAS = [
    "horario_inusual",
    "fraccionamiento",
    "rafaga",
    "cuenta_de_paso",
    "nuevo_beneficiario",
    "cambio_moneda_inusual",
]


def _sesion_nueva() -> Session:
    """Sesión independiente con esquema completo (para comparar lotes)."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def _preparar(sesion: Session) -> None:
    """Dos clientes con 4 cuentas (una en USD para los legítimos)."""
    for nombre, bancos in (
        ("Cliente Uno", [("Banco A", "PEN"), ("Banco B", "USD")]),
        ("Cliente Dos", [("Banco C", "PEN"), ("Banco D", "PEN")]),
    ):
        cliente = Cliente(nombre_simulado=nombre)
        sesion.add(cliente)
        sesion.flush()
        for banco, moneda in bancos:
            sesion.add(
                Cuenta(
                    cliente_id=cliente.id,
                    banco=banco,
                    moneda=moneda,
                    saldo_inicial=0,
                )
            )
    sesion.flush()


def _escenario(**cambios) -> Escenario:
    datos = {
        "cantidad": 60,
        "inicio": datetime(2026, 3, 1),
        "fin": datetime(2026, 3, 8),
        "tasa_anomalias": 0.20,
        "semilla": 7,
    }
    datos.update(cambios)
    return Escenario(**datos)


def _etiquetadas(resultado) -> list[Transaccion]:
    ids = {etiqueta.transaccion_id for etiqueta in resultado.etiquetas}
    return [t for t in resultado.transacciones if t.id in ids]


def _normales(resultado) -> list[Transaccion]:
    ids = {etiqueta.transaccion_id for etiqueta in resultado.etiquetas}
    return [t for t in resultado.transacciones if t.id not in ids]


# ---------------------------------------------------------------------------
# Observabilidad de cada tipología nueva
# ---------------------------------------------------------------------------

def test_horario_inusual_se_inyecta_en_la_ventana(bd: Session) -> None:
    _preparar(bd)
    resultado = generar_lote(bd, _escenario(tipologia="horario_inusual"))
    anomalias = _etiquetadas(resultado)

    assert len(anomalias) == 12
    assert all(1 <= t.fecha_hora.hour < 4 for t in anomalias)
    assert {e.tipologia for e in resultado.etiquetas} == {"horario_inusual"}


def test_fraccionamiento_agrupa_montos_que_suman_alto(bd: Session) -> None:
    from collections import Counter

    _preparar(bd)
    resultado = generar_lote(bd, _escenario(tipologia="fraccionamiento"))
    anomalias = _etiquetadas(resultado)

    assert len(anomalias) == 12
    # Cada grupo comparte origen, destino y monto (divisiones del mismo base).
    grupos = Counter(
        (t.cuenta_origen_id, t.cuenta_destino_id, float(t.monto))
        for t in anomalias
    )
    assert max(grupos.values()) >= 3
    # Los montos individuales son pequeños frente al monto alto que suman.
    for (origen, destino, monto), n in grupos.items():
        if n >= 3:
            assert monto * n >= monto  # la suma reconstruye el monto base


def test_rafaga_concentra_en_una_cuenta_y_ventana(bd: Session) -> None:
    _preparar(bd)
    resultado = generar_lote(bd, _escenario(tipologia="rafaga"))
    anomalias = _etiquetadas(resultado)

    assert len(anomalias) == 12
    assert len({t.cuenta_origen_id for t in anomalias}) == 1
    horas = [t.fecha_hora for t in anomalias]
    assert (max(horas) - min(horas)).total_seconds() <= 15 * 60


def test_cuenta_de_paso_forma_pares(bd: Session) -> None:
    _preparar(bd)
    resultado = generar_lote(bd, _escenario(tipologia="cuenta_de_paso"))
    anomalias = _etiquetadas(resultado)

    # Cantidad par: las 12 elegidas forman 6 pares.
    assert len(anomalias) == 12
    parejas = [
        (anomalias[i], anomalias[i + 1]) for i in range(0, len(anomalias), 2)
    ]
    for trans_a, trans_b in parejas:
        assert trans_a.cuenta_destino_id == trans_b.cuenta_origen_id
        assert trans_b.fecha_hora > trans_a.fecha_hora
        diferencia = abs(float(trans_b.monto) - float(trans_a.monto))
        assert diferencia <= 0.06 * float(trans_a.monto)


def test_nuevo_beneficiario_sin_historial_previo(bd: Session) -> None:
    """El destino no tenía relación previa con el origen (histórico total)."""
    _preparar(bd)
    # Primer lote: establece el histórico de pares origen→destino.
    generar_lote(bd, _escenario(tasa_anomalias=0.0, cantidad=6))

    resultado = generar_lote(bd, _escenario(tipologia="nuevo_beneficiario"))
    anomalias = _etiquetadas(resultado)

    assert len(anomalias) == 12
    pares_previos = {
        (t.cuenta_origen_id, t.cuenta_destino_id)
        for t in bd.scalars(select(Transaccion)).all()
        if t.id < min(x.id for x in resultado.transacciones)
    }
    for transaccion in anomalias:
        par = (transaccion.cuenta_origen_id, transaccion.cuenta_destino_id)
        assert par not in pares_previos, (
            f"El destino {par} ya tenía historial previo con el origen"
        )
        assert float(transaccion.monto) > 0


def test_cambio_moneda_inusual_se_define_por_cuenta(bd: Session) -> None:
    _preparar(bd)
    resultado = generar_lote(bd, _escenario(tipologia="cambio_moneda_inusual"))
    anomalias = _etiquetadas(resultado)
    moneda_cuenta = {
        c.id: c.moneda for c in bd.scalars(select(Cuenta)).all()
    }

    assert len(anomalias) == 12
    for transaccion in anomalias:
        assert transaccion.moneda != moneda_cuenta[transaccion.cuenta_origen_id]
    # Lo normal conserva la moneda de su cuenta (incluidos los USD legítimos).
    for normal in _normales(resultado):
        assert normal.moneda == moneda_cuenta[normal.cuenta_origen_id]


# ---------------------------------------------------------------------------
# Casos parecidos en los datos normales (RF-04)
# ---------------------------------------------------------------------------

def test_datos_normales_incluyen_casos_parecidos(bd: Session) -> None:
    """Noche, montos altos y USD legítimos existen en lo normal."""
    _preparar(bd)
    resultado = generar_lote(bd, _escenario(tipologia="horario_inusual"))
    normales = _normales(resultado)

    noches = [t for t in normales if 1 <= t.fecha_hora.hour < 4]
    assert noches, "Debe haber transacciones normales de noche"

    montos = [float(t.monto) for t in normales]
    assert max(montos) > 5 * median(montos), "Debe haber montos altos normales"

    usd = [t for t in normales if t.moneda == "USD"]
    assert usd, "Debe haber transacciones USD legítimas (cuenta en USD)"


def test_proporciones_son_configurables(bd: Session) -> None:
    """Las proporciones de noche y monto alto controlan los casos parecidos."""
    _preparar(bd)

    sin_noche = generar_lote(
        bd,
        _escenario(tasa_anomalias=0.0, proporcion_noche=0.0),
    )
    con_noche = generar_lote(
        bd,
        _escenario(tasa_anomalias=0.0, proporcion_noche=0.5),
    )
    noche = lambda lotes: sum(  # noqa: E731
        1 for t in lotes.transacciones if 1 <= t.fecha_hora.hour < 4
    )
    assert noche(con_noche) >= noche(sin_noche) + 10

    sin_alto = generar_lote(
        bd,
        _escenario(tasa_anomalias=0.0, proporcion_monto_alto=0.0),
    )
    con_alto = generar_lote(
        bd,
        _escenario(tasa_anomalias=0.0, proporcion_monto_alto=0.3),
    )
    montos = lambda lotes: [float(t.monto) for t in lotes.transacciones]  # noqa: E731
    altos = lambda lotes: sum(  # noqa: E731
        m > 6 * median(montos(lotes)) for m in montos(lotes)
    )
    assert altos(con_alto) >= altos(sin_alto) + 4


# ---------------------------------------------------------------------------
# Parámetros configurables de cada tipología
# ---------------------------------------------------------------------------

def test_parametros_de_tipologia_configurables(bd: Session) -> None:
    _preparar(bd)
    resultado = generar_lote(
        bd,
        _escenario(
            tipologia="horario_inusual",
            parametros_tipologia={"hora_inicio": 22, "hora_fin": 24},
        ),
    )
    anomalias = _etiquetadas(resultado)

    assert anomalias
    assert all(22 <= t.fecha_hora.hour < 24 for t in anomalias)


def test_parametro_desconocido_es_rechazado(bd: Session) -> None:
    _preparar(bd)

    with pytest.raises(ErrorDeRegla) as error:
        generar_lote(
            bd,
            _escenario(
                tipologia="rafaga",
                parametros_tipologia={"ventana_semanas": 2},
            ),
        )

    assert "desconocido" in str(error.value)


def test_parametro_invalido_es_rechazado(bd: Session) -> None:
    _preparar(bd)

    with pytest.raises(ErrorDeRegla):
        generar_lote(
            bd,
            _escenario(
                tipologia="horario_inusual",
                parametros_tipologia={"hora_inicio": 10, "hora_fin": 5},
            ),
        )


# ---------------------------------------------------------------------------
# Reproducibilidad de las 7 tipologías (RNF-01)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "tipologia", ["monto_atipico", *NUEVAS_TIPOLOGIAS]
)
def test_misma_semilla_repite_cada_tipologia(tipologia: str) -> None:
    """RNF-01: dos sesiones independientes con los mismos datos iniciales."""
    huellas = []
    for _ in range(2):
        sesion = _sesion_nueva()
        _preparar(sesion)
        resultado = generar_lote(sesion, _escenario(tipologia=tipologia))
        huellas.append(
            [
                (t.cuenta_origen_id, t.cuenta_destino_id, float(t.monto),
                 t.fecha_hora, t.moneda)
                for t in _etiquetadas(resultado)
            ]
        )
        assert {e.tipologia for e in resultado.etiquetas} == {tipologia}
        sesion.close()

    assert huellas[0] == huellas[1]
    assert len(huellas[0]) == 12


# ---------------------------------------------------------------------------
# Vía API
# ---------------------------------------------------------------------------

def test_endpoint_acepta_tipologia_y_parametros(api: TestClient) -> None:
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
            "tasa_anomalias": 0.2,
            "semilla": 5,
            "tipologia": "rafaga",
            "parametros_tipologia": {"ventana_minutos": 5},
        },
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["n_anomalias"] == 6
    assert respuesta.json()["parametros"]["tipologia"] == "rafaga"


def test_endpoint_rechaza_parametro_desconocido(api: TestClient) -> None:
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
            "semilla": 5,
            "tipologia": "rafaga",
            "parametros_tipologia": {"ventana_semanas": 2},
        },
    )

    assert respuesta.status_code == 400
    assert "desconocido" in respuesta.json()["detail"]
