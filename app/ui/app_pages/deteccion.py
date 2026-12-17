"""Página de detección: ejecutar el modelo y consultar ejecuciones (RF-07, RF-10)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.ui import cliente_api

st.markdown(
    "Ejecute el módulo de detección de anomalías (Isolation Forest) sobre "
    "un lote o un rango de fechas. Los parámetros permitidos varían por "
    "ejecución y quedan registrados (RF-10)."
)

try:
    clientes = cliente_api.listar_clientes()
    cuentas: list[dict] = []
    for cliente in clientes:
        cuentas.extend(cliente.get("cuentas", []))
except cliente_api.ErrorAPI as error:
    st.error(str(error))
    clientes, cuentas = [], []

with st.form("form_deteccion", border=True):
    st.caption("RF-07: ejecutar una detección con filtros y parámetros.")
    col1, col2 = st.columns(2)
    with col1:
        lote_id = st.number_input(
            "Lote_id (0 = todas las cuentas)", min_value=0, value=0, step=1
        )
    with col2:
        cliente_id = st.number_input(
            "Cliente_id (0 = todos)", min_value=0, value=0, step=1
        )
    col1, col2 = st.columns(2)
    with col1:
        cuenta_id = st.number_input(
            "Cuenta_id (0 = todas)", min_value=0, value=0, step=1
        )
    with col2:
        k_alertas = st.number_input(
            "k_alertas (máx. a persistir)", min_value=1, max_value=100,
            value=10, step=1,
        )
    col1, col2, col3 = st.columns(3)
    with col1:
        semilla = st.number_input("Semilla", min_value=0, value=42, step=1)
    with col2:
        estimadores = st.number_input(
            "n_estimators", min_value=10, max_value=1000, value=200, step=10
        )
    with col3:
        contaminacion = st.number_input(
            "contamination", min_value=0.001, max_value=0.5, value=0.05,
            step=0.001,
        )
    enviado = st.form_submit_button("Ejecutar detección", type="primary")

if enviado:
    filtros: dict = {
        "lote_id": int(lote_id),
        "cliente_id": int(cliente_id),
        "cuenta_id": int(cuenta_id),
        "k_alertas": int(k_alertas),
        "semilla": int(semilla),
        "n_estimators": int(estimadores),
        "contamination": contaminacion,
    }
    filtros = {clave: valor for clave, valor in filtros.items() if valor}
    try:
        resultado = cliente_api.ejecutar_deteccion(**filtros)
        st.success(
            f"Ejecución {resultado['ejecucion_id']} completada: "
            f"{resultado['n_transacciones']} transacciones analizadas, "
            f"{resultado['n_alertas']} alertas."
        )
    except cliente_api.ErrorAPI as error:
        st.error(str(error))

# ---------------------------------------------------------------------------
# RF-10: consulta de ejecuciones
# ---------------------------------------------------------------------------
st.divider()
st.subheader("Ejecuciones del detector (RF-10)")

try:
    ejecuciones = cliente_api.listar_ejecuciones()
    if ejecuciones:
        filas = []
        for ejecucion in ejecuciones:
            parametros = ejecucion.get("parametros") or {}
            filas.append(
                {
                    "ejecucion_id": ejecucion["ejecucion_id"],
                    "fecha": ejecucion["fecha"],
                    "version_modelo": ejecucion["version_modelo"],
                    "semilla": parametros.get("semilla"),
                    "k_alertas": parametros.get("k_alertas"),
                    "contamination": parametros.get("contamination"),
                    "rango_inicio": ejecucion["rango_inicio"],
                    "rango_fin": ejecucion["rango_fin"],
                    "n_transacciones": ejecucion["n_transacciones"],
                    "n_alertas": ejecucion["n_alertas"],
                }
            )
        st.dataframe(pd.DataFrame(filas), width="stretch",
                     hide_index=True)
    else:
        st.info("Todavía no hay ejecuciones de detección.")
except cliente_api.ErrorAPI as error:
    st.error(str(error))
