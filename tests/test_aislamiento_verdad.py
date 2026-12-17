"""Prueba de la regla crítica RNF-02 (regla 1 de AGENTS.md).

Regla precisa:
    - `app/evaluacion/` es el único módulo que LEE `verdad_referencia`.
    - `app/simulador/inyector.py` es el único que la ESCRIBE (RN-02: las
      etiquetas solo las genera el inyector).
    - `app/detector/`, `app/api/` y `app/ui/` no pueden tocarla en absoluto:
      el detector y la interfaz de auditoría deben quedar ciegos a la
      verdad de referencia.

La revisión se hace sobre el código fuente con AST, para que siga
protegiendo el sistema cuando en S2 se agreguen más módulos.
"""

from __future__ import annotations

import ast
from pathlib import Path

RAIZ_APP = Path(__file__).resolve().parents[1] / "app"

# Módulos autorizados a tocar la verdad de referencia.
MODULOS_PERMITIDOS = {
    RAIZ_APP / "db" / "modelos.py",      # definición del modelo (RNF-02)
    RAIZ_APP / "simulador" / "inyector.py",  # único escritor (RN-02)
}


def _modulos_python() -> list[Path]:
    return sorted(RAIZ_APP.rglob("*.py"))


def _modulos_evaluacion() -> set[Path]:
    return set((RAIZ_APP / "evaluacion").rglob("*.py"))


def _nombres_importados(nodo: ast.AST) -> set[str]:
    nombres: set[str] = set()
    if isinstance(nodo, ast.ImportFrom):
        nombres.update(ali.asname or ali.name for ali in nodo.names)
    elif isinstance(nodo, ast.Import):
        nombres.update((ali.asname or ali.name).split(".")[0] for ali in nodo.names)
    return nombres


def _cadenas_en_llamadas(nodo: ast.AST) -> set[str]:
    """Cadenas literales usadas dentro de llamadas (p. ej. text("..."))."""
    cadenas: set[str] = set()
    for hijo in ast.walk(nodo):
        if isinstance(hijo, ast.Call):
            for arg in list(hijo.args) + [kw.value for kw in hijo.keywords]:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    cadenas.add(arg.value)
    return cadenas


def test_solo_evaluacion_importa_verdad_referencia() -> None:
    permitidos = MODULOS_PERMITIDOS | _modulos_evaluacion()
    violaciones: list[str] = []

    for archivo in _modulos_python():
        if archivo in permitidos:
            continue
        arbol = ast.parse(archivo.read_text(encoding="utf-8"))
        for nodo in ast.walk(arbol):
            if "VerdadReferencia" in _nombres_importados(nodo):
                violaciones.append(f"{archivo.name}: importa VerdadReferencia")

    assert not violaciones, "RNF-02 violada:\n" + "\n".join(violaciones)


def test_solo_evaluacion_consulta_la_tabla() -> None:
    permitidos = MODULOS_PERMITIDOS | _modulos_evaluacion()
    violaciones: list[str] = []

    for archivo in _modulos_python():
        if archivo in permitidos:
            continue
        arbol = ast.parse(archivo.read_text(encoding="utf-8"))
        for cadena in _cadenas_en_llamadas(arbol):
            if "verdad_referencia" in cadena:
                violaciones.append(f"{archivo.name}: consulta la tabla en {cadena!r}")

    assert not violaciones, "RNF-02 violada:\n" + "\n".join(violaciones)
