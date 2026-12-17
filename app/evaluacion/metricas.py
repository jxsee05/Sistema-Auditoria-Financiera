"""Métricas de evaluación del detector (RF-14).

Funciones puras sobre arreglos numpy: no tocan la base de datos ni la
verdad de referencia directamente (la recibe como arreglo).

- precisión, recall, F1 y falsos positivos se calculan sobre las k
  alertas seleccionadas (mismo k que el detector).
- AUC-ROC y AUC-PR se calculan sobre el puntaje completo de todas las
  transacciones.
"""

from __future__ import annotations

from collections import Counter

import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score

# Redondeo de las métricas reportadas.
_DECIMALES = 4


def indices_top_k(puntajes: np.ndarray, k: int) -> list[int]:
    """Los k índices de mayor puntaje, con desempate por posición.

    Usa el mismo criterio que la detección (mayor puntaje primero, en
    empates el índice menor) para poder compararlos.
    """
    puntajes = np.asarray(puntajes, dtype=float)
    orden = sorted(range(len(puntajes)), key=lambda i: (-puntajes[i], i))
    return orden[: min(k, len(orden))]


def metricas_generales(
    verdad: np.ndarray,
    puntajes: np.ndarray,
    k: int,
) -> dict:
    """Precisión, recall, F1, falsos positivos (top-k) y AUC (todos)."""
    verdad = np.asarray(verdad, dtype=int)
    puntajes = np.asarray(puntajes, dtype=float)

    alertados = np.zeros(len(verdad), dtype=int)
    alertados[indices_top_k(puntajes, k)] = 1

    tp = int(np.sum((alertados == 1) & (verdad == 1)))
    fp = int(np.sum((alertados == 1) & (verdad == 0)))
    fn = int(np.sum((alertados == 0) & (verdad == 1)))

    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )

    # AUC solo es definido si hay ejemplos de ambas clases.
    if len(np.unique(verdad)) < 2:
        auc_roc = None
        auc_pr = None
    else:
        auc_roc = float(roc_auc_score(verdad, puntajes))
        auc_pr = float(average_precision_score(verdad, puntajes))

    return {
        "k": int(k),
        "verdaderos_positivos": tp,
        "falsos_positivos": fp,
        "precision": round(precision, _DECIMALES),
        "recall": round(recall, _DECIMALES),
        "f1": round(f1, _DECIMALES),
        "auc_roc": round(auc_roc, _DECIMALES) if auc_roc is not None else None,
        "auc_pr": round(auc_pr, _DECIMALES) if auc_pr is not None else None,
    }


def recall_por_tipologia(
    tipologias: list[str | None],
    indices_alerta: list[int],
) -> dict[str, float]:
    """Por cada tipología inyectada, qué fracción cayó en las alertas."""
    totales: Counter[str] = Counter(
        tipologia for tipologia in tipologias if tipologia is not None
    )
    encontradas: Counter[str] = Counter(
        tipologias[i] for i in indices_alerta if tipologias[i] is not None
    )
    return {
        tipologia: round(encontradas[tipologia] / total, _DECIMALES)
        for tipologia, total in sorted(totales.items())
    }
