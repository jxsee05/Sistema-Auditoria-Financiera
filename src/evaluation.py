"""
Evaluación técnica de los modelos.

Solo calcula métricas supervisadas (precision, recall, F1, FPR, ROC-AUC)
cuando existen etiquetas de referencia. Sin etiquetas se reporta únicamente
el tiempo de procesamiento y los indicadores operativos.
"""

from __future__ import annotations

import time
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import (
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)


def supervised_metrics(
    y_true: np.ndarray, y_pred: np.ndarray, y_score: np.ndarray | None = None
) -> dict[str, Any]:
    """Métricas supervisadas. `y_true` debe contener etiquetas 0/1."""
    y_true = np.asarray(y_true).astype(int)
    y_pred = np.asarray(y_pred).astype(int)

    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()

    metrics: dict[str, Any] = {
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "fpr": round(float(fp / (fp + tn)), 4) if (fp + tn) else 0.0,
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
        "n_positive_reference": int(y_true.sum()),
    }

    if y_score is not None and y_true.min() != y_true.max():
        metrics["roc_auc"] = round(float(roc_auc_score(y_true, y_score)), 4)
    else:
        metrics["roc_auc"] = None

    return metrics


def roc_curve_points(y_true: np.ndarray, y_score: np.ndarray) -> pd.DataFrame:
    """Curva ROC para graficar (fpr, tpr, umbral)."""
    fpr, tpr, thresholds = roc_curve(np.asarray(y_true).astype(int), y_score)
    return pd.DataFrame({"fpr": fpr, "tpr": tpr, "threshold": thresholds})


def confusion_matrix_df(y_true: np.ndarray, y_pred: np.ndarray) -> pd.DataFrame:
    """Matriz de confusión en forma tabular."""
    cm = confusion_matrix(
        np.asarray(y_true).astype(int), np.asarray(y_pred).astype(int), labels=[0, 1]
    )
    return pd.DataFrame(
        cm,
        index=["Real: normal", "Real: anómalo"],
        columns=["Pred: normal", "Pred: anómalo"],
    )


def processing_report(
    train_seconds: float,
    score_seconds: float,
    n_transactions: int,
    baseline_manual_minutes: float | None = None,
    prototype_review_minutes: float | None = None,
) -> dict[str, Any]:
    """Tiempos de procesamiento e, opcionalmente, reducción de revisión manual.

    La reducción solo se calcula si se proporcionan ambos tiempos medidos bajo
    un procedimiento de comparación documentado; nunca se estima por supuesto.
    """
    report: dict[str, Any] = {
        "train_seconds": round(train_seconds, 3),
        "score_seconds": round(score_seconds, 3),
        "total_seconds": round(train_seconds + score_seconds, 3),
        "transactions_per_second": (
            round(n_transactions / score_seconds, 1) if score_seconds > 0 else None
        ),
        "review_reduction_pct": None,
    }

    if baseline_manual_minutes and prototype_review_minutes:
        report["review_reduction_pct"] = round(
            100
            * (baseline_manual_minutes - prototype_review_minutes)
            / baseline_manual_minutes,
            2,
        )
    return report


def timing_context():
    """Context manager que mide segundos transcurridos (para pipelines)."""

    class _Timer:
        def __enter__(self):
            self.start = time.perf_counter()
            return self

        def __exit__(self, *exc):
            self.elapsed = time.perf_counter() - self.start
            return False

    return _Timer()
