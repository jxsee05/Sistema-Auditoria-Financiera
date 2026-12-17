"""Página de evaluación: métricas del detector (RF-14) e indicadores
operativos de la auditoría (RF-15).

Solo admite ejecuciones sobre lotes generados por el simulador con
inyección; la verdad de referencia no se expone en la interfaz, solo
las métricas agregadas que calcula el módulo de evaluación (RNF-02).
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.ui import cliente_api

try:
    ejecuciones = cliente_api.listar_ejecuciones()
except cliente_api.ErrorAPI as error:
    st.error(str(error))
    ejecuciones = []

if not ejecuciones:
    st.info("Ejecute una detección primero (página Detección).")
else:
    opciones = {
        f"Ejecución {e['ejecucion_id']} · {e['fecha'][:10]} · "
        f"{e['n_alertas']} alertas":
        e["ejecucion_id"]
        for e in ejecuciones
    }
    etiqueta = st.selectbox("Ejecución a evaluar", list(opciones))
    ejecucion_id = opciones[etiqueta]

    # -----------------------------------------------------------------------
    # RF-14: precisión, recall, F1, AUC y líneas base con el mismo k
    # -----------------------------------------------------------------------
    with st.container(border=True):
        st.subheader("Métricas del detector (RF-14)")
        if st.button("Evaluar detector vs líneas base", type="primary"):
            try:
                st.session_state["resultado_evaluacion"] = cliente_api.evaluar(
                    ejecucion_id
                )
            except cliente_api.ErrorAPI as error:
                st.error(str(error))

        resultado = st.session_state.get("resultado_evaluacion")
        if resultado and resultado["ejecucion_id"] == ejecucion_id:
            col1, col2, col3, col4 = st.columns(4, border=True)
            col1.metric("Transacciones", resultado["n_transacciones"])
            col2.metric("Anomalías inyectadas", resultado["n_anomalias"])
            col3.metric("k", resultado["detector"]["k"])
            col4.metric(
                "Alertas coinciden",
                "sí" if resultado["alertas_guardadas_coinciden"] else "no",
            )

            if resultado.get("aviso"):
                st.warning(resultado["aviso"])

            # Comparación de las tres métricas (mismo k).
            filas = [
                "precision", "recall", "f1", "auc_roc", "auc_pr",
                "falsos_positivos", "verdaderos_positivos",
            ]
            comparacion = pd.DataFrame(
                {
                    "detector": resultado["detector"],
                    "línea base (monto)": resultado["linea_base_monto"],
                    "línea base (reglas)": resultado["linea_base_reglas"],
                }
            ).loc[filas]
            st.subheader("Comparación con el mismo k")
            st.dataframe(comparacion, width="stretch")

            st.subheader("Recall por tipología")
            recall = pd.DataFrame(resultado["recall_por_tipologia"]).T
            st.dataframe(recall, width="stretch")

            st.caption(
                f"Versión de la ejecución: {resultado['version_modelo']} · "
                f"parámetros: {resultado['parametros']}"
            )
        else:
            st.caption("Pulse «Evaluar» para calcular las métricas.")

    # -----------------------------------------------------------------------
    # RF-15: % a revisar, tiempo medio y reducción vs muestreo
    # -----------------------------------------------------------------------
    with st.container(border=True):
        st.subheader("Indicadores operativos (RF-15)")
        col_tasa, col_boton = st.columns([1, 1])
        with col_tasa:
            tasa_base = st.number_input(
                "Tasa base del muestreo",
                min_value=0.01,
                max_value=1.0,
                value=0.1,
                step=0.01,
            )
        with col_boton:
            st.write("")  # alineación
            if st.button("Calcular indicadores", type="primary", key="op"):
                try:
                    st.session_state["resultado_operativa"] = cliente_api.operativa(
                        ejecucion_id, tasa_base
                    )
                except cliente_api.ErrorAPI as error:
                    st.error(str(error))

        operativa = st.session_state.get("resultado_operativa")
        if operativa and operativa["ejecucion_id"] == ejecucion_id:
            col1, col2 = st.columns(2, border=True)
            col1.metric(
                "% de transacciones a revisar",
                f"{operativa['pct_transacciones_a_revisar']}%",
            )
            tiempo = operativa["tiempo_revision_promedio_seg"]
            col2.metric(
                "Tiempo promedio de revisión",
                f"{tiempo} s" if tiempo is not None else "sin datos",
            )

            col3, col4 = st.columns(2, border=True)
            col3.metric(
                "Esfuerzo equivalente por muestreo",
                f"{operativa['esfuerzo_muestreo']} transacciones",
            )
            reduccion = operativa["reduccion_vs_muestreo"]
            col4.metric(
                "Reducción frente al muestreo",
                f"{reduccion:.1%}" if reduccion is not None else "sin datos",
            )

            if operativa.get("nota"):
                st.caption(f"Nota: {operativa['nota']}")
        else:
            st.caption("Pulse «Calcular indicadores» para ver los valores.")
