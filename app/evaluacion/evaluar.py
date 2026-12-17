"""Evaluación del detector frente a la verdad y las líneas base (RF-14).

Criterio de aceptación:
    Calcula precisión, recall, F1, AUC-ROC, AUC-PR y falsos positivos, y
    compara con las reglas estáticas usando el mismo número de alertas k.
    Además reporta el recall por tipología y avisa si las k alertas
    recalculadas no coinciden con las alertas guardadas.

Este módulo es el ÚNICO que lee `verdad_referencia` (RNF-02) y solo
evalúa lotes generados por el simulador con inyección (lotes.modo =
'escenario'). Los puntajes se recalculan con los parámetros guardados
de la ejecución (misma semilla → mismos resultados, RNF-01); la
`contamination` proviene de la ejecución, nunca de la tasa real de
anomalías inyectadas.
"""

from __future__ import annotations

from datetime import datetime

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.modelos import Alerta, Cuenta, EjecucionModelo, Transaccion
from app.detector import variables as construccion
from app.detector.deteccion import seleccionar_transacciones
from app.detector.modelo import VERSION_MODELO, ParametrosDeteccion, detectar
from app.evaluacion.etiquetas import cargar_etiquetas, obtener_lote_evaluable
from app.evaluacion.linea_base import puntaje_monto, puntaje_reglas
from app.evaluacion.metricas import (
    indices_top_k,
    metricas_generales,
    recall_por_tipologia,
)
from app.simulador.errores import ErrorDeRegla, RegistroNoEncontrado

# Campos de parámetros que se reconstruyen desde la ejecución guardada.
_CAMPOS_PARAMETROS = (
    "semilla",
    "n_estimators",
    "contamination",
    "k_alertas",
    "ventana_velocidad_min",
)


def _parametros_de(ejecucion: EjecucionModelo) -> ParametrosDeteccion:
    guardados = ejecucion.parametros or {}
    valores = {
        campo: guardados[campo]
        for campo in _CAMPOS_PARAMETROS
        if campo in guardados
    }
    return ParametrosDeteccion(**valores)


def _scope_de(ejecucion: EjecucionModelo) -> tuple[int, datetime | None, datetime | None]:
    """Filtro con el que se ejecutó la detección (lote + rango opcional)."""
    filtro = (ejecucion.parametros or {}).get("filtro") or {}
    lote_id = filtro.get("lote_id")
    if not lote_id:
        raise ErrorDeRegla(
            "La evaluación solo admite ejecuciones sobre un lote generado "
            "por el simulador (no ejecuciones por rango de fechas)."
        )
    inicio = filtro.get("rango_inicio")
    fin = filtro.get("rango_fin")
    return (
        int(lote_id),
        datetime.fromisoformat(inicio) if inicio else None,
        datetime.fromisoformat(fin) if fin else None,
    )


def evaluar_ejecucion(sesion: Session, ejecucion_id: int) -> dict:
    """Métricas del detector y de las dos líneas base (RF-14)."""
    ejecucion = sesion.get(EjecucionModelo, ejecucion_id)
    if ejecucion is None:
        raise RegistroNoEncontrado(f"No existe la ejecución {ejecucion_id}.")

    lote_id, inicio, fin = _scope_de(ejecucion)
    lote = obtener_lote_evaluable(sesion, lote_id)

    etiquetas_lote = cargar_etiquetas(sesion, lote.id)
    if not etiquetas_lote:
        raise ErrorDeRegla(
            "El lote no tiene anomalías inyectadas; la evaluación requiere "
            "un lote generado con inyección."
        )

    # Mismo conjunto que analizó la detección (orden estable por id).
    transacciones = seleccionar_transacciones(
        sesion, lote_id=lote_id, rango_inicio=inicio, rango_fin=fin
    )
    ids = [transaccion.id for transaccion in transacciones]

    # Verdad del scope: ausencia de etiqueta = normal (RF-04).
    etiquetas = {i: etiquetas_lote[i] for i in ids if i in etiquetas_lote}
    verdad = np.array([1 if i in etiquetas else 0 for i in ids], dtype=int)
    tipologias: list[str | None] = [
        etiquetas.get(i) for i in ids
    ]

    # --- Recalcula los puntajes con los parámetros guardados (RNF-01) ---
    parametros = _parametros_de(ejecucion)
    promedios = construccion.promedios_por_cuenta(sesion)
    velocidades = construccion.velocidades_por_transaccion(
        sesion, transacciones, parametros.ventana_velocidad_min
    )
    marco = construccion.construir_variables(
        transacciones, promedios, velocidades
    )
    scores_detector = np.asarray(detectar(marco, parametros), dtype=float)

    k = min(parametros.k_alertas, len(transacciones))

    # --- Líneas base con el mismo k ---
    monedas_cuenta = {
        int(cuenta.id): str(cuenta.moneda)
        for cuenta in sesion.scalars(select(Cuenta))
    }
    scores_monto = puntaje_monto(transacciones)
    scores_reglas = puntaje_reglas(transacciones, monedas_cuenta)

    # --- Verificación contra las alertas guardadas ---
    recalculadas = {
        ids[i] for i in indices_top_k(scores_detector, k)
    }
    guardadas = {
        int(alerta.transaccion_id)
        for alerta in sesion.scalars(
            select(Alerta).where(Alerta.ejecucion_id == ejecucion.id)
        )
    }
    coinciden = recalculadas == guardadas

    avisos: list[str] = []
    if not coinciden:
        avisos.append(
            "Las k alertas recalculadas no coinciden con las alertas "
            "guardadas; verifique la versión del modelo y los parámetros."
        )
    version_coincide = ejecucion.version_modelo == VERSION_MODELO
    if not version_coincide:
        avisos.append(
            f"La ejecución usa la versión {ejecucion.version_modelo} y la "
            f"versión actual es {VERSION_MODELO}."
        )

    def _conjunto(scores: np.ndarray) -> dict:
        return metricas_generales(verdad, scores, k)

    return {
        "ejecucion_id": ejecucion.id,
        "lote_id": lote.id,
        "version_modelo": ejecucion.version_modelo,
        "version_actual": VERSION_MODELO,
        "version_coincide": version_coincide,
        "parametros": {
            campo: (ejecucion.parametros or {}).get(campo)
            for campo in _CAMPOS_PARAMETROS
        },
        "n_transacciones": len(transacciones),
        "n_anomalias": int(verdad.sum()),
        "detector": _conjunto(scores_detector),
        "linea_base_monto": _conjunto(scores_monto),
        "linea_base_reglas": _conjunto(scores_reglas),
        "recall_por_tipologia": {
            "detector": recall_por_tipologia(
                tipologias, indices_top_k(scores_detector, k)
            ),
            "linea_base_monto": recall_por_tipologia(
                tipologias, indices_top_k(scores_monto, k)
            ),
            "linea_base_reglas": recall_por_tipologia(
                tipologias, indices_top_k(scores_reglas, k)
            ),
        },
        "alertas_guardadas_coinciden": coinciden,
        "aviso": " ".join(avisos) if avisos else None,
    }
