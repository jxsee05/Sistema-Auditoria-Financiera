"""Importador de datasets externos (IBM AML) (RF-06).

Carga masiva de transacciones desde un archivo CSV con formato IBM
Transactions for AML y devuelve las etiquetas de verdad correspondientes.

Este módulo NO toca `verdad_referencia` (RNF-02): solo crea los objetos
de dominio (Cliente, Cuenta, Transaccion) y devuelve la lista de pares
``(transaccion_id, tipologia)`` que el módulo `inyector.py` persiste.

Convenios:
- El cliente se crea con nombre "Importación IBM AML" y un solo código
  de cuenta por distinguished `From Account`/`To Account`.
- `cuentas.identificador_externo` guarda el código de cuenta IBM.
- `transacciones.canal` se fija en `"importado"`.
- `transacciones.tipo_operacion` toma el valor de `Payment Format`.
- `Is Laundering = 1` → tipologia `"lavado_ibm"`; `= 0` → sin etiqueta.
- El caller (API) debe persistir las etiquetas mediante `inyector.registrar_etiquetas_importadas`.
"""

from __future__ import annotations

import csv
import io
from datetime import datetime
from typing import Any

from sqlalchemy import select

from app.db.modelos import Cliente, Cuenta, Transaccion
from app.simulador.errores import ErrorDeRegla
from app.simulador.inyector import registrar_etiquetas_importadas

# ---------------------------------------------------------------------------
# Configuración esperada de la cabecera IBM AML (subconjunto utilizado)
# ---------------------------------------------------------------------------

COLUMNAS_OBLIGATORIAS = frozenset(
    {
        "Timestamp",
        "From Account",
        "To Account",
        "Amount Paid",
        "Payment Currency",
        "Payment Format",
        "Is Laundering",
    }
)


# ---------------------------------------------------------------------------
# Utilidades internas
# ---------------------------------------------------------------------------

def _parse_timestamp(val: Any) -> datetime:
    """Parsear Timestamp IBM: formato 'YYYY-MM-DD HH:MM:SS'."""
    if isinstance(val, datetime):
        return val
    s = str(val).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M:%S.%f"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    raise ValueError(f"No se pudo parsear la fecha: {s}")


def _normalize_cuenta(codigo: str) -> str:
    """Devolver el código de cuenta limpio (quitar espacios)."""
    return codigo.strip()


# ---------------------------------------------------------------------------
# Motor de importación
# ---------------------------------------------------------------------------

