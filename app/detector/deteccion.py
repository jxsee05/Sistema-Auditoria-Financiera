"""Ejecución de la detección sobre el histórico (RF-07, RF-08).

Flujo:
    1. Selecciona transacciones por rango de fechas o por lote (RF-07).
    2. Construye las variables interpretables.
    3. Ejecuta `detectar()` (interfaz reemplazable, regla 7).
    4. Convierte las puntuaciones en riesgo 0–100 (RF-08).
    5. Registra la ejecución (versión, parámetros, rango → RF-10) y las
       k alertas de mayor riesgo, ordenadas de mayor a menor.

Este módulo NO lee `verdad_referencia` (RNF-02): solo trabaja con el
histórico de transacciones.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.modelos import Alerta, EstadoAlerta, EjecucionModelo, Transaccion
from app.detector import variables as construccion
from app.detector.explicacion import explicar_transaccion
from app.detector.modelo import (
    VERSION_MODELO,
    ParametrosDeteccion,
    detectar,
    riesgo_0_a_100,
)
from app.simulador.errores import ErrorDeRegla, RegistroNoEncontrado


@dataclass
class ResultadoDeteccion:
    """Ejecución registrada y sus alertas priorizadas."""

    ejecucion: EjecucionModelo
    alertas: list[Alerta]
    n_transacciones: int


def seleccionar_transacciones(
    sesion: Session,
    *,
    lote_id: int | None = None,
    rango_inicio: datetime | None = None,
    rango_fin: datetime | None = None,
) -> list[Transaccion]:
    """Selecciona el conjunto a analizar (RF-07): un lote o un rango.

    Exige al menos un criterio. Si se dan ambos, se aplican juntos.
    """
    if lote_id is None and rango_inicio is None and rango_fin is None:
        raise ErrorDeRegla(
            "Indique un lote_id o un rango de fechas para ejecutar la detección."
        )

    if lote_id is not None:
        consulta_lote = select(Transaccion.id).where(Transaccion.lote_id == lote_id)
        if sesion.execute(consulta_lote).first() is None:
            raise RegistroNoEncontrado(
                f"No existe el lote {lote_id} o no tiene transacciones."
            )

    consulta = select(Transaccion)
    if lote_id is not None:
        consulta = consulta.where(Transaccion.lote_id == lote_id)
    if rango_inicio is not None:
        consulta = consulta.where(Transaccion.fecha_hora >= rango_inicio)
    if rango_fin is not None:
        consulta = consulta.where(Transaccion.fecha_hora <= rango_fin)
    consulta = consulta.order_by(Transaccion.id)

    transacciones = list(sesion.scalars(consulta))
    if not transacciones:
        raise ErrorDeRegla(
            "No hay transacciones en el rango o lote seleccionado."
        )
    return transacciones


def ejecutar_deteccion(
    sesion: Session,
    *,
    lote_id: int | None = None,
    rango_inicio: datetime | None = None,
    rango_fin: datetime | None = None,
    parametros: ParametrosDeteccion | None = None,
) -> ResultadoDeteccion:
    """Ejecuta el detector y persiste ejecución + k alertas (RF-07, RF-08)."""
    parametros = parametros or ParametrosDeteccion()

    transacciones = seleccionar_transacciones(
        sesion, lote_id=lote_id, rango_inicio=rango_inicio, rango_fin=rango_fin
    )

    promedios = construccion.promedios_por_cuenta(sesion)
    velocidades = construccion.velocidades_por_transaccion(
        sesion, transacciones, parametros.ventana_velocidad_min
    )
    marco = construccion.construir_variables(transacciones, promedios, velocidades)

    scores = detectar(marco, parametros)
    riesgos = riesgo_0_a_100(scores)

    fechas = [t.fecha_hora for t in transacciones]
    ejecucion = EjecucionModelo(
        version_modelo=VERSION_MODELO,
        parametros={
            **parametros.a_diccionario(),
            "variables": list(construccion.VARIABLES),
            "filtro": {
                "lote_id": lote_id,
                "rango_inicio": rango_inicio.isoformat() if rango_inicio else None,
                "rango_fin": rango_fin.isoformat() if rango_fin else None,
            },
        },
        rango_inicio=min(fechas),
        rango_fin=max(fechas),
        n_transacciones=len(transacciones),
    )
    sesion.add(ejecucion)
    sesion.flush()

    # RF-08: las k de mayor riesgo, ordenadas de mayor a menor.
    k = min(parametros.k_alertas, len(transacciones))
    indices_top = sorted(
        range(len(transacciones)), key=lambda i: (-riesgos[i], i)
    )[:k]

    alertas: list[Alerta] = []
    for indice in indices_top:
        transaccion = transacciones[indice]
        alerta = Alerta(
            ejecucion_id=ejecucion.id,
            transaccion_id=transaccion.id,
            riesgo=float(riesgos[indice]),
            # RF-09: valor, valor típico y desviación de cada variable.
            explicacion={
                "variables": explicar_transaccion(marco, transaccion.id),
                "nota": (
                    "La alerta requiere revisión humana y no es prueba "
                    "de fraude (RN-03)."
                ),
            },
            estado=EstadoAlerta.pendiente.value,
        )
        sesion.add(alerta)
        alertas.append(alerta)
    sesion.flush()

    return ResultadoDeteccion(
        ejecucion=ejecucion,
        alertas=alertas,
        n_transacciones=len(transacciones),
    )


def listar_alertas(
    sesion: Session,
    *,
    ejecucion_id: int,
    limite: int = 100,
) -> list[Alerta]:
    """Las alertas de una ejecución ordenadas por riesgo descendente (RF-08)."""
    existe = sesion.get(EjecucionModelo, ejecucion_id)
    if existe is None:
        raise RegistroNoEncontrado(f"No existe la ejecución {ejecucion_id}.")

    consulta = (
        select(Alerta)
        .where(Alerta.ejecucion_id == ejecucion_id)
        .order_by(Alerta.riesgo.desc(), Alerta.id)
        .limit(limite)
    )
    return list(sesion.scalars(consulta))


# ---------------------------------------------------------------------------
# RF-10: consulta de ejecuciones
# ---------------------------------------------------------------------------

def obtener_ejecucion(sesion: Session, ejecucion_id: int) -> EjecucionModelo:
    """Ejecución con su versión, parámetros y rango (RF-10)."""
    ejecucion = sesion.get(EjecucionModelo, ejecucion_id)
    if ejecucion is None:
        raise RegistroNoEncontrado(f"No existe la ejecución {ejecucion_id}.")
    return ejecucion


def listar_ejecuciones(sesion: Session, *, limite: int = 50) -> list[EjecucionModelo]:
    """Todas las ejecuciones, de la más reciente a la más antigua (RF-10)."""
    consulta = (
        select(EjecucionModelo)
        .order_by(EjecucionModelo.fecha.desc(), EjecucionModelo.id.desc())
        .limit(limite)
    )
    return list(sesion.scalars(consulta))


def contar_alertas(sesion: Session, ejecucion_id: int) -> int:
    """Número de alertas registradas de una ejecución."""
    return len(listar_alertas(sesion, ejecucion_id=ejecucion_id, limite=10_000))
