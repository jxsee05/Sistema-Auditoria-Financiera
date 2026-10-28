"""
Generación y priorización de alertas para el auditor.

Convierte las puntuaciones de anomalía en:

- `anomaly_score`  → puntuación normalizada a [0, 1].
- `risk_level`     → Alta / Media / Baja según cuantiles.
- `alert_reason`   → motivo básico derivado de los datos disponibles.

Importante: una alerta NO es fraude confirmado; indica una operación que
requiere revisión profesional.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# Umbrales por cuantil sobre las transacciones marcadas como anómalas.
# Alta: 5 % superior de las puntuaciones marcadas; Media: siguientes 25 %.
HIGH_QUANTILE = 0.95
MEDIUM_QUANTILE = 0.75


def normalize_scores(scores: np.ndarray) -> np.ndarray:
    """Escala las puntuaciones a [0, 1] (min-max) para su lectura en el panel."""
    scores = np.asarray(scores, dtype=float)
    lo, hi = np.min(scores), np.max(scores)
    if np.isclose(hi, lo):
        return np.zeros_like(scores)
    return (scores - lo) / (hi - lo)


def assign_risk_levels(scores: np.ndarray, is_alert: np.ndarray) -> pd.Series:
    """Asigna nivel de riesgo a las transacciones marcadas como alerta."""
    scores = np.asarray(scores, dtype=float)
    is_alert = np.asarray(is_alert, dtype=bool)
    levels = np.full(len(scores), "Sin alerta", dtype=object)
    if is_alert.any():
        marked = scores[is_alert]
        high = np.quantile(marked, HIGH_QUANTILE)
        medium = np.quantile(marked, MEDIUM_QUANTILE)
        levels[is_alert & (scores >= high)] = "Alta"
        levels[is_alert & (scores >= medium) & (scores < high)] = "Media"
        levels[is_alert & (scores < medium)] = "Baja"
    return pd.Series(levels, index=pd.RangeIndex(len(scores)), name="risk_level")


def describe_alert(row: pd.Series, amount_q99: float) -> str:
    """Motivo legible de la alerta a partir de los datos de la transacción."""
    reasons: list[str] = []
    if pd.notna(row.get("amount")) and row["amount"] >= amount_q99:
        reasons.append("Importe atípico")
    if row.get("transaction_type", "desconocido") not in ("desconocido", None):
        reasons.append(f"Tipo: {row['transaction_type']}")
    if not reasons:
        reasons.append("Comportamiento inusual frente al patrón general")
    return "; ".join(reasons)


def build_alerts(
    df: pd.DataFrame, scores: np.ndarray, is_alert: np.ndarray
) -> pd.DataFrame:
    """Construye la tabla de alertas ordenada por prioridad descendente."""
    scores = np.asarray(scores, dtype=float)
    is_alert = np.asarray(is_alert, dtype=bool)

    out = df.copy()
    out["anomaly_score"] = normalize_scores(scores)
    out["risk_level"] = assign_risk_levels(scores, is_alert)

    amount_q99 = (
        float(out["amount"].quantile(0.99)) if "amount" in out.columns else np.inf
    )
    out["alert_reason"] = [
        describe_alert(row, amount_q99) if flag else ""
        for (_, row), flag in zip(out.iterrows(), is_alert)
    ]

    order = {"Alta": 0, "Media": 1, "Baja": 2, "Sin alerta": 3}
    alerts = out.loc[is_alert].copy()
    alerts["_ord"] = alerts["risk_level"].map(order)
    alerts = alerts.sort_values(
        ["_ord", "anomaly_score"], ascending=[True, False]
    ).drop(columns="_ord")
    return alerts.reset_index(drop=True)


def summary(alerts: pd.DataFrame, total: int) -> dict:
    """Indicadores operativos del panel de auditoría.

    `pct_no_marcadas` es solo la proporción de transacciones que NO requieren
    revisión; NO representa una reducción medida del tiempo de auditoría (esa
    métrica exige un experimento con línea base, ver evaluation.py).
    """
    by_risk = alerts["risk_level"].value_counts().to_dict() if len(alerts) else {}
    return {
        "total_transacciones": int(total),
        "total_alertas": int(len(alerts)),
        "pct_alertas": round(100 * len(alerts) / total, 3) if total else 0.0,
        "alertas_alta": int(by_risk.get("Alta", 0)),
        "alertas_media": int(by_risk.get("Media", 0)),
        "alertas_baja": int(by_risk.get("Baja", 0)),
        "pct_no_marcadas": (
            round(100 * (1 - len(alerts) / total), 2) if total else 0.0
        ),
    }
