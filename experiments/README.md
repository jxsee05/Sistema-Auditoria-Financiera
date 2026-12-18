# Experimentos de ablación M0/M1/M2

Este directorio contiene un pipeline experimental independiente del flujo operativo
del prototipo. No modifica la API ni el detector de producción: permite evaluar
nuevas características de forma reproducible antes de integrarlas.

## Variantes

- **M0:** variables base disponibles en cada dataset.
- **M1:** M0 + características de moneda (solo cuando el dataset tiene moneda).
- **M2:** M1 + novedad y frecuencia histórica del par origen-destino, cuando los
  campos de origen y destino están disponibles.
- En PaySim, que no tiene moneda, se comparan M0 y M2. En ULB/Worldline, cuyos
  campos V1–V28 están anonimizados y no hay moneda ni beneficiario, solo M0.

## Protocolo

- 70% inicial para entrenamiento y 30% final para prueba, orden cronológico.
- Isolation Forest, 200 estimadores, contamination=0.05.
- Diez semillas (42–51).
- Las etiquetas nunca se incluyen en las variables ni en el ajuste del modelo.
- Características históricas calculadas secuencialmente: solo observaciones anteriores.
- ROC-AUC, PR-AUC, Precision@K, Recall@K, F1@K y tiempo de ajuste/puntuación.
- Los K incluyen 50, 100, 200, 1% y 5% del conjunto de prueba.

## Ejecución

Coloca los CSV en `data/` (no se versionan) y ejecuta:

```bash
python -m experiments.run_feature_ablation --data-dir data --output-dir reports/ablation
```

Para una primera prueba con memoria limitada:

```bash
python -m experiments.run_feature_ablation --max-rows 250000
```

El límite de filas es opcional. Para resultados definitivos, registra el número de
filas utilizado y ejecuta sin límite si los recursos lo permiten. La lectura con
muestreo limita memoria, pero el muestreo aleatorio puede dejar una distribución
temporal menos representativa; por ello, el manuscrito debe documentar exactamente
el protocolo utilizado.

## Archivos generados

Por dataset se guardan resultados por semilla, resumen media/desviación estándar
y metadatos de configuración. No se incluyen resultados precomputados ni valores
simulados en el repositorio.
