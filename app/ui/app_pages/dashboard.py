"""Página del dashboard (RF-12): indicadores, distribución del riesgo,
alertas por canal y por hora. Se actualiza al ejecutar una nueva detección."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.ui import cliente_api

st.caption(
    "Los indicadores se recalculan en cada consulta: se actualizan al "
    "ejecutar una nueva detección. La distribución del riesgo cubre las "
    "alertas persistidas (top-k)."
)

try:
    datos = cliente_api.dashboard()
except cliente_api.ErrorAPI as error:
    st.error(str(error))
    datos = None

if datos:
    ind = datos["indicadores"]

    # --- Fila de KPIs (RF-12) ---
    fila1 = st.columns(4)
    fila1[0].metric("Transacciones analizadas", ind["n_transacciones"])
    fila1[1].metric("Alertas generadas", ind["n_alertas"])
    fila1[2].metric("% de alertas", f"{ind['pct_alertas']:.2f}%")
    fila1[3].metric("Riesgo promedio", f"{ind['riesgo_promedio']:.1f}")

    fila2 = st.columns(4)
    fila2[0].metric("Pendientes", ind["alertas_pendientes"])
    fila2[1].metric("Confirmadas", ind["alertas_confirmadas"])
    fila2[2].metric("Descartadas", ind["alertas_descartadas"])
    tiempo = ind.get("tiempo_revision_promedio_seg")
    fila2[3].metric(
        "Tiempo medio de revisión",
        f"{tiempo} s" if tiempo is not None else "—",
    )

    st.caption(
        f"Ejecución {ind['ejecucion_id']} · modelo {ind['version_modelo']}"
    )

    st.divider()

    # --- Distribución del riesgo (histograma 0–100) ---
    col_izq, col_der = st.columns(2)
    with col_izq:
        with st.container(border=True):
            st.subheader("Distribución del riesgo")
            distribucion = pd.DataFrame(datos["distribucion_riesgo"])
            st.bar_chart(distribucion.set_index("rango")["n_alertas"],
                         height=300)

    with col_der:
        with st.container(border=True):
            st.subheader("Alertas por canal")
            por_canal = datos["alertas_por_canal"]
            if por_canal:
                st.bar_chart(pd.Series(por_canal, name="alertas"),
                             height=300)
            else:
                st.info("Sin alertas con canal registrado.")

    # --- Alertas por hora ---
    with st.container(border=True):
        st.subheader("Alertas por hora del día")
        por_hora = datos["alertas_por_hora"]
        if por_hora:
            serie = pd.Series(por_hora, name="alertas")
            serie.index = serie.index.map(lambda h: f"{int(h):02d}:00")
            st.bar_chart(serie, height=300)
        else:
            st.info("Sin alertas por hora.")
else:
    st.info("No hay ejecuciones de detección todavía.")
