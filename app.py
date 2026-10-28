"""
Aplicación Streamlit: Sistema de detección de anomalías en transacciones
financieras para el apoyo a la auditoría digital bancaria.

Ejecutar con:  streamlit run app.py

Prototipo académico. Las alertas requieren revisión profesional y no
constituyen por sí solas prueba de fraude.
"""

from __future__ import annotations

import os

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from src import alerts as alerts_mod
from src import anomaly_detection as detect
from src import data_processing as dp
from src import evaluation as ev
from src import visualization as viz

st.set_page_config(
    page_title="Auditoría Digital · Detección de Anomalías",
    page_icon="🛡️",
    layout="wide",
)

DATA_DIR = "data"
PAGES = [
    "🏠 Inicio",
    "📁 Datos",
    "📊 Análisis",
    "🤖 Detección",
    "🚨 Alertas",
    "📈 Evaluación",
]


# ---------------------------------------------------------------------------
# Estado de la sesión
# ---------------------------------------------------------------------------
def init_state() -> None:
    defaults = {
        "df_raw": None,          # datos cargados
        "df": None,              # esquema común + limpieza
        "config": None,          # DatasetConfig seleccionado
        "report": None,          # ValidationReport
        "features": None,        # matriz X
        "labels": None,          # serie y (o None)
        "trained": None,         # TrainedModel
        "scores": None,          # np.ndarray
        "threshold": None,       # float
        "is_alert": None,        # np.ndarray bool
        "alerts": None,          # DataFrame de alertas
        "metrics": None,         # dict
        "timing": None,          # dict
        "model_name": None,
    }
    for k, v in defaults.items():
        st.session_state.setdefault(k, v)


def reset_analysis() -> None:
    """Borra todo lo derivado del dataset (al cargar uno nuevo)."""
    for k in (
        "df", "features", "labels", "trained", "scores", "threshold",
        "is_alert", "alerts", "metrics", "timing", "model_name",
    ):
        st.session_state[k] = None


init_state()


# ---------------------------------------------------------------------------
# Barra lateral
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("🛡️ Auditoría Digital")
    st.caption("Prototipo académico · UNMSM 2026")
    page = st.radio("Navegación", PAGES, label_visibility="collapsed")
    st.divider()
    if st.session_state["df"] is not None:
        st.metric("Registros", f"{len(st.session_state['df']):,}".replace(",", " "))
        st.metric("Alertas", len(st.session_state["alerts"]) if st.session_state["alerts"] is not None else "—")
    st.caption(
        "⚠️ Una alerta NO es fraude confirmado: indica una operación "
        "que requiere revisión profesional."
    )


# ---------------------------------------------------------------------------
# Páginas
# ---------------------------------------------------------------------------
def page_inicio() -> None:
    st.title("Sistema de detección de anomalías en transacciones financieras")
    st.markdown(
        """
        **Apoyo a la auditoría digital bancaria** · Prototipo de tesis de
        Ingeniería de Software — Universidad Nacional Mayor de San Marcos.

        Este sistema permite cargar transacciones financieras, ejecutar modelos
        de detección de anomalías, priorizar alertas y exportar los resultados
        para su revisión por el auditor.

        ### Flujo de trabajo
        | Paso | Página | Qué se hace |
        |---|---|---|
        | 1 | 📁 Datos | Carga del CSV y validación de columnas. |
        | 2 | 📊 Análisis | Distribuciones, calidad y variables disponibles. |
        | 3 | 🤖 Detección | Entrenamiento del modelo y cálculo de puntuaciones. |
        | 4 | 🤖 Alertas | Tabla priorizada por nivel de riesgo. |
        | 5 | 📈 Evaluación | Métricas técnicas y tiempos de procesamiento. |
        """
    )

    st.info(
        "**Datasets soportados:** Credit Card Fraud (ULB/Worldline), "
        "PaySim e IBM Transactions for AML. Los archivos se descargan "
        "manualmente desde `data/enlaces_data.txt` (no se versionan en Git)."
    )

    if st.session_state["df"] is not None:
        st.success(
            f"Dataset cargado: **{len(st.session_state['df'])}** registros. "
            "Continúa en la página **📊 Análisis**."
        )
    else:
        st.warning("Aún no has cargado ningún dataset. Ve a **📁 Datos**.")


