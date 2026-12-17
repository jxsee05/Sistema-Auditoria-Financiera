"""Inyección de anomalías con etiqueta de verdad (RF-04, RN-02).

Criterio de aceptación:
    Cada anomalía inyectada queda en `verdad_referencia` con su
    tipología. El detector no puede leer esa tabla (RNF-02, garantizado
    por `tests/test_aislamiento_verdad.py`).

Registro de tipologías (RNF-10): para agregar una tipología nueva basta
con registrar una función en `TIPOLOGIAS`; el resto del sistema no cambia.

S1 implementa `monto_atipico`; el resto de tipologías (§8 del Documento
de Requisitos) se completa en S4.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from sqlalchemy.orm import Session

from app.db.modelos import Transaccion, VerdadReferencia
from app.simulador.errores import ErrorDeRegla

# Multiplicador del monto típico para la tipología "monto atípico".
FACTOR_MONTO_ATIPICO = 20.0


def _inyectar_monto_atipico(
    transacciones: list[Transaccion],
    seleccion: list[int],
    rng: np.random.Generator,
) -> None:
    """Eleva el monto de las transacciones elegidas por encima del típico."""
    for indice in seleccion:
        transaccion = transacciones[indice]
        factor = FACTOR_MONTO_ATIPICO * float(rng.uniform(0.8, 1.5))
        transaccion.monto = round(float(transaccion.monto) * factor, 2)


# Registro: nombre → (función de inyección, descripción para la tesis).
TIPOLOGIAS: dict[str, Callable[[list[Transaccion], list[int], np.random.Generator], None]] = {
    "monto_atipico": (
        _inyectar_monto_atipico,
        "Operación de monto muy superior al habitual de la cuenta.",
    ),
}


def inyectar_anomalias(
    sesion: Session,
    transacciones: list[Transaccion],
    *,
    tasa: float,
    lote_id: int,
    semilla: int,
    tipologia: str = "monto_atipico",
) -> list[VerdadReferencia]:
    """Marca la fracción `tasa` de las transacciones como anomalías.

    - Modifica las transacciones elegidas (la anomalía debe estar en los
      datos, no solo en la etiqueta).
    - Registra cada una en `verdad_referencia` con su tipología (RF-04).
    - Devuelve las etiquetas creadas.
    """
    if not 0.0 <= tasa < 1.0:
        raise ErrorDeRegla("La tasa de anomalías debe estar entre 0 y 1.")
    if tipologia not in TIPOLOGIAS:
        raise ErrorDeRegla(
            f"Tipología desconocida: '{tipologia}'. Disponibles: "
            + ", ".join(sorted(TIPOLOGIAS))
            + "."
        )
    if not transacciones:
        return []

    funcion_inyeccion, _ = TIPOLOGIAS[tipologia]
    rng = np.random.default_rng(semilla)

    cantidad = int(round(len(transacciones) * tasa))
    if cantidad == 0:
        return []

    # Sin reemplazo, en orden aleatorio fijo (reproducible, RNF-01).
    seleccion = [int(i) for i in rng.choice(len(transacciones), size=cantidad, replace=False)]
    seleccion.sort()

    funcion_inyeccion(transacciones, seleccion, rng)
    sesion.flush()

    etiquetas: list[VerdadReferencia] = []
    for indice in seleccion:
        etiqueta = VerdadReferencia(
            transaccion_id=transacciones[indice].id,
            es_anomalia=True,
            tipologia=tipologia,
            lote_id=lote_id,
        )
        sesion.add(etiqueta)
        etiquetas.append(etiqueta)
    sesion.flush()
    return etiquetas
