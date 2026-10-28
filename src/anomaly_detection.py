"""
Entrenamiento y puntuación de modelos de detección de anomalías.

Tres algoritmos comparables:

- Isolation Forest     → no supervisado, no requiere etiquetas.
- Random Forest        → supervisado, requiere etiquetas.
- Regresión logística  → supervisado, modelo de referencia (baseline).

Convenio de puntuación: `anomaly_score` siempre es MAYOR cuanto más anómala
es la transacción (se normaliza la salida de cada modelo a ese sentido).
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

RANDOM_STATE = 42


@dataclass
class TrainedModel:
    name: str
    kind: str  # "unsupervised" | "supervised"
    model: object
    scaler: StandardScaler | None
    feature_names: list[str]
    train_seconds: float
    params: dict


# ---------------------------------------------------------------------------
# Entrenamiento
# ---------------------------------------------------------------------------

def train_isolation_forest(
    X: pd.DataFrame, contamination: float = 0.05
) -> TrainedModel:
    """Isolation Forest: detecta atípicos sin usar etiquetas."""
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    model = IsolationForest(
        n_estimators=200,
        contamination=contamination,
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    start = time.perf_counter()
    model.fit(Xs)
    elapsed = time.perf_counter() - start

    return TrainedModel(
        name="Isolation Forest",
        kind="unsupervised",
        model=model,
        scaler=scaler,
        feature_names=list(X.columns),
        train_seconds=elapsed,
        params={"n_estimators": 200, "contamination": contamination},
    )


def train_random_forest(
    X: pd.DataFrame, y: pd.Series, n_estimators: int = 200
) -> TrainedModel:
    """Random Forest con balanceo de clases (fraude ≈ 0,17 % de los casos)."""
    model = RandomForestClassifier(
        n_estimators=n_estimators,
        class_weight="balanced",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    start = time.perf_counter()
    model.fit(X, y)
    elapsed = time.perf_counter() - start

    return TrainedModel(
        name="Random Forest",
        kind="supervised",
        model=model,
        scaler=None,
        feature_names=list(X.columns),
        train_seconds=elapsed,
        params={"n_estimators": n_estimators, "class_weight": "balanced"},
    )


def train_logistic_regression(
    X: pd.DataFrame, y: pd.Series, max_iter: int = 1000
) -> TrainedModel:
    """Regresión logística: baseline supervisado para comparar contra RF."""
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    model = LogisticRegression(
        max_iter=max_iter,
        class_weight="balanced",
        random_state=RANDOM_STATE,
    )
    start = time.perf_counter()
    model.fit(Xs, y)
    elapsed = time.perf_counter() - start

    return TrainedModel(
        name="Regresión logística",
        kind="supervised",
        model=model,
        scaler=scaler,
        feature_names=list(X.columns),
        train_seconds=elapsed,
        params={"max_iter": max_iter, "class_weight": "balanced"},
    )


# ---------------------------------------------------------------------------
# Puntuación
# ---------------------------------------------------------------------------

def score(trained: TrainedModel, X: pd.DataFrame) -> np.ndarray:
    """Devuelve puntuaciones de anomalía (mayor = más anómalo)."""
    Xs = trained.scaler.transform(X) if trained.scaler is not None else X

    if trained.kind == "unsupervised":
        # decision_function: valores NEGATIVOS = anomalías → invertimos.
        return -trained.model.decision_function(Xs)

    # Supervisado: probabilidad de la clase positiva (anomalía/fraude).
    proba = trained.model.predict_proba(Xs)
    classes = list(trained.model.classes_)
    if 1 in classes:
        return proba[:, classes.index(1)]
    return proba[:, -1]


def predict(trained: TrainedModel, X: pd.DataFrame, threshold: float) -> np.ndarray:
    """Clasifica con un umbral sobre la puntuación de anomalía."""
    return (score(trained, X) >= threshold).astype(int)


def default_threshold(scores: np.ndarray, contamination: float = 0.05) -> float:
    """Umbral por cuantil: marca el % indicado como anómalo."""
    return float(np.quantile(scores, 1 - contamination))


def available_models(X: pd.DataFrame, y: pd.Series | None) -> list[str]:
    """Lista los modelos ejecutables según las etiquetas disponibles."""
    names = ["Isolation Forest"]
    if y is not None and y.nunique() > 1:
        names += ["Random Forest", "Regresión logística"]
    return names


def train_model(name: str, X: pd.DataFrame, y: pd.Series | None) -> TrainedModel:
    """Entrena el modelo indicado por nombre."""
    if name == "Isolation Forest":
        return train_isolation_forest(X)
    if name == "Random Forest":
        if y is None:
            raise ValueError("Random Forest requiere etiquetas de referencia.")
        return train_random_forest(X, y)
    if name == "Regresión logística":
        if y is None:
            raise ValueError("La regresión logística requiere etiquetas.")
        return train_logistic_regression(X, y)
    raise ValueError(f"Modelo desconocido: {name}")
