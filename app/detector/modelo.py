"""Modelo de detección: Isolation Forest con interfaz reemplazable (regla 7).

Interfaz única del módulo:

    detectar(X, parametros) -> scores   # mayor = más anómalo

Para cambiar el algoritmo basta con reemplazar la implementación de
`detectar`; ni el simulador ni la API cambian (RNF-06).

Adaptado del prototipo `src/anomaly_detection.py` (misma convención de
puntuación y mismo `random_state` fijo para reproducibilidad, RNF-01).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

VERSION_MODELO = "isolation_forest-1.1"


@dataclass
class ParametrosDeteccion:
    """Parámetros configurables de una ejecución (RF-07)."""

    semilla: int = 42
    n_estimators: int = 200
    contamination: float = 0.05
    k_alertas: int = 50
    # Ventana (minutos) de la variable de velocidad_origen (RNF-10).
    ventana_velocidad_min: int = 60

    def a_diccionario(self) -> dict:
        return {
            "semilla": self.semilla,
            "n_estimators": self.n_estimators,
            "contamination": self.contamination,
            "k_alertas": self.k_alertas,
            "ventana_velocidad_min": self.ventana_velocidad_min,
        }


def _validar(parametros: ParametrosDeteccion) -> None:
    if parametros.n_estimators < 1:
        raise ValueError("n_estimators debe ser al menos 1.")
    if not 0.0 < parametros.contamination <= 0.5:
        raise ValueError("contamination debe estar entre 0 y 0.5.")
    if parametros.k_alertas < 1:
        raise ValueError("k_alertas debe ser al menos 1.")
    if parametros.ventana_velocidad_min < 1:
        raise ValueError("ventana_velocidad_min debe ser al menos 1 minuto.")


def detectar(X: pd.DataFrame, parametros: ParametrosDeteccion) -> np.ndarray:
    """Devuelve puntuaciones de anomalía; mayor valor = más anómalo.

    Escala las variables con StandardScaler y entrena Isolation Forest
    con `random_state = semilla` (mismos datos y parámetros → mismas
    puntuaciones, RNF-01).
    """
    _validar(parametros)

    escalador = StandardScaler()
    Xs = escalador.fit_transform(X)

    modelo = IsolationForest(
        n_estimators=parametros.n_estimators,
        contamination=parametros.contamination,
        random_state=parametros.semilla,
        n_jobs=-1,
    )
    modelo.fit(Xs)

    # decision_function: negativos = anomalías → invertimos (mayor = peor).
    return -modelo.decision_function(Xs)


def riesgo_0_a_100(scores: np.ndarray) -> np.ndarray:
    """Convierte puntuaciones en riesgo relativo 0–100 (RF-08).

    Usa el rango porcentil: el percentil 0 → 0, el 100 → 100. Es robusto
    frente a valores extremos y siempre cubre toda la escala.
    """
    scores = np.asarray(scores, dtype=float)
    n = len(scores)
    if n == 0:
        return np.array([], dtype=float)
    if n == 1:
        return np.array([100.0])

    orden = np.argsort(scores, kind="stable")
    riesgos = np.empty(n, dtype=float)
    riesgos[orden] = np.arange(n, dtype=float) / (n - 1) * 100.0
    return np.round(riesgos, 2)
