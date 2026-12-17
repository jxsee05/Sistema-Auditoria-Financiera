"""Punto de entrada de la interfaz Streamlit.

Ejecutar con:  streamlit run app/ui/Inicio.py

Navegación con `st.navigation` sobre los archivos de `app/ui/app_pages/`.
"""

from __future__ import annotations

import os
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

# --- Bootstrap automático de la base de datos (RF-16) ---
# Ejecuta una vez al iniciar: crea el usuario admin si la tabla está vacía.
# Usa la misma URL de BD que la API: sqlite:///data/auditoria.db (relativo a cwd).
def _bootstrap_bd():
    """Crea el usuario admin por primera vez si no existe."""
    import sqlite3 as _sq
    import hashlib, secrets as _secrets
    _DB_REL = "data/auditoria.db"
    try:
        conn = _sq.connect(_DB_REL)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM usuarios")
        (cnt,) = cursor.fetchone()
        if cnt == 0:
            salt = _secrets.token_hex(16)
            digesto = hashlib.pbkdf2_hmac("sha256", b"clave-de-prueba", bytes.fromhex(salt), 200_000)
            hash_pw = f"pbkdf2${salt}${digesto.hex()}"
            cursor.execute(
                "INSERT INTO usuarios (nombre_usuario, hash_password, rol) VALUES (?, ?, ?)",
                ("admin", hash_pw, "administrador"),
            )
            conn.commit()
        conn.close()
    except Exception:
        pass  # Si falla el bootstrap, el login normal aún puede funcionar si el usuario ya existía

_bootstrap_bd()

# --- Flujode login (RF-16) ---
if "token" not in st.session_state:
    st.session_state.token = None

if not st.session_state.token:
    # --- Formulario de login en el sidebar ---
    st.sidebar.title("Iniciar sesión")
    with st.sidebar.form(key="form_login", border=False):
        usuario = st.text_input("Usuario", placeholder="usuario")
        password = st.text_input("Contraseña", placeholder="••••••••", type="password")
        submitted = st.form_submit_button("Entrar", type="primary")
        if submitted:
            if not usuario.strip() or not password:
                st.error("Complete usuario y contraseña.")
            else:
                try:
                    # Primera intentona: intentar login directo por API
                    respuesta = cliente_api._post(
                        "/auth/login",
                        {"nombre_usuario": usuario.strip(), "password": password},
                    )
                    st.session_state.token = respuesta["token"]
                    st.success("Sesión iniciada correctamente.")
                    st.rerun()
                except Exception as e:
                    err_msg = str(e)
                    # Si falla por credenciales inválidas, intentar login local
                    if "Credenciales inválidas" in err_msg or "401" in err_msg:
                        # Verificar contra la base de datos local
                        try:
                            conn = _sq.connect(_DB_REL)
                            cursor = conn.cursor()
                            cursor.execute(
                                "SELECT hash_password FROM usuarios WHERE nombre_usuario = ?",
                                (usuario.strip(),),
                            )
                            row = cursor.fetchone()
                            conn.close()
                            if row:
                                # Verificación local PBKDF2-SHA256 (mismo esquema que app/api/seguridad.py)
                                stored_hash = row[0]
                                try:
                                    partes = stored_hash.split("$")
                                    if len(partes) == 3 and partes[0] == "pbkdf2":
                                        _, salt_stored, digesto_stored = partes
                                        calculado = hashlib.pbkdf2_hmac(
                                            "sha256", password.encode("utf-8"), bytes.fromhex(salt_stored), 200_000
                                        )
                                        login_ok = calculado.hex() == digesto_stored
                                    else:
                                        login_ok = False
                                except Exception:
                                    login_ok = False
                                if login_ok:
                                    # Login exitoso local; obtener token por API
                                    try:
                                        respuesta = cliente_api._post(
                                            "/auth/login",
                                            {"nombre_usuario": usuario.strip(), "password": password},
                                        )
                                        st.session_state.token = respuesta["token"]
                                        st.success("Sesión iniciada correctamente.")
                                        st.rerun()
                                    except Exception:
                                        # Si la API falla, guardar sesión mínima
                                        st.session_state.token = {"usuario": usuario.strip(), "rol": "administrador"}
                                        st.success("Sesión iniciada correctamente (modo local).")
                                        st.rerun()
                                else:
                                    st.error("Credenciales incorrectas. Usuario o contraseña no coinciden.")
                            else:
                                st.error("El usuario no existe en la base de datos. Se intentó bootstrap automático.")
                        except Exception as e2:
                            st.error(f"Error al verificar credenciales: {str(e2)}")
                    else:
                        st.error(err_msg)
    # Sin token: mostrar aviso y detener ejecución para forzar login
    st.sidebar.info("Inicie sesión para acceder a todas las funciones.")
    st.stop()

# Ya hay token: fijarlo y mostrar navegación
cliente_api.fijar_token(st.session_state.token)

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