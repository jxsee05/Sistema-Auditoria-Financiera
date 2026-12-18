"""Punto de entrada de la interfaz Streamlit.

Ejecutar con:  streamlit run app/ui/Inicio.py

Navegación con `st.navigation` sobre los archivos de `app/ui/app_pages/`.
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

# Las páginas están en app/ui/app_pages/; construimos rutas absolutas
# para que funcionen tanto si se ejecuta desde la raíz como desde app/ui/.
_paginas_dir = Path(__file__).parent / "app_pages"

pagina = st.navigation(
    [
        st.Page(str(_paginas_dir / "presentacion.py"), title="Inicio",
                icon=":material/home:"),
        st.Page(str(_paginas_dir / "simulador.py"), title="Simulador",
                icon=":material/savings:"),
        st.Page(str(_paginas_dir / "deteccion.py"), title="Detección",
                icon=":material/monitoring:"),
        st.Page(str(_paginas_dir / "alertas.py"), title="Alertas",
                icon=":material/notifications:"),
        st.Page(str(_paginas_dir / "dashboard.py"), title="Dashboard",
                icon=":material/dashboard:"),
        st.Page(str(_paginas_dir / "evaluacion.py"), title="Evaluación",
                icon=":material/scoreboard:"),
    ],
    position="top",
)

st.title(pagina.title, icon=pagina.icon)
st.caption("Bienvenido al sistema de auditoría financiera")

pagina.run()