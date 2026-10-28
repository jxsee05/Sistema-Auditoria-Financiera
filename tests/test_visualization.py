"""Pruebas de construcción de las figuras del dashboard.

Cubren errores que solo aparecen al renderizar en Streamlit (p. ej. mezclar
go.Indicator con subtrazas tipo 'xy'), por lo que se validan aquí sin
necesidad de levantar la aplicación.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src import alerts as alerts_mod
from src import anomaly_detection as detect
from src import data_processing as dp
from src import evaluation as ev
from src import visualization as viz


@pytest.fixture()
def sample() -> dict:
    """Datos pequeños ya pasados por el pipeline completo."""
    rng = np.random.default_rng(0)
    n = 200
    df = pd.DataFrame(
        {
            "Time": rng.uniform(0, 1000, n),
            "V1": rng.normal(0, 1, n),
            "V2": rng.normal(0, 1, n),
            "Amount": np.abs(rng.normal(50, 20, n)).round(2),
            "Class": [0] * (n - 10) + [1] * 10,
        }
    )
    config = dp.DATASET_CONFIGS["creditcard"]
    common = dp.to_common_schema(df, config)
    cleaned, _ = dp.clean(common)
    X, y = dp.prepare_features(cleaned)

    trained = detect.train_isolation_forest(X, contamination=0.05)
    scores = detect.score(trained, X)
    is_alert = detect.predict(trained, X, detect.default_threshold(scores, 0.05)).astype(bool)
    alertas = alerts_mod.build_alerts(cleaned, scores, is_alert)

    summary = alerts_mod.summary(alertas, len(cleaned))
    summary["processing_seconds"] = 1.23
    return {
        "df": cleaned,
        "scores": scores,
        "is_alert": is_alert,
        "alerts": alertas,
        "summary": summary,
        "y": y,
    }


def test_kpi_cards_builds(sample):
    """go.Indicator requiere specs de tipo 'indicator' en make_subplots."""
    fig = viz.kpi_cards(sample["summary"])
    assert len(fig.data) == 4
    assert all(t.type == "indicator" for t in fig.data)


def test_amount_distribution_builds(sample):
    fig = viz.amount_distribution(sample["df"], sample["alerts"])
    assert len(fig.data) >= 1


def test_alerts_by_risk_builds(sample):
    fig = viz.alerts_by_risk(sample["alerts"])
    assert len(fig.data) >= 1


def test_alerts_by_type_builds(sample):
    fig = viz.alerts_by_type(sample["alerts"])
    assert isinstance(fig, object)


def test_score_distribution_marks_threshold(sample):
    fig = viz.score_distribution(sample["scores"], sample["is_alert"])
    assert len(fig.layout.shapes) >= 1  # línea de umbral


def test_confusion_matrix_and_roc_build(sample):
    y = sample["y"].values
    pred = sample["is_alert"].astype(int)
    cm = ev.confusion_matrix_df(y, pred)
    fig_cm = viz.confusion_matrix_heatmap(cm)
    assert fig_cm.data

    roc_df = ev.roc_curve_points(y, sample["scores"])
    metrics = ev.supervised_metrics(y, pred, sample["scores"])
    fig_roc = viz.roc_fig(roc_df, metrics["roc_auc"])
    assert len(fig_roc.data) == 2


def test_comparison_table_builds():
    results = pd.DataFrame(
        {
            "model": ["Isolation Forest", "Random Forest"],
            "precision": [0.3, 0.8],
            "recall": [0.7, 0.6],
            "f1": [0.42, 0.69],
        }
    )
    fig = viz.comparison_table(results)
    assert len(fig.data) == 3  # una traza por métrica
