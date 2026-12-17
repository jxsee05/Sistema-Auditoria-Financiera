"""Página de alertas: explicación (RF-09) y revisión del auditor (RF-11)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.ui import cliente_api

st.warning(cliente_api.AVISO_RN03)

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
    etiqueta = st.selectbox("Ejecución", list(opciones))
    ejecucion_id = opciones[etiqueta]

    try:
        alertas = cliente_api.listar_alertas(ejecucion_id)
    except cliente_api.ErrorAPI as error:
        st.error(str(error))
        alertas = []

    if not alertas:
        st.info("La ejecución no generó alertas.")
    else:
        # --- RF-13: descarga de las alertas en CSV ---
        try:
            csv_alertas = cliente_api.exportar_alertas(ejecucion_id)
        except cliente_api.ErrorAPI as error:
            st.error(str(error))
            csv_alertas = None
        if csv_alertas is not None:
            st.download_button(
                "Descargar alertas en CSV (RF-13)",
                data=csv_alertas,
                file_name=f"alertas_ejecucion_{ejecucion_id}.csv",
                mime="text/csv",
            )

        alerta_etiquetas = {
            f"Alerta {a['id']} · riesgo {a['riesgo']:.1f} · {a['estado']}":
            a["id"]
            for a in alertas
        }
        seleccion = st.selectbox("Alerta a revisar", list(alerta_etiquetas))
        alerta = next(
            a for a in alertas if a["id"] == alerta_etiquetas[seleccion]
        )

        # --- RF-09: explicación con valor, valor típico y desviación ---
        st.subheader("Explicación de la alerta (RF-09)")
        explicacion = alerta.get("explicacion") or {}
        variables = explicacion.get("variables", [])
        if variables:
            st.dataframe(
                pd.DataFrame(variables),
                width="stretch",
                hide_index=True,
            )
        else:
            st.info("Esta alerta no tiene explicación registrada.")
        st.caption(explicacion.get("nota", ""))

        # --- RF-11: revisión del auditor ---
        st.subheader("Revisión del auditor (RF-11)")
        with st.form("form_revision"):
            col1, col2 = st.columns(2)
            with col1:
                auditor = st.text_input("Auditor (nombre)")
            with col2:
                segundos = st.number_input(
                    "Tiempo de revisión (segundos)", min_value=0, value=0,
                    step=1,
                )
            decision = st.segmented_control(
                "Decisión", options=["confirmada", "descartada"],
                selection_mode="single",
            )
            comentario = st.text_area(
                "Comentario (opcional)",
                placeholder="Motivo de la confirmación o descarte…",
            )
            enviado = st.form_submit_button("Guardar revisión", type="primary")

        if enviado:
            if not auditor.strip():
                st.error("Indique el nombre del auditor.")
            elif not decision:
                st.error("Elija una decisión: confirmada o descartada.")
            else:
                try:
                    cliente_api.revisar_alerta(
                        alerta_id=alerta["id"],
                        auditor=auditor.strip(),
                        decision=decision,
                        comentario=comentario.strip(),
                        segundos=int(segundos),
                    )
                    st.success("Revisión registrada (RN-04: historial intacto).")
                    st.rerun()
                except cliente_api.ErrorAPI as error:
                    st.error(str(error))

        # Historial append-only de la alerta
        try:
            historial = cliente_api.historial_revisiones(alerta["id"])
        except cliente_api.ErrorAPI as error:
            st.error(str(error))
            historial = []

        if historial:
            with st.expander(
                f"Historial de revisiones ({len(historial)})"
            ):
                st.dataframe(
                    pd.DataFrame(historial),
                    width="stretch",
                    hide_index=True,
                )
