"""Pruebas del pipeline: validación → esquema común → features → modelo."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src import alerts as alerts_mod
from src import anomaly_detection as detect
from src import data_processing as dp
from src import evaluation as ev


def make_creditcard_like(n: int = 400, fraud_rate: float = 0.05) -> pd.DataFrame:
    """Dataset sintético con la estructura de creditcard.csv (V1..V4, Time, Amount, Class)."""
    rng = np.random.default_rng(42)
    n_fraud = int(n * fraud_rate)
    df = pd.DataFrame(
        {
            "Time": rng.uniform(0, 172800, n),
            "V1": rng.normal(0, 1, n),
            "V2": rng.normal(0, 1, n),
            "V3": rng.normal(0, 1, n),
            "V4": rng.normal(0, 1, n),
            "Amount": np.abs(rng.normal(50, 30, n)).round(2),
            "Class": [0] * (n - n_fraud) + [1] * n_fraud,
        }
    )
    # Los fraudes tienen importes atípicos para que el problema sea separable
    df.loc[df["Class"] == 1, "Amount"] = (
        rng.normal(900, 150, n_fraud).round(2)
    )
    return df


@pytest.fixture()
def config() -> dp.DatasetConfig:
    return dp.DATASET_CONFIGS["creditcard"]


def test_validate_detects_missing_column(config):
    df = pd.DataFrame({"Otra": [1, 2]})
    report = dp.validate_dataset(df, config)
    assert not report.ok
    assert "Amount" in report.missing_required


def test_validate_reports_label_distribution(config):
    report = dp.validate_dataset(make_creditcard_like(), config)
    assert report.ok
    assert report.label_present
    assert report.label_distribution["1"] == 20


def test_to_common_schema(config):
    df = make_creditcard_like(100)
    common = dp.to_common_schema(df, config)
    for col in ("transaction_id", "timestamp", "amount", "is_anomaly"):
        assert col in common.columns
    assert len(common) == 100
    assert common["amount"].notna().all()


def test_prepare_features_excludes_label(config):
    df = make_creditcard_like(200)
    common = dp.to_common_schema(df, config)
    X, y = dp.prepare_features(common)
    assert "is_anomaly" not in X.columns
    assert "Class" not in X.columns
    assert y is not None and len(y) == 200


def test_load_dataset_accepts_uploaded_file():
    """Streamlit entrega un UploadedFile (file-like), no una ruta: debe funcionar."""
    import io

    csv_bytes = b"Time,V1,Amount,Class\n0,0.1,10.5,0\n1,0.2,99.9,1\n"
    buf = io.BytesIO(csv_bytes)
    buf.name = "creditcard.csv"  # simulate UploadedFile.name

    df = dp.load_dataset(buf)
    assert len(df) == 2
    assert list(df.columns) == ["Time", "V1", "Amount", "Class"]


def test_load_dataset_semicolon_separated(tmp_path):
    """Detecta separador ';' además de ','."""
    p = tmp_path / "archivo.csv"
    p.write_text("Time;Amount;Class\n0;10,5;0\n1;99,9;1\n", encoding="utf-8")
    df = dp.load_dataset(str(p))
    assert df.shape == (2, 3)


def test_clean_removes_duplicate_rows(config):
    df = make_creditcard_like(50)
    df = pd.concat([df, df.head(10)], ignore_index=True)  # 10 duplicados exactos
    common = dp.to_common_schema(df, config)
    cleaned, stats = dp.clean(common)
    assert stats["duplicados_quitados"] == 10
    assert len(cleaned) == 50


def test_isolation_forest_marks_extreme_amounts():
    df = make_creditcard_like(500)
    common = dp.to_common_schema(df, dp.DATASET_CONFIGS["creditcard"])
    X, _ = dp.prepare_features(common)

    trained = detect.train_isolation_forest(X, contamination=0.05)
    scores = detect.score(trained, X)
    threshold = detect.default_threshold(scores, 0.05)
    is_alert = detect.predict(trained, X, threshold)

    assert is_alert.sum() == pytest.approx(25, abs=3)
    # Los importes altos deben recibir puntuación superior a la mediana
    assert (
        scores[common["amount"] > common["amount"].quantile(0.9)].mean()
        > np.median(scores)
    )


def test_supervised_models_run_and_metrics():
    df = make_creditcard_like(600)
    common = dp.to_common_schema(df, dp.DATASET_CONFIGS["creditcard"])
    X, y = dp.prepare_features(common)

    for name in ("Random Forest", "Regresión logística"):
        trained = detect.train_model(name, X, y)
        scores = detect.score(trained, X)
        pred = (scores >= 0.5).astype(int)
        metrics = ev.supervised_metrics(y.values, pred, scores)
        assert 0 <= metrics["precision"] <= 1
        assert 0 <= metrics["recall"] <= 1
        assert metrics["roc_auc"] is not None


def test_alerts_priority_and_summary():
    df = make_creditcard_like(300)
    common = dp.to_common_schema(df, dp.DATASET_CONFIGS["creditcard"])
    X, _ = dp.prepare_features(common)

    trained = detect.train_isolation_forest(X, contamination=0.10)
    scores = detect.score(trained, X)
    is_alert = detect.predict(trained, X, detect.default_threshold(scores, 0.10))

    result = alerts_mod.build_alerts(common, scores, is_alert)
    assert len(result) == is_alert.sum()
    assert set(result["risk_level"]) <= {"Alta", "Media", "Baja"}
    # Orden descendente de prioridad: Alta primero
    order = {"Alta": 0, "Media": 1, "Baja": 2}
    ranks = result["risk_level"].map(order).tolist()
    assert ranks == sorted(ranks)

    summary = alerts_mod.summary(result, len(common))
    assert summary["total_alertas"] == len(result)
    assert summary["pct_alertas"] == pytest.approx(10, abs=2)
    assert summary["pct_no_marcadas"] > 0


def test_processing_report_requires_measured_baseline():
    rep = ev.processing_report(1.0, 2.0, 1000)
    assert rep["total_seconds"] == 3.0
    assert rep["review_reduction_pct"] is None

    rep2 = ev.processing_report(
        1.0, 2.0, 1000,
        baseline_manual_minutes=60.0,
        prototype_review_minutes=20.0,
    )
    assert rep2["review_reduction_pct"] == pytest.approx(66.67, abs=0.01)


def test_unavailable_models_without_labels():
    X = pd.DataFrame({"a": [1.0, 2.0, 3.0]})
    assert detect.available_models(X, None) == ["Isolation Forest"]
