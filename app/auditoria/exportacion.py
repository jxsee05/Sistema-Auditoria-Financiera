"""Exportación de alertas a CSV (RF-13).

Criterio de aceptación:
    Las alertas se descargan en CSV.

El CSV incluye los datos de la transacción y el estado de revisión de
cada alerta, ordenado de mayor a menor riesgo. La columna `origen_dato`
permite distinguir los datos importados de los simulados (RN-05).

Este módulo NO lee `verdad_referencia` (RNF-02): solo consulta
`alertas`, `transacciones` y `revisiones`.
"""

from __future__ import annotations

import csv
import io

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.modelos import Alerta, EjecucionModelo, Revision, Transaccion
from app.simulador.errores import RegistroNoEncontrado

# Columnas del CSV, en español (encabezados estables para la tesis).
COLUMNAS: tuple[str, ...] = (
    "id_alerta",
    "id_transaccion",
    "fecha_hora",
    "cuenta_origen",
    "cuenta_destino",
    "monto",
    "moneda",
    "canal",
    "tipo_operacion",
    "origen_dato",
    "riesgo",
    "estado_alerta",
    "n_revisiones",
)

# BOM UTF-8: permite que Excel abra los acentos sin configuración.
_BOM = "\ufeff"


def alertas_a_csv(sesion: Session, ejecucion_id: int) -> str:
    """CSV de las alertas de una ejecución, de mayor a menor riesgo (RF-13)."""
    if sesion.get(EjecucionModelo, ejecucion_id) is None:
        raise RegistroNoEncontrado(f"No existe la ejecución {ejecucion_id}.")

    filas = sesion.execute(
        select(Alerta, Transaccion)
        .join(Transaccion, Alerta.transaccion_id == Transaccion.id)
        .where(Alerta.ejecucion_id == ejecucion_id)
        .order_by(Alerta.riesgo.desc(), Alerta.id)
    ).all()

    # Conteo de revisiones por alerta (0 si no tiene).
    conteos = dict(
        sesion.execute(
            select(Revision.alerta_id, func.count(Revision.id)).group_by(
                Revision.alerta_id
            )
        ).all()
    )

    buffer = io.StringIO(newline="")
    escritor = csv.writer(buffer, lineterminator="\r\n")
    escritor.writerow(COLUMNAS)

    for alerta, transaccion in filas:
        escritor.writerow(
            [
                alerta.id,
                transaccion.id,
                transaccion.fecha_hora.isoformat(sep=" "),
                transaccion.cuenta_origen_id,
                transaccion.cuenta_destino_id,
                f"{float(transaccion.monto):.2f}",
                transaccion.moneda,
                transaccion.canal,
                transaccion.tipo_operacion or "",
                transaccion.origen_dato,
                f"{float(alerta.riesgo):.2f}",
                alerta.estado,
                int(conteos.get(alerta.id, 0)),
            ]
        )

    return _BOM + buffer.getvalue()
