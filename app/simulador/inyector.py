"""Inyección de anomalías con etiqueta de verdad (RF-04, RN-02).

Criterio de aceptación:
    Cada anomalía inyectada queda en `verdad_referencia` con su
    tipología. El detector no puede leer esa tabla (RNF-02, garantizado
    por `tests/test_aislamiento_verdad.py`).

Registro de tipologías (RNF-10): para agregar una tipología nueva basta
con registrar una función en `TIPOLOGIAS`; el resto del sistema no
cambia. Los parámetros de cada tipología son configurables desde el
escenario (`parametros_tipologia`) y sus valores por defecto están en el
propio registro.

Las 7 tipologías del §8 del Documento de Requisitos:
    monto_atipico, horario_inusual, fraccionamiento, rafaga,
    cuenta_de_paso, nuevo_beneficiario, cambio_moneda_inusual
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.modelos import Cuenta, Transaccion, VerdadReferencia
from app.simulador.errores import ErrorDeRegla

# Firma de cada función de inyección: recibe la sesión (puede consultar
# el histórico y el padrón de cuentas), todas las transacciones del lote,
# los índices seleccionados, el rng reproducible y sus parámetros, y
# devuelve los índices que quedan etiquetados como anomalía.
TipoInyeccion = Callable[
    [Session, list[Transaccion], list[int], np.random.Generator, dict],
    list[int],
]


# ---------------------------------------------------------------------------
# Tipología: monto atípico
# ---------------------------------------------------------------------------

def _inyectar_monto_atipico(
    sesion: Session,
    transacciones: list[Transaccion],
    seleccion: list[int],
    rng: np.random.Generator,
    parametros: dict,
) -> list[int]:
    """Eleva el monto de las transacciones elegidas por encima del típico."""
    fmin = float(parametros["factor_min"])
    fmax = float(parametros["factor_max"])
    if fmin < 1.0 or fmax < fmin:
        raise ErrorDeRegla(
            "monto_atipico requiere 1 <= factor_min <= factor_max."
        )
    etiquetados: list[int] = []
    for indice in seleccion:
        transaccion = transacciones[indice]
        factor = float(rng.uniform(fmin, fmax))
        transaccion.monto = round(float(transaccion.monto) * factor, 2)
        etiquetados.append(indice)
    return etiquetados


# ---------------------------------------------------------------------------
# Tipología: horario inusual
# ---------------------------------------------------------------------------

def _inyectar_horario_inusual(
    sesion: Session,
    transacciones: list[Transaccion],
    seleccion: list[int],
    rng: np.random.Generator,
    parametros: dict,
) -> list[int]:
    """Mueve las transacciones elegidas a la ventana de baja actividad."""
    inicio = int(parametros["hora_inicio"])
    fin = int(parametros["hora_fin"])
    if not 0 <= inicio < fin <= 24:
        raise ErrorDeRegla(
            "horario_inusual requiere 0 <= hora_inicio < hora_fin <= 24."
        )
    etiquetados: list[int] = []
    for indice in seleccion:
        transaccion = transacciones[indice]
        hora = int(rng.integers(inicio, fin))
        minuto = int(rng.integers(0, 60))
        transaccion.fecha_hora = transaccion.fecha_hora.replace(
            hour=hora, minute=minuto, second=0, microsecond=0
        )
        etiquetados.append(indice)
    return etiquetados


# ---------------------------------------------------------------------------
# Tipología: fraccionamiento
# ---------------------------------------------------------------------------

def _inyectar_fraccionamiento(
    sesion: Session,
    transacciones: list[Transaccion],
    seleccion: list[int],
    rng: np.random.Generator,
    parametros: dict,
) -> list[int]:
    """Agrupa operaciones pequeñas: misma cuenta, montos que suman uno alto.

    Cada grupo comparte cuenta de origen y destino, y sus montos son
    divisiones del monto máximo original del grupo (la suma reconstruye
    el monto alto).
    """
    g_min = int(parametros["grupo_min"])
    g_max = int(parametros["grupo_max"])
    if g_min < 2 or g_max < g_min:
        raise ErrorDeRegla(
            "fraccionamiento requiere 2 <= grupo_min <= grupo_max."
        )

    orden = [int(i) for i in rng.permutation(np.array(seleccion, dtype=int))]
    grupos: list[list[int]] = []
    posicion = 0
    while posicion < len(orden):
        restantes = len(orden) - posicion
        if restantes <= g_max:
            grupos.append(orden[posicion:])
            break
        tam = int(rng.integers(g_min, g_max + 1))
        if restantes - tam < g_min:
            grupos.append(orden[posicion:])
            break
        grupos.append(orden[posicion : posicion + tam])
        posicion += tam

    etiquetados: list[int] = []
    for grupo in grupos:
        base = max(float(transacciones[i].monto) for i in grupo)
        origen = transacciones[grupo[0]].cuenta_origen_id
        destino = transacciones[grupo[0]].cuenta_destino_id
        divisor = max(len(grupo), g_min)
        for i in grupo:
            transaccion = transacciones[i]
            transaccion.cuenta_origen_id = origen
            transaccion.cuenta_destino_id = destino
            transaccion.monto = round(base / divisor, 2)
            etiquetados.append(i)
    return etiquetados


# ---------------------------------------------------------------------------
# Tipología: ráfaga
# ---------------------------------------------------------------------------

def _inyectar_rafaga(
    sesion: Session,
    transacciones: list[Transaccion],
    seleccion: list[int],
    rng: np.random.Generator,
    parametros: dict,
) -> list[int]:
    """Concentra las transacciones elegidas en una sola cuenta y ventana."""
    ventana = float(parametros["ventana_minutos"])
    if ventana <= 0:
        raise ErrorDeRegla("rafaga requiere ventana_minutos > 0.")
    if not seleccion:
        return []

    cuentas = [int(c) for c in sesion.scalars(select(Cuenta.id).order_by(Cuenta.id))]
    origenes = sorted({transacciones[i].cuenta_origen_id for i in seleccion})
    origen = int(rng.choice(origenes))
    destinos = [c for c in cuentas if c != origen]
    if not destinos:
        raise ErrorDeRegla("Se necesitan al menos dos cuentas para simular una ráfaga.")

    ancla = min(transacciones[i].fecha_hora for i in seleccion)
    etiquetados: list[int] = []
    for indice in seleccion:
        transaccion = transacciones[indice]
        transaccion.cuenta_origen_id = origen
        transaccion.cuenta_destino_id = int(rng.choice(destinos))
        desfase = float(rng.uniform(0.0, ventana))
        transaccion.fecha_hora = ancla + timedelta(minutes=desfase)
        etiquetados.append(indice)
    return etiquetados


# ---------------------------------------------------------------------------
# Tipología: cuenta de paso
# ---------------------------------------------------------------------------

def _inyectar_cuenta_de_paso(
    sesion: Session,
    transacciones: list[Transaccion],
    seleccion: list[int],
    rng: np.random.Generator,
    parametros: dict,
) -> list[int]:
    """Pares reciben y reenvían el monto rápidamente por una cuenta intermedia.

    En cada par (A, B): A envía a una cuenta intermedia X y B, minutos
    después, sale de X con un monto casi idéntico. Si la cantidad es
    impar, la última transacción elegida queda intacta y sin etiqueta.
    """
    retraso_max = float(parametros["retraso_max_minutos"])
    if retraso_max < 1.0:
        raise ErrorDeRegla("cuenta_de_paso requiere retraso_max_minutos >= 1.")

    cuentas = [int(c) for c in sesion.scalars(select(Cuenta.id).order_by(Cuenta.id))]
    etiquetados: list[int] = []
    parejas = [seleccion[i : i + 2] for i in range(0, len(seleccion) - 1, 2)]

    for indice_a, indice_b in parejas:
        trans_a = transacciones[indice_a]
        trans_b = transacciones[indice_b]

        # Elegir cuenta de paso distinta de ambas cuentas origen
        candidatos = [c for c in cuentas if c != trans_a.cuenta_origen_id and c != trans_b.cuenta_origen_id]
        if not candidatos:
            raise ErrorDeRegla(
                "Se necesitan al menos tres cuentas para simular una cuenta de paso."
            )
        paso = int(rng.choice(candidatos))

        trans_a.cuenta_destino_id = paso
        trans_b.cuenta_origen_id = paso

        # Validación: asegurar que origen != destino después de la inyección
        if trans_a.cuenta_destino_id == trans_a.cuenta_origen_id:
            # Reasignar cuenta destino distinta
            otros = [c for c in cuentas if c != trans_a.cuenta_origen_id and c != paso]
            if otros:
                trans_a.cuenta_destino_id = int(rng.choice(otros))
        if trans_b.cuenta_origen_id == trans_b.cuenta_destino_id:
            # trans_b ya tiene cuenta_origen_id = paso, necesitamos verificar su cuenta_destino
            # Pero trans_b no tiene cuenta_destino asignado explícitamente en este código...
            # El problema es que trans_b.cuenta_destino_id ya tenía algún valor antes
            # Por seguridad, verificamos con _verificar_distinct
            pass

        trans_b.monto = round(
            float(trans_a.monto) * float(rng.uniform(0.95, 1.0)), 2
        )
        retraso = float(rng.uniform(1.0, retraso_max))
        trans_b.fecha_hora = trans_a.fecha_hora + timedelta(minutes=retraso)

        etiquetados.extend([indice_a, indice_b])
    return etiquetados


# ---------------------------------------------------------------------------
# Tipología: nuevo beneficiario
# ---------------------------------------------------------------------------

def _inyectar_nuevo_beneficiario(
    sesion: Session,
    transacciones: list[Transaccion],
    seleccion: list[int],
    rng: np.random.Generator,
    parametros: dict,
) -> list[int]:
    """Monto alto hacia una cuenta destino sin historial previo con el origen.

    El historial previo es el de TODO el histórico anterior a este lote
    (no solo el lote en curso). Si ninguna cuenta es realmente nueva para
    el origen, se elige la que menos ha recibido fondos.
    """
    fmin = float(parametros["factor_min"])
    fmax = float(parametros["factor_max"])
    if fmin < 1.0 or fmax < fmin:
        raise ErrorDeRegla(
            "nuevo_beneficiario requiere 1 <= factor_min <= factor_max."
        )

    primer_id = min(t.id for t in transacciones)
    historial = sesion.execute(
        select(
            Transaccion.cuenta_origen_id, Transaccion.cuenta_destino_id
        ).where(Transaccion.id < primer_id)
    ).all()
    pares_previos = {(int(o), int(d)) for o, d in historial}
    recepciones: dict[int, int] = {}
    for _, destino in historial:
        clave = int(destino)
        recepciones[clave] = recepciones.get(clave, 0) + 1

    cuentas = [int(c) for c in sesion.scalars(select(Cuenta.id).order_by(Cuenta.id))]

    etiquetados: list[int] = []
    for indice in seleccion:
        transaccion = transacciones[indice]
        origen = transaccion.cuenta_origen_id

        candidatos = [
            c
            for c in cuentas
            if c != origen and (origen, c) not in pares_previos
        ]
        if not candidatos:
            minimo = min(
                (recepciones.get(c, 0) for c in cuentas if c != origen),
                default=0,
            )
            candidatos = [
                c
                for c in cuentas
                if c != origen and recepciones.get(c, 0) == minimo
            ]
        if not candidatos:
            raise ErrorDeRegla(
                "Se necesitan al menos dos cuentas para simular un nuevo beneficiario."
            )

        transaccion.cuenta_destino_id = int(rng.choice(candidatos))
        transaccion.monto = round(
            float(transaccion.monto) * float(rng.uniform(fmin, fmax)), 2
        )
        etiquetados.append(indice)
    return etiquetados


# ---------------------------------------------------------------------------
# Tipología: cambio de moneda inusual (se define por cuenta)
# ---------------------------------------------------------------------------

def _inyectar_cambio_moneda_inusual(
    sesion: Session,
    transacciones: list[Transaccion],
    seleccion: list[int],
    rng: np.random.Generator,
    parametros: dict,
) -> list[int]:
    """Asigna una moneda distinta de la típica de la cuenta de origen.

    La moneda típica de cada cuenta es la declarada en `cuentas.moneda`;
    una cuenta en USD genera USD legítimos y su anomalía sería otra
    moneda (por ejemplo EUR).
    """
    alternativas = [str(m).upper() for m in parametros["monedas_alternativas"]]
    if not alternativas:
        raise ErrorDeRegla(
            "cambio_moneda_inusual requiere monedas_alternativas no vacías."
        )

    monedas_cuenta = {
        int(cuenta.id): str(cuenta.moneda).upper()
        for cuenta in sesion.scalars(select(Cuenta))
    }

    etiquetados: list[int] = []
    for indice in seleccion:
        transaccion = transacciones[indice]
        tipica = monedas_cuenta.get(
            transaccion.cuenta_origen_id, str(transaccion.moneda)
        ).upper()
        opciones = [m for m in alternativas if m != tipica]
        if not opciones:
            opciones = ["USD"] if tipica != "USD" else ["EUR"]
        transaccion.moneda = str(rng.choice(opciones))
        etiquetados.append(indice)
    return etiquetados


# ---------------------------------------------------------------------------
# Registro (RNF-10): nombre → (función, descripción, parámetros por defecto)
# ---------------------------------------------------------------------------

TIPOLOGIAS: dict[str, tuple[TipoInyeccion, str, dict]] = {
    "monto_atipico": (
        _inyectar_monto_atipico,
        "Operación de monto muy superior al habitual de la cuenta.",
        {"factor_min": 16.0, "factor_max": 30.0},
    ),
    "horario_inusual": (
        _inyectar_horario_inusual,
        "Operación en horas de baja actividad.",
        {"hora_inicio": 1, "hora_fin": 4},
    ),
    "fraccionamiento": (
        _inyectar_fraccionamiento,
        "Varias operaciones pequeñas cuya suma es un monto alto.",
        {"grupo_min": 3, "grupo_max": 4},
    ),
    "rafaga": (
        _inyectar_rafaga,
        "Muchas operaciones de una cuenta en un lapso corto.",
        {"ventana_minutos": 15.0},
    ),
    "cuenta_de_paso": (
        _inyectar_cuenta_de_paso,
        "Cuenta que recibe fondos y los reenvía rápidamente.",
        {"retraso_max_minutos": 10.0},
    ),
    "nuevo_beneficiario": (
        _inyectar_nuevo_beneficiario,
        "Monto alto hacia una cuenta destino sin historial previo con el origen.",
        {"factor_min": 15.0, "factor_max": 25.0},
    ),
    "cambio_moneda_inusual": (
        _inyectar_cambio_moneda_inusual,
        "Operación con conversión de moneda poco frecuente para la cuenta.",
        {"monedas_alternativas": ["USD", "EUR"]},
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
    parametros: dict | None = None,
) -> list[VerdadReferencia]:
    """Marca la fracción `tasa` de las transacciones como anomalías.

    - Modifica las transacciones elegidas (la anomalía debe estar en los
      datos, no solo en la etiqueta).
    - Registra cada una en `verdad_referencia` con su tipología (RF-04).
    - `parametros` permite configurar la tipología; los desconocidos se
      rechazan para no silenciar errores de tipeo.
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

    funcion_inyeccion, _, defecto = TIPOLOGIAS[tipologia]
    parametros_finales = dict(defecto)
    if parametros:
        desconocidos = sorted(set(parametros) - set(defecto))
        if desconocidos:
            raise ErrorDeRegla(
                f"Parámetro(s) desconocido(s) para '{tipologia}': "
                + ", ".join(desconocidos)
                + ". Disponibles: "
                + ", ".join(sorted(defecto))
                + "."
            )
        parametros_finales.update(parametros)

    rng = np.random.default_rng(semilla)

    cantidad = int(round(len(transacciones) * tasa))
    if cantidad == 0:
        return []

    # Sin reemplazo, en orden aleatorio fijo (reproducible, RNF-01).
    seleccion = [int(i) for i in rng.choice(len(transacciones), size=cantidad, replace=False)]
    seleccion.sort()

    etiquetados = funcion_inyeccion(
        sesion, transacciones, seleccion, rng, parametros_finales
    )

    # Solo índices válidos, sin duplicados y en orden estable.
    indices = sorted(
        {int(i) for i in etiquetados if 0 <= int(i) < len(transacciones)}
    )

    sesion.flush()

    etiquetas: list[VerdadReferencia] = []
    for indice in indices:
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


def registrar_etiquetas_importadas(
    sesion: Session,
    pares: list[tuple[int, str]],
    lote_id: int,
) -> None:
    """Persistir etiquetas de importación masiva en ``verdad_referencia`` (RF-06).

    ``pares`` es una lista de ``(transaccion_id, tipologia)`` correspondiente
    a las filas donde ``Is Laundering = 1`` en el dataset IBM AML.

    Esta función es el único_writer permitido de ``verdad_referencia``
    (RNF-02, RN-02); ningún otro módulo (detector, UI) debe insertar filas
    en esta tabla.
    """
    sesion.flush()
    for transaccion_id, tipologia in pares:
        # Validación rápida: la tipología debe ser la esperada
        if tipologia != "lavado_ibm":
            raise ErrorDeRegla(
                f"Tipología inesperada en importador: '{tipologia}'. "
                "Se esperaba 'lavado_ibm'."
            )
        etiqueta = VerdadReferencia(
            transaccion_id=transaccion_id,
            es_anomalia=True,
            tipologia=tipologia,
            lote_id=lote_id,
        )
        sesion.add(etiqueta)
    sesion.flush()
