"""
Gráficos del dashboard (Plotly).

Todas las funciones devuelven figuras de Plotly para usarlas con
`st.plotly_chart(..., use_container_width=True)`.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

PALETTE = {
    "Alta": "#d62728",
    "Media": "#ff7f0e",
    "Baja": "#1f77b4",
    "Sin alerta": "#9e9e9e",
}
TEMPLATE = "plotly_white"


def kpi_cards(summary: dict) -> go.Figure:
    """Fila de indicadores principales (transacciones, alertas, alta, tiempo)."""
    labels = [
        "Transacciones",
        "Alertas",
        "Prioridad alta",
        "Tiempo (s)",
    ]
    values = [
        summary.get("total_transacciones", 0),
        summary.get("total_alertas", 0),
        summary.get("alertas_alta", 0),
        summary.get("processing_seconds", 0),
    ]
    # go.Indicator exige subtrazas declaradas como {"type": "indicator"}
    fig = make_subplots(
        rows=1,
        cols=4,
        specs=[[{"type": "indicator"} for _ in range(4)]],
        horizontal_spacing=0.08,
    )
    for i, (label, value) in enumerate(zip(labels, values), start=1):
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=value,
                title={"text": label},
                number={"font": {"size": 34}},
            ),
            row=1,
            col=i,
        )
    fig.update_layout(
        height=170, margin=dict(t=45, b=10, l=20, r=20), template=TEMPLATE
    )
    return fig


def amount_distribution(
    df: pd.DataFrame, alerts_only: pd.DataFrame | None = None
) -> go.Figure:
    """Histograma de importes con superposición del conjunto de alertas."""
    fig = go.Figure()
    fig.add_trace(
        go.Histogram(
            x=df["amount"], name="Todas", opacity=0.55, nbinsx=60,
            marker_color="#1f77b4",
        )
    )
    if alerts_only is not None and len(alerts_only):
        fig.add_trace(
            go.Histogram(
                x=alerts_only["amount"], name="Alertas", opacity=0.75,
                nbinsx=60, marker_color="#d62728",
            )
        )
    fig.update_layout(
        barmode="overlay", title="Distribución de importes",
        xaxis_title="Importe", yaxis_title="Frecuencia",
        template=TEMPLATE, legend_title="Conjunto",
    )
    return fig


def alerts_by_risk(alerts: pd.DataFrame) -> go.Figure:
    """Barras de alertas por nivel de riesgo (Alta/Media/Baja)."""
    order = ["Alta", "Media", "Baja"]
    counts = alerts["risk_level"].value_counts().reindex(order).fillna(0)
    fig = px.bar(
        x=counts.index,
        y=counts.values,
        color=counts.index,
        color_discrete_map=PALETTE,
        labels={"x": "Nivel de riesgo", "y": "Alertas"},
        title="Alertas por nivel de prioridad",
        text=counts.values,
    )
    fig.update_layout(showlegend=False, template=TEMPLATE)
    return fig


def alerts_by_type(alerts: pd.DataFrame) -> go.Figure:
    """Alertas agrupadas por tipo de transacción, si la variable existe."""
    if "transaction_type" not in alerts.columns or not len(alerts):
        return go.Figure()
    counts = (
        alerts["transaction_type"].value_counts().head(10).sort_values(ascending=True)
    )
    fig = px.bar(
        x=counts.values,
        y=counts.index,
        orientation="h",
        labels={"x": "Alertas", "y": "Tipo de transacción"},
        title="Alertas por tipo de operación",
        color=counts.values,
        color_continuous_scale="OrRd",
    )
    fig.update_layout(showlegend=False, template=TEMPLATE)
    return fig


def score_distribution(scores: np.ndarray, is_alert: np.ndarray) -> go.Figure:
    """Distribución de puntuaciones de anomalía con el umbral marcado."""
    fig = go.Figure()
    fig.add_trace(
        go.Histogram(x=scores, nbinsx=60, name="Puntuaciones",
                     marker_color="#1f77b4", opacity=0.7)
    )
    if is_alert.any():
        threshold = float(np.min(scores[is_alert]))
        fig.add_vline(
            x=threshold, line_dash="dash", line_color="#d62728",
            annotation_text="Umbral", annotation_position="top right",
        )
    fig.update_layout(
        title="Distribución de puntuaciones de anomalía",
        xaxis_title="anomaly_score", yaxis_title="Frecuencia",
        template=TEMPLATE, showlegend=False,
    )
    return fig


def confusion_matrix_heatmap(cm_df: pd.DataFrame) -> go.Figure:
    """Mapa de calor de la matriz de confusión."""
    fig = px.imshow(
        cm_df.values,
        x=list(cm_df.columns),
        y=list(cm_df.index),
        text_auto=True,
        color_continuous_scale="Blues",
        title="Matriz de confusión",
    )
    fig.update_layout(template=TEMPLATE)
    return fig


def roc_fig(df_roc: pd.DataFrame, auc: float | None) -> go.Figure:
    """Curva ROC con el área bajo la curva en el título."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(x=df_roc["fpr"], y=df_roc["tpr"], mode="lines",
                   name=f"AUC = {auc}" if auc else "ROC")
    )
    fig.add_trace(
        go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line_dash="dash",
                   name="Azar", line_color="grey")
    )
    fig.update_layout(
        title="Curva ROC", xaxis_title="Tasa de falsos positivos",
        yaxis_title="Tasa de verdaderos positivos",
        template=TEMPLATE, legend_title="Modelo",
    )
    return fig


def comparison_table(results: pd.DataFrame) -> "go.Figure":
    """Barras comparando F1, recall y precision entre modelos."""
    melted = results.melt(
        id_vars="model", value_vars=["precision", "recall", "f1"],
        var_name="Métrica", value_name="Valor",
    )
    fig = px.bar(
        melted, x="model", y="Valor", color="Métrica", barmode="group",
        title="Comparación de modelos", labels={"model": "Modelo"},
        color_discrete_sequence=["#1f77b4", "#ff7f0e", "#2ca02c"],
    )
    fig.update_layout(template=TEMPLATE, yaxis_range=[0, 1])
    return fig