def importar_ibm_aml(
    sesion: Session,
    archivo_csv: io.TextIOBase,
    lote_semilla: int | None = None,
) -> dict:
    """Importar un dataset IBM AML.

    Parámetros
    ----------
    sesion : Session
        Sesión SQLAlchemy activa (ya enlazada a un engine).
    archivo_csv : io.TextIOBase
        Flujo de lectura del archivo CSV (la primera fila debe ser la cabecera).
    lote_semilla : int | None
        Semilla con la que se generará el lote; si es ``None``, se usará
        ``42`` por defecto.

    Retorna
    -------
    dict
        ``{\n            "n_filas": int,\n            "n_etiquetas": int,\n            "lote_id": int,\n            "mensaje": str\n        }``

    Excepciones
    ----------
    ErrorDeRegla
        Si la cabecera del CSV es inválida o hay inconsistencia en los datos.
    """
    # --- Lectura y validación de cabecera ---
    raw = archivo_csv.read()
    archivo_csv.seek(0)  # reset para posible relectura
    reader = csv.DictReader(io.StringIO(raw))
    cabeceras = set(reader.fieldnames or [])
    faltantes = COLUMNAS_OBLIGATORIAS - cabeceras
    if faltantes:
        raise ErrorDeRegla(
            f"CSV IBM AML falta columnas obligatorias: {', '.join(sorted(faltantes))}"
        )

    # --- Contadores ---
    n_filas = 0
    n_etiquetas = 0
    cuentas_por_codigo: dict[str, int] = {}  # codigo -> cuenta_id
    cliente_ibm_id: int | None = None
    transaccion_ids_etiquetados: list[int] = []

    # --- Crear / reusar cliente ---
    if cliente_ibm_id is None:
        existente = sesion.scalar(
            select(Cliente).where(Cliente.nombre_simulado == "Importación IBM AML")
        )
        if not existente:
            from app.db.modelos import Cliente as _Cliente
            cliente_ibm = _Cliente(nombre_simulado="Importación IBM AML")
            sesion.add(cliente_ibm)
            sesion.flush()
            cliente_ibm_id = cliente_ibm.id
        else:
            cliente_ibm_id = existente.id

    # --- Procesar filas ---
    for row in reader:
        n_filas += 1

        # 1. Codes and data
        origen_codigo = _normalize_cuenta(row["From Account"])
        destino_codigo = _normalize_cuenta(row["To Account"])
        moneda = row["Payment Currency"] or "PEN"
        monto = float(row["Amount Paid"]) if row["Amount Paid"] else 0.0
        formato = row["Payment Format"] or "transferencia"
        es_lavado = row["Is Laundering"] is not None and str(row["Is Laundering"]).strip() == "1"
        timestamp = _parse_timestamp(row["Timestamp"])

        # Crear / reusar cuenta origen
        if origen_codigo not in cuentas_por_codigo:
            cuenta_ori = sesion.scalar(
                select(Cuenta).where(
                    Cuenta.cliente_id == cliente_ibm_id,
                    Cuenta.banco == origen_codigo,
                )
            )
            if not cuenta_ori:
                cuenta_ori = Cuenta(
                    cliente_id=cliente_ibm_id,
                    banco=origen_codigo,
                    moneda=moneda,
                    saldo_inicial=0,
                    identificador_externo=origen_codigo,
                )
                sesion.add(cuenta_ori)
                sesion.flush()
            cuentas_por_codigo[origen_codigo] = cuenta_ori.id
        else:
            cuenta_ori_id = cuentas_por_codigo[origen_codigo]

        # Crear / reusar cuenta destino
        if destino_codigo not in cuentas_por_codigo:
            cuenta_dest = sesion.scalar(
                select(Cuenta).where(
                    Cuenta.cliente_id == cliente_ibm_id,
                    Cuenta.banco == destino_codigo,
                )
            )
            if not cuenta_dest:
                cuenta_dest = Cuenta(
                    cliente_id=cliente_ibm_id,
                    banco=destino_codigo,
                    moneda=moneda,
                    saldo_inicial=0,
                    identificador_externo=destino_codigo,
                )
                sesion.add(cuenta_dest)
                sesion.flush()
            cuentas_por_codigo[destino_codigo] = cuenta_dest.id
        else:
            cuenta_dest_id = cuentas_por_codigo[destino_codigo]

        # 2. Transacción
        transaccion = Transaccion(
            fecha_hora=timestamp,
            cuenta_origen_id=cuenta_ori_id,
            cuenta_destino_id=cuenta_dest_id,
            monto=monto,
            moneda=moneda,
            canal="importado",
            tipo_operacion=formato,
            lote_id=0,  # se asignará después; placeholder
            origen_dato="importado",
        )
        sesion.add(transaccion)
        sesion.flush()

        transaccion_id = transaccion.id

        # 3. Etiquetado (solo lavado_ibm para Is Laundering = 1)
        if es_lavado:
            n_etiquetas += 1
            transaccion_ids_etiquetados.append(transaccion_id)

    # 3. Asignar lote_id a todas las transacciones de este import
    # Obtenemos o creamos el lote
    from app.db.modelos import Lote, ModoLote
    lote = sesion.scalar(
        select(Lote).where(Lote.modo == ModoLote.importado.value)
    )
    if lote is None:
        lote = Lote(
            modo=ModoLote.importado.value,
            semilla=lote_semilla if lote_semilla is not None else 42,
            parametros={"origen": "ibm_aml", "filas": n_filas},
            tiene_etiquetas=n_etiquetas > 0,
        )
        sesion.add(lote)
        sesion.flush()

    # Asignar lote_id a las transacciones sin lote asignado
    transacciones_sin_lote = sesion.execute(
        select(Transaccion).where(Transaccion.lote_id == 0)
    ).scalars().all()
    for t in transacciones_sin_lote:
        t.lote_id = lote.id

    # 4. Persistir etiquetas en VerdadReferencia (único_writer: inyector)
    if transaccion_ids_etiquetados:
        registrar_etiquetas_importadas(
            sesion,
            [(tid, "lavado_ibm") for tid in transaccion_ids_etiquetados],
            lote.id,
        )

    return {
        "n_filas": n_filas,
        "n_etiquetas": n_etiquetas,
        "lote_id": lote.id,
        "mensaje": f"Importadas {n_filas} transacciones, {n_etiquetas} etiquetadas como lavado_ibm.",
    }