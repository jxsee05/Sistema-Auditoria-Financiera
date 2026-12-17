"""Página del simulador: clientes, transacciones manuales y lotes (RF-01 a RF-06)."""

from __future__ import annotations

from datetime import datetime

import pandas as pd
import streamlit as st

from app.ui import cliente_api

# Canales válidos (app/simulador/constantes.py).
CANALES = ["web", "app", "cajero", "ventanilla", "agente"]
MONEDAS = ["PEN", "USD"]


def _obtener_clientes() -> list[dict]:
    try:
        return cliente_api.listar_clientes()
    except cliente_api.ErrorAPI as error:
        st.error(str(error))
        return []


def _cuentas_planas(clientes: list[dict]) -> dict[str, int]:
    """Etiqueta de cuenta → id, para los selectores."""
    opciones: dict[str, int] = {}
    for cliente in clientes:
        for cuenta in cliente.get("cuentas", []):
            etiqueta = (
                f"{cliente['nombre_simulado']} · {cuenta['banco']} "
                f"({cuenta['moneda']}) · id {cuenta['id']}"
            )
            opciones[etiqueta] = cuenta["id"]
    return opciones


clientes = _obtener_clientes()

pestaña_cuenta, pestaña_transaccion, pestaña_lote, pestaña_import = st.tabs(
    ["Cliente con cuentas", "Transacción manual", "Lote masivo", "Importar IBM AML"]
)

# ---------------------------------------------------------------------------
# NUEVA: RF-06 importación de dataset IBM AML
# ---------------------------------------------------------------------------
with pestaña_import:
    st.caption("RF-06: importación de dataset formato IBM Transactions for AML")
    st.markdown(
        "Sube un archivo CSV con las columnas obligatorias: `Timestamp`, `From Account`, "
        "`To Account`, `Amount Paid`, `Payment Currency`, `Payment Format`, `Is Laundering`."
    )
    with st.form(key="form_import_ibm", border=False):
        archivo_csv = st.file_uploader("Seleccionar archivo CSV", type="csv")
        st.caption("Ejemplo de filas esperadas:")
        st.code(
            "Timestamp,From Account,To Account,Amount Paid,Payment Currency,Payment Format,Is Laundering\n"
            "2022-09-01 00:00:00,ACC001,ACC002,1500.00,USD,Wire,1",
            language="csv",
        )
        btn_importar = st.form_submit_button("Importar", type="primary")

    if btn_importar and archivo_csv is not None:
        try:
            from io import io as _io_module

            contenido = archivo_csv.read().decode("utf-8-sig")
            from fastapi.testclient import TestClient as _TC

            # Leer por columnas y validar
            lineas = contenido.strip().splitlines()
            header = lineas[0].split(",")
            columnas_esperadas = {
                "Timestamp",
                "From Account",
                "To Account",
                "Amount Paid",
                "Payment Currency",
                "Payment Format",
                "Is Laundering",
            }
            faltantes = columnas_esperadas - set(header)
            if faltantes:
                st.error(
                    f"CSV IBM AML falta columnas obligatorias: {', '.join(sorted(faltantes))}"
                )
            else:
                # Llamar al servicio de importación por API
                try:
                    resp = cliente_api._post(
                        "/simulador/importar",
                        files={"archivo": ("ibm_aml.csv", contenido, "text/csv")},
                    )
                    st.success(
                        f"Importadas {resp.json()['n_filas']} transacciones, "
                        f"{resp.json()['n_etiquetas']} etiquetadas como lavado_ibm."
                    )
                except Exception as e2:
                    st.error(f"Error al importar por API: {str(e2)}")
        except Exception as e:
            st.error(f"Error al procesar el archivo: {str(e)}")

# ---------------------------------------------------------------------------
# RF-01: crear cliente con al menos una cuenta
# ---------------------------------------------------------------------------
with pestaña_cuenta:
    with st.form("form_cliente", border=True):
        st.caption("RF-01: crea un cliente con al menos una cuenta.")
        nombre = st.text_input("Nombre simulado del cliente")
        segmento = st.text_input("Segmento (opcional)")
        col1, col2, col3 = st.columns(3)
        with col1:
            banco = st.text_input("Banco", value="Banco W")
        with col2:
            moneda = st.selectbox("Moneda", MONEDAS)
        with col3:
            saldo = st.number_input(
                "Saldo inicial", min_value=0.0, value=1000.0, step=100.0
            )
        enviado = st.form_submit_button("Crear cliente", type="primary")

    if enviado:
        if not nombre.strip():
            st.error("Escriba el nombre del cliente.")
        else:
            try:
                cliente = cliente_api.crear_cliente(
                    nombre.strip(), banco.strip() or "Banco",
                    moneda, saldo, segmento.strip() or None,
                )
                st.success(
                    f"Cliente {cliente['id']} creado con "
                    f"{len(cliente['cuentas'])} cuenta(s)."
                )
                st.rerun()
            except cliente_api.ErrorAPI as error:
                st.error(str(error))

# ---------------------------------------------------------------------------
# RF-02: transacción manual
# ---------------------------------------------------------------------------
with pestaña_transaccion:
    cuentas = _cuentas_planas(clientes)

    if not cuentas:
        st.info("Primero cree al menos un cliente con una cuenta.")
    else:
        with st.form("form_transaccion", border=True):
            st.caption("RF-02: registra una transacción manual por su cuenta.")
            etiquetas = list(cuentas)
            col1, col2 = st.columns(2)
            with col1:
                origen = st.selectbox("Cuenta de origen", etiquetas)
            with col2:
                destino = st.selectbox(
                    "Cuenta de destino", etiquetas,
                    index=1 if len(etiquetas) > 1 else 0,
                )
            col1, col2, col3 = st.columns(3)
            with col1:
                monto = st.number_input(
                    "Monto", min_value=0.01, value=150.0, step=10.0
                )
            with col2:
                moneda_t = st.selectbox("Moneda", MONEDAS, key="moneda_t")
            with col3:
                canal = st.selectbox("Canal", CANALES)
            fecha_hora = st.datetime_input(
                "Fecha y hora", value=datetime(2026, 3, 2, 10, 0)
            )
            enviado_t = st.form_submit_button("Registrar", type="primary")

        if enviado_t:
            if cuentas[origen] == cuentas[destino]:
                st.error("La cuenta de origen y destino no pueden ser la misma.")
            else:
                try:
                    transaccion = cliente_api.registrar_transaccion(
                        origen_id=cuentas[origen],
                        destino_id=cuentas[destino],
                        monto=monto,
                        moneda=moneda_t,
                        canal=canal,
                        fecha_hora=fecha_hora.isoformat(),
                    )
                    st.success(
                        f"Transacción {transaccion['id']} registrada en el "
                        f"lote {transaccion['lote_id']}."
                    )
                except cliente_api.ErrorAPI as error:
                    st.error(str(error))

# ---------------------------------------------------------------------------
# RF-03: lote masivo determinista
# ---------------------------------------------------------------------------
with pestaña_lote:
    with st.form("form_lote", border=True):
        st.caption(
            "RF-03: genera un lote determinista (misma semilla = mismo lote)."
        )
        col1, col2, col3 = st.columns(3)
        with col1:
            cantidad = st.number_input(
                "Cantidad de transacciones", min_value=1, max_value=5000,
                value=100, step=10,
            )
        with col2:
            tasa = st.number_input(
                "Tasa de anomalías", min_value=0.0, max_value=0.5,
                value=0.1, step=0.01,
            )
        with col3:
            semilla = st.number_input(
                "Semilla", min_value=0, value=1, step=1
            )
        col1, col2 = st.columns(2)
        with col1:
            inicio = st.date_input("Fecha inicio").isoformat() + "T00:00:00"
        with col2:
            fin = st.date_input("Fecha fin").isoformat() + "T23:59:59"
        col1, col2 = st.columns(2)
        with col1:
            canal_l = st.selectbox("Canal de las transacciones", CANALES, key="canal_l")
        with col2:
            tipologia = st.selectbox(
                "Tipología de anomalías (RF-04)",
                [
                    "monto_atipico",
                    "horario_inusual",
                    "fraccionamiento",
                    "rafaga",
                    "cuenta_de_paso",
                    "nuevo_beneficiario",
                    "cambio_moneda_inusual",
                ],
            )
        enviado_l = st.form_submit_button("Generar lote", type="primary")

    if enviado_l:
        try:
            lote = cliente_api.generar_lote(
                cantidad=int(cantidad), inicio=inicio, fin=fin,
                tasa=tasa, semilla=int(semilla), canal=canal_l,
                tipologia=tipologia,
            )
            st.success(
                f"Lote {lote['id']} generado: {lote['n_transacciones']} "
                "transacciones deterministas (RNF-01)."
            )
        except cliente_api.ErrorAPI as error:
            st.error(str(error))

# ---------------------------------------------------------------------------
# Histórico de solo agregación (RN-04)
# ---------------------------------------------------------------------------
st.divider()
st.subheader("Histórico de transacciones")
try:
    historial = cliente_api.historial()
    if historial:
        st.dataframe(pd.DataFrame(historial), width="stretch", hide_index=True)
    else:
        st.info("Todavía no hay transacciones registradas.")
except cliente_api.ErrorAPI as error:
    st.error(str(error))
