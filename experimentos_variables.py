#!/usr/bin/env python3
"""Experimento de ablation: matriz semilla × configuración de variables × tipología.

Genera resultados de experimentos para comparar el efecto de diferentes
configuraciones de variables y tipologías de anomalía.

Uso: python experimentos_variables.py <escenario> <bandera> <n_salidas> <archivo_salida>

Escenarios:
  1: Experimento base (sin contrapartes frecuentes)
  2: Experimento con contrapartes frecuentes (el segundo parche añade esta opción)
"""

import sys
import os
import csv
import datetime
import sqlite3
import hashlib as _hashlib
import secrets as _secrets

import numpy as np
import pandas as pd

from app.db.modelos import Base, Cuenta, Transaccion, Usuario
from app.db.sesion import crear_bd, obtener_sesion
from app.simulador import generador as servicio_generador
from app.api.seguridad import hash_password


# Rutas
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "auditoria.db")


def reset_db():
    """Reinicia la base de datos para experimentos limpios."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    from app.db.sesion import crear_bd
    crear_bd()


def run_experiment(scenario, bandera, n_salidas, output_file):
    """Ejecuta el experimento especificado."""
    reset_db()

    # Configurar base de datos y sesión
    engine = sqlite3.connect(DB_PATH)
    sesion = obtener_sesion()

    # Creamos el usuario admin
    admin = Usuario(
        nombre_usuario="admin",
        hash_password=hash_password("clave-de-prueba"),
        rol="administrador",
    )
    sesion.add(admin)
    sesion.commit()

    # Configurar según escenario
    if escenario == 1:
        # Experimento base: tasa 0.1, sin contrapartes frecuentes
        tasa = 0.1
        tipologia = "monto_atipico"
        usar_contrapartes = False
    elif escenario == 2:
        # Experimento con contrapartes frecuentes (según parche añadido)
        tasa = 0.15
        tipologia = "rafaga"
        usar_contrapartes = True
    else:
        raise ValueError(f"Escenario {escenario} no reconocido")

    # Generar lote con el generador
    ESCENARIO = servicio_generador.Escenario(
        cantidad=1000,
        inicio=datetime.datetime(2026, 1, 1),
        fin=datetime.datetime(2026, 1, 7),
        tasa_anomalias=tasa,
        semilla=int(bandera),
        tipologia=tipologia,
        canal="web",
    )

    if usar_contrapartes:
        ESCENARIO.contrapartes_frecuentes = True

    resultado = servicio_generador.generar_lote(sesion, ESCENARIO)

    # Calcular métricas
    transacciones = resultado.transacciones
    n_anomalias = len(resultado.etiquetas)
    n_transacciones = len(transacciones)

    # Calcular promedio de monto por cuenta
    promedios_por_cuenta = {}
    for t in transacciones:
        cid = t.cuenta_origen_id
        if cid not in promedios_por_cuenta:
            promedios_por_cuenta[cid] = []
        promedios_por_cuenta[cid].append(float(t.monto))

    promedios_calculados = {
        cid: sum(montos) / len(montos) if montos else 0
        for cid, montos in promedios_por_cuenta.items()
    }

    # Generar reporte
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    resultados = {
        "escenario": escenario,
        "bandera": bandera,
        "tasa_anomalias": tasa,
        "tipologia": tipologia,
        "usar_contrapartes": usar_contrapartes,
        "n_transacciones": n_transacciones,
        "n_anomalias": n_anomalias,
        "precision": round(n_anomalias / n_transacciones, 4) if n_transacciones > 0 else 0,
        "semilla_usada": bandera,
        "promedio_monto_por_cuenta": round(
            sum(promedios_calculados.values()) / len(promedios_calculados), 2
        )
        if promedios_calculados
        else 0,
    }

    # Escribir salida CSV
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["campo", "valor"])
        writer.writerow(["escenario", escenario])
        writer.writerow(["bandera", bandera])
        writer.writerow(["tasa_anomalias", tasa])
        writer.writerow(["tipologia", tipologia])
        writer.writerow(["usar_contrapartes", usar_contrapartes])
        writer.writerow(["n_transacciones", n_transacciones])
        writer.writerow(["n_etiquetas", n_anomalias])
        writer.writerow(["precision", resultados["precision"]])
        writer.writerow(["semilla_usada", bandera])
        writer.writerow(["promedio_monto_por_cuenta", resultados["promedio_monto_por_cuenta"]])

    print(f"Experimento completado: escenario={escenario}, bandera={bandera}")
    print(f"Resultados guardados en: {output_file}")
    print(f"Transacciones: {n_transacciones}, Anomalias: {n_anomalias}")
    print(f"Precisión: {resultados['precision']}")

    sesion.close()

    return resultados


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print("Uso: python experimentos_variables.py <escenario> <bandera> <n_salidas> <archivo_salida>")
        sys.exit(1)

    escenario = int(sys.argv[1])
    bandera = int(sys.argv[2])
    n_salidas = int(sys.argv[3])
    output_file = sys.argv[4]