def page_datos() -> None:
    st.title("📁 Carga y validación de datos")

    col1, col2 = st.columns([2, 1])
    with col1:
        uploaded = st.file_uploader("Sube un archivo CSV o Excel", type=["csv", "xlsx", "xls"])
    with col2:
        dataset_key = st.selectbox(
            "Dataset de referencia",
            options=list(dp.DATASET_CONFIGS.keys()),
            format_func=lambda k: dp.DATASET_CONFIGS[k].name,
        )

    # Archivos ya presentes en data/
    local_files = []
    if os.path.isdir(DATA_DIR):
        local_files = [
            f for f in os.listdir(DATA_DIR) if f.lower().endswith((".csv", ".xlsx"))
        ]
    if local_files:
        st.caption(f"Archivos detectados en `data/`: {', '.join(local_files)}")

    source = None
    if uploaded is not None:
        source = uploaded
    elif local_files:
        choice = st.selectbox("…o selecciona uno local", ["—"] + local_files)
        if choice != "—":
            source = os.path.join(DATA_DIR, choice)

    if source is None:
        st.info("Carga un archivo para comenzar.")
        return

    # Recarga automática si cambia el archivo o el dataset seleccionado
    source_key = (
        dataset_key,
        getattr(uploaded, "name", None) if uploaded is not None else None,
        source if isinstance(source, str) else None,
    )
    needs_load = (
        st.button("🔍 Validar dataset", type="primary")
        or st.session_state["df_raw"] is None
        or st.session_state.get("source_key") != source_key
    )

    if needs_load:
        try:
            with st.spinner("Leyendo archivo…"):
                df_raw = dp.load_dataset(source)
        except Exception as exc:  # noqa: BLE001
            st.error(f"No se pudo leer el archivo: {exc}")
            return

        config = dp.DATASET_CONFIGS[dataset_key]
        report = dp.validate_dataset(df_raw, config)

        st.session_state["df_raw"] = df_raw
        st.session_state["config"] = config
        st.session_state["report"] = report
        st.session_state["source_key"] = source_key
        reset_analysis()

    report = st.session_state["report"]
    config = st.session_state["config"]

    st.subheader("Resultado de la validación")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Registros", f"{report.n_rows:,}".replace(",", " "))
    c2.metric("Columnas", report.n_cols)
    c3.metric("Duplicados", report.duplicates)
    c4.metric(
        "Etiqueta disponible",
        "Sí" if report.label_present else "No",
        help="Sin etiqueta no se pueden calcular precision/recall/F1.",
    )

    for msg in report.messages:
        (st.error if "Faltan" in msg else st.warning if "duplicados" in msg.lower()
         or "negativos" in msg.lower() or "No se encontró" in msg else st.success)(msg)

    if not report.ok:
        st.stop()

    if report.label_present:
        st.caption("Distribución de la etiqueta de referencia:")
        st.json(report.label_distribution)

    with st.expander("Vista previa (primeras 20 filas)"):
        st.dataframe(st.session_state["df_raw"].head(20), width="stretch")

    if st.button("➡️ Preparar datos para el análisis", type="primary"):
        with st.spinner("Normalizando al esquema común y limpiando…"):
            df_common = dp.to_common_schema(st.session_state["df_raw"], config)
            df_clean, stats = dp.clean(df_common)
            X, y = dp.prepare_features(df_clean)
        st.session_state["df"] = df_clean
        st.session_state["features"] = X
        st.session_state["labels"] = y
        st.success(
            f"Datos preparados: {len(df_clean)} registros y {X.shape[1]} variables. "
            "Continúa en **📊 Análisis**."
        )
        st.json(stats)


def page_analisis() -> None:
    st.title("📊 Análisis exploratorio")
    df = st.session_state["df"]
    if df is None:
        st.warning("Primero carga y prepara los datos en **📁 Datos**.")
        return

    st.caption(f"{len(df):,} registros · {st.session_state['features'].shape[1]} variables"
               .replace(",", " "))

    tab1, tab2, tab3 = st.tabs(["Importes", "Tipos de operación", "Calidad"])

    with tab1:
        alerts_df = st.session_state["alerts"]
        st.plotly_chart(
            viz.amount_distribution(df, alerts_df),
            width="stretch",
        )
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Importe medio", f"{df['amount'].mean():,.2f}")
        c2.metric("Importe mediano", f"{df['amount'].median():,.2f}")
        c3.metric("Importe máx.", f"{df['amount'].max():,.2f}")
        c4.metric("Desv. estándar", f"{df['amount'].std():,.2f}")

    with tab2:
        if "transaction_type" in df.columns and df["transaction_type"].nunique() > 1:
            counts = df["transaction_type"].value_counts().head(15)
            fig = px.bar(
                x=counts.values,
                y=counts.index.astype(str),
                orientation="h",
                labels={"x": "Registros", "y": "Tipo de operación"},
                title="Registros por tipo de operación",
                color=counts.values,
                color_continuous_scale="Blues",
            )
            fig.update_layout(showlegend=False, template="plotly_white")
            st.plotly_chart(fig, width="stretch")
            st.dataframe(counts.rename("registros"), width="stretch")
        else:
            st.info("Este dataset no incluye una variable de tipo de operación.")

    with tab3:
        st.subheader("Valores faltantes por columna")
        nulls = df.isna().sum()
        nulls = nulls[nulls > 0]
        if len(nulls):
            st.dataframe(nulls.rename("nulos"), width="stretch")
        else:
            st.success("No hay valores faltantes tras la limpieza.")

        st.subheader("Estadísticas descriptivas")
        st.dataframe(
            df.describe(include="number").T, width="stretch"
        )


def page_deteccion() -> None:
    st.title("🤖 Detección de anomalías")
    X = st.session_state["features"]
    y = st.session_state["labels"]
    if X is None:
        st.warning("Primero prepara los datos en **📁 Datos**.")
        return

    modelos = detect.available_models(X, y)
    col1, col2 = st.columns([2, 1])
    with col1:
        model_name = st.selectbox("Modelo", modelos)
    with col2:
        contamination = st.slider(
            "% de transacciones a marcar", 0.1, 20.0, 5.0, 0.1,
            help="Proporción objetivo de alertas (umbral por cuantil).",
        )

    if y is None and model_name != "Isolation Forest":
        st.warning("Este dataset no tiene etiquetas; usa Isolation Forest.")
        return

    if st.button("🚀 Entrenar y detectar", type="primary"):
        with st.spinner(f"Entrenando {model_name}…"):
            X_model = X.copy()
            trained = detect.train_model(model_name, X_model, y)
            scores, score_s = dp.timed(detect.score, trained, X_model)
            threshold = detect.default_threshold(scores, contamination / 100)
            is_alert = detect.predict(trained, X_model, threshold)
            alerts_df = alerts_mod.build_alerts(
                st.session_state["df"], scores, is_alert.astype(bool)
            )

        st.session_state.update(
            trained=trained,
            scores=scores,
            threshold=threshold,
            is_alert=is_alert.astype(bool),
            alerts=alerts_df,
            model_name=model_name,
            timing=ev.processing_report(trained.train_seconds, score_s, len(X_model)),
        )

        if y is not None and y.nunique() > 1:
            st.session_state["metrics"] = ev.supervised_metrics(
                y.values, is_alert, scores
            )
        else:
            st.session_state["metrics"] = None

        st.success(
            f"{model_name} entrenado en {trained.train_seconds:.2f}s · "
            f"puntuación en {score_s:.2f}s"
        )

    if st.session_state["scores"] is not None:
        summary = alerts_mod.summary(
            st.session_state["alerts"], len(st.session_state["df"])
        )
        summary["processing_seconds"] = st.session_state["timing"]["total_seconds"]
        st.plotly_chart(viz.kpi_cards(summary), width="stretch")
        st.plotly_chart(
            viz.score_distribution(
                st.session_state["scores"], st.session_state["is_alert"]
            ),
            width="stretch",
        )
        st.caption(f"Umbral aplicado: {st.session_state['threshold']:.4f}")
        st.info("Consulta el detalle en la página **🚨 Alertas**.")


