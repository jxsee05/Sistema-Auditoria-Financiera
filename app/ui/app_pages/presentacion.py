"""Página de presentación del sistema (descripción y resumen de operaciones)."""

from __future__ import annotations

import streamlit as st

from app.ui import cliente_api

st.subheader("Descripción del sistema")

st.markdown(
    """
    **Sistema simulador de transacciones bancarias integrado con un módulo de
    detección de anomalías para el apoyo a la auditoría digital.**

    El sistema permite:

    1. **Simular** la operación bancaria diaria: clientes con cuentas,
       transacciones manuales y lotes masivos deterministas (RNF-01).
    2. **Detectar** transacciones atípicas con Isolation Forest, el
       módulo de detección de anomalías.
    3. **Auditar**: cada alerta incluye su explicación y es revisada por
       un auditor que confirma, descarta o comenta su decisión (RN-04:
       las decisiones nunca se borran).
    4. **Visualizar** un dashboard con indicadores, distribución del
       riesgo y alertas por canal y hora.

    Esta es una **aplicación académica** que genera datos simulados; no
    procesa datos reales de personas.
    """
)

st.divider()
st.subheader("Resumen de operaciones")

try:
    clientes = cliente_api.listar_clientes()
    ejecuciones = cliente_api.listar_ejecuciones()
    alertas_totales = sum(ejecucion["n_alertas"] for ejecucion in ejecuciones)

    col1, col2, col3, col4 = st.columns(4, border=True)
    col1.metric("Clientes registrados", len(clientes))
    col2.metric(
        "Transacciones analizadas",
        sum(e.get("n_transacciones", 0) or 0 for e in ejecuciones),
    )
    col3.metric("Detecciones ejecutadas", len(ejecuciones))
    col4.metric("Alertas generadas", alertas_totales)
except cliente_api.ErrorAPI as error:
    st.error(str(error))
