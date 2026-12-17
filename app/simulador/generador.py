"""Generación automática de transacciones por escenario (RF-03).

Criterio de aceptación:
    Con la misma semilla y parámetros se obtiene exactamente el mismo lote.

Reproducibilidad (RNF-01): toda la generación usa un único
`numpy.random.default_rng(semilla)`; mismo semilla + mismos parámetros →
mismas transacciones, en el mismo orden.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.modelos import Cuenta, Lote, ModoLote, OrigenDato, Transaccion
from app.simulador import inyector
from app.simulador.constantes import CANALES_VALIDOS
from app.simulador.errores import ErrorDeRegla


@dataclass
class ResultadoLote:
    """Resultado de la generación: lote, transacciones y etiquetas de verdad.

    Las etiquetas (`verdad_referencia`) solo se devuelven al módulo que
    las creó; la API solo cuenta su longitud, nunca las consulta (RNF-02).
    """

    lote: Lote
    transacciones: list[Transaccion]
    etiquetas: list  # list[VerdadReferencia] — sin importar el modelo (RNF-02)


@dataclass
class Escenario:
    """Parámetros de un lote automático (RF-03)."""

    cantidad: int
    inicio: datetime
    fin: datetime
    tasa_anomalias: float = 0.05
    semilla: int = 42
    canal: str = "web"
    tipo_operacion: str = "transferencia"
    tipologia: str = "monto_atipico"
    # Parámetros internos de la distribución de montos.
    monto_media: float = 4.0
    monto_sigma: float = 1.2
    # RF-04: casos parecidos en los datos normales para que la anomalía
    # no sea trivialmente separable (noche, montos altos). Los USD
    # legítimos surgen de las cuentas declaradas en USD.
    proporcion_noche: float = 0.15
    proporcion_monto_alto: float = 0.05
    # Parámetros configurables de la tipología elegida (RF-04).
    parametros_tipologia: dict | None = None

    def a_diccionario(self) -> dict:
        """Parámetros serializados para `lotes.parametros` (trazabilidad)."""
        return {
            "cantidad": self.cantidad,
            "inicio": self.inicio.isoformat(),
            "fin": self.fin.isoformat(),
            "tasa_anomalias": self.tasa_anomalias,
            "tipologia": self.tipologia,
            "canal": self.canal,
            "tipo_operacion": self.tipo_operacion,
            "monto_media": self.monto_media,
            "monto_sigma": self.monto_sigma,
            "proporcion_noche": self.proporcion_noche,
            "proporcion_monto_alto": self.proporcion_monto_alto,
            "parametros_tipologia": self.parametros_tipologia,
        }


def _validar(escenario: Escenario) -> None:
    if escenario.cantidad < 1:
        raise ErrorDeRegla("La cantidad de transacciones debe ser al menos 1.")
    if escenario.inicio >= escenario.fin:
        raise ErrorDeRegla("El inicio del periodo debe ser anterior al fin.")
    if not 0.0 <= escenario.tasa_anomalias < 1.0:
        raise ErrorDeRegla("La tasa de anomalías debe estar entre 0 y 1.")
    if escenario.canal not in CANALES_VALIDOS:
        raise ErrorDeRegla(f"Canal inválido: '{escenario.canal}'.")
    if not 0.0 <= escenario.proporcion_noche < 1.0:
        raise ErrorDeRegla("La proporción de noche debe estar entre 0 y 1.")
    if not 0.0 <= escenario.proporcion_monto_alto < 1.0:
        raise ErrorDeRegla("La proporción de monto alto debe estar entre 0 y 1.")


def generar_lote(
    sesion: Session, escenario: Escenario, *, origen_dato: str = OrigenDato.simulado.value
) -> ResultadoLote:
    """Genera un lote determinista, inyecta anomalías y lo acumula (RF-03, RF-04, RF-05).

    Con `tasa_anomalias > 0` llama al inyector (RF-04): modifica las
    transacciones elegidas y registra su verdad en `verdad_referencia`.
    """
    _validar(escenario)

    cuentas = list(sesion.scalars(select(Cuenta).order_by(Cuenta.id)))
    if len(cuentas) < 2:
        raise ErrorDeRegla(
            "Se necesitan al menos dos cuentas registradas para simular."
        )

    rng = np.random.default_rng(escenario.semilla)

    lote = Lote(
        modo=ModoLote.escenario.value,
        parametros=escenario.a_diccionario(),
        semilla=escenario.semilla,
    )
    sesion.add(lote)
    sesion.flush()

    duracion = (escenario.fin - escenario.inicio).total_seconds()
    transacciones: list[Transaccion] = []

    # rng independiente para los casos parecidos de los datos normales
    # (noche y montos altos): no altera el rng principal del lote.
    rng_confundidores = np.random.default_rng([escenario.semilla, 1])

    for _ in range(escenario.cantidad):
        indices = rng.choice(len(cuentas), size=2, replace=False)
        origen, destino = cuentas[int(indices[0])], cuentas[int(indices[1])]
        segundos = float(rng.uniform(0, duracion))
        fecha = escenario.inicio.timestamp() + segundos
        monto = float(
            np.round(np.exp(rng.normal(escenario.monto_media, escenario.monto_sigma)), 2)
        )
        monto = max(monto, 0.01)

        # Casos parecidos en lo normal: se sortean siempre los dos
        # valores para que el rng de confundidores quede estable.
        u_noche = float(rng_confundidores.random())
        u_monto_alto = float(rng_confundidores.random())

        fecha_dt = datetime.fromtimestamp(fecha)
        if u_noche < escenario.proporcion_noche:
            # Noche legítima: baja actividad, pero no por eso anómala.
            fecha_dt = fecha_dt.replace(
                hour=int(rng_confundidores.integers(1, 4)),
                minute=int(rng_confundidores.integers(0, 60)),
                second=0,
                microsecond=0,
            )
        if u_monto_alto < escenario.proporcion_monto_alto:
            # Monto alto legítimo: solo una fracción pequeña de normales.
            monto = round(
                monto * float(rng_confundidores.uniform(8.0, 20.0)), 2
            )

        transaccion = Transaccion(
            fecha_hora=fecha_dt,
            cuenta_origen_id=origen.id,
            cuenta_destino_id=destino.id,
            monto=monto,
            moneda=origen.moneda,
            canal=escenario.canal,
            tipo_operacion=escenario.tipo_operacion,
            lote_id=lote.id,
            origen_dato=origen_dato,
        )
        sesion.add(transaccion)
        transacciones.append(transaccion)

    sesion.flush()

    etiquetas: list = []
    if escenario.tasa_anomalias > 0:
        etiquetas = inyector.inyectar_anomalias(
            sesion,
            transacciones,
            tasa=escenario.tasa_anomalias,
            lote_id=lote.id,
            semilla=escenario.semilla,
            tipologia=escenario.tipologia,
            parametros=escenario.parametros_tipologia,
        )

    return ResultadoLote(lote=lote, transacciones=transacciones, etiquetas=etiquetas)