def page_alertas() -> None:
    st.title("🚨 Alertas para revisión")
    alerts_df = st.session_state["alerts"]
    if alerts_df is None:
        st.warning("Primero ejecuta la detección en **🤖 Detección**.")
        return

    st.caption(
        f"{len(alerts_df):,} de {len(st.session_state['df']):,} transacciones "
        "requieren revisión · ordenadas por prioridad".replace(",", " ")
    )

    c1, c2 = st.columns([1, 3])
    with c1:
        risk_filter = st.multiselect(
            "Nivel de riesgo", ["Alta", "Media", "Baja"], default=["Alta", "Media", "Baja"]
        )
    with c2:
        text_filter = st.text_input("Buscar por ID o tipo de operación")

    view = alerts_df[alerts_df["risk_level"].isin(risk_filter)]
    if text_filter:
        mask = view["transaction_id"].astype(str).str.contains(
            text_filter, case=False, na=False
        ) | view.get(
            "transaction_type", pd.Series("", index=view.index)
        ).astype(str).str.contains(text_filter, case=False, na=False)
        view = view[mask]

    st.plotly_chart(viz.alerts_by_risk(view), width="stretch")

    cols = [
        c for c in (
            "transaction_id", "timestamp", "amount", "transaction_type",
            "risk_level", "anomaly_score", "alert_reason",
        ) if c in view.columns
    ]
    st.dataframe(view[cols], width="stretch", height=420)

    st.download_button(
        "⬇️ Descargar alertas (CSV)",
        data=view[cols].to_csv(index=False).encode("utf-8"),
        file_name="alertas_auditoria.csv",
        mime="text/csv",
    )


def page_evaluacion() -> None:
    st.title("📈 Evaluación de modelos")
    metrics = st.session_state["metrics"]
    timing = st.session_state["timing"]

    if timing is None:
        st.warning("Primero ejecuta la detección en **🤖 Detección**.")
        return

    st.subheader("Tiempos de procesamiento")
    t1, t2, t3 = st.columns(3)
    t1.metric("Entrenamiento", f"{timing['train_seconds']} s")
    t2.metric("Puntuación", f"{timing['score_seconds']} s")
    t3.metric(
        "Rendimiento",
        f"{timing['transactions_per_second']} transacciones/s"
        if timing["transactions_per_second"] else "—",
    )

    if metrics is None:
        st.info(
            "Este dataset no tiene etiquetas de referencia: no es posible "
            "calcular precision, recall, F1 ni ROC-AUC. El prototipo reporta "
            "solo tiempos e indicadores operativos (como corresponde a un "
            "enfoque no supervisado sin ground truth)."
        )
        return

    st.subheader("Métricas supervisadas")
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Precision", metrics["precision"])
    m2.metric("Recall", metrics["recall"])
    m3.metric("F1-score", metrics["f1"])
    m4.metric("FPR", metrics["fpr"])
    m5.metric("ROC-AUC", metrics["roc_auc"] if metrics["roc_auc"] is not None else "—")

    cm = ev.confusion_matrix_df(
        st.session_state["labels"].values, st.session_state["is_alert"]
    )
    st.plotly_chart(viz.confusion_matrix_heatmap(cm), width="stretch")

    if metrics["roc_auc"] is not None:
        roc_df = ev.roc_curve_points(
            st.session_state["labels"].values, st.session_state["scores"]
        )
        st.plotly_chart(viz.roc_fig(roc_df, metrics["roc_auc"]), width="stretch")

    with st.expander("Nota metodológica"):
        st.markdown(
            "La **reducción del tiempo de revisión manual** solo se reporta "
            "cuando se mide con un procedimiento de comparación documentado "
            "(línea base vs. prototipo sobre los mismos casos). No se estima "
            "por anticipado."
        )


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------
renderers = {
    "🏠 Inicio": page_inicio,
    "📁 Datos": page_datos,
    "📊 Análisis": page_analisis,
    "🤖 Detección": page_deteccion,
    "🚨 Alertas": page_alertas,
    "📈 Evaluación": page_evaluacion,
}
renderers[page]()
