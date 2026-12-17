"""Punto de entrada de la interfaz Streamlit.

Ejecutar con:  streamlit run app/ui/Inicio.py

Navegación con `st.navigation` sobre los archivos de `app_pages/`.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Garantiza que la raíz del repositorio esté en sys.path para importar `app.*`
_RAIZ = Path(__file__).resolve().parents[2]
if str(_RAIZ) not in sys.path:
    sys.path.insert(0, str(_RAIZ))

import streamlit as st

st.set_page_config(
    page_title="Auditoría financiera",
    page_icon=":material/shield:",
    layout="wide",
)

from app.ui import cliente_api

pagina = st.navigation(
    [
        st.Page("app_pages/presentacion.py", title="Inicio",
                icon=":material/home:"),
        st.Page("app_pages/simulador.py", title="Simulador",
                icon=":material/savings:"),
        st.Page("app_pages/deteccion.py", title="Detección",
                icon=":material/monitoring:"),
        st.Page("app_pages/alertas.py", title="Alertas",
                icon=":material/notifications:"),
        st.Page("app_pages/dashboard.py", title="Dashboard",
                icon=":material/dashboard:"),
        st.Page("app_pages/evaluacion.py", title="Evaluación",
                icon=":material/scoreboard:"),
    ],
    position="top",
)

st.title(pagina.title, icon=pagina.icon)
st.caption("Bienvenido al sistema de auditoría financiera")

pagina.run()
