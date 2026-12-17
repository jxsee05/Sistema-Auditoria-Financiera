# Sistema de Detección de Anomalías en Transacciones Financieras para el Apoyo a la Auditoría Digital Bancaria

## Descripción del proyecto

Este proyecto tiene como objetivo desarrollar un prototipo funcional de un sistema de detección de anomalías en transacciones financieras que sirva como herramienta de apoyo para la auditoría digital bancaria.

La solución busca facilitar la identificación y priorización de operaciones potencialmente sospechosas mediante técnicas de análisis de datos y aprendizaje automático (*Machine Learning*). Asimismo, contará con una interfaz gráfica que permitirá cargar datasets, ejecutar los modelos de detección, visualizar resultados y consultar las transacciones que requieran una revisión adicional.

El proyecto forma parte del desarrollo de una tesis de Ingeniería de Software y tiene un enfoque aplicado, orientado a evaluar el desempeño técnico de los modelos y su utilidad potencial en los procesos de auditoría digital.

> **Nota:** El sistema es un prototipo académico de apoyo a la auditoría. Las alertas generadas representan operaciones que requieren análisis adicional y no constituyen, por sí solas, una confirmación de fraude o lavado de activos.

## Objetivos

### Objetivo general

Desarrollar y evaluar un prototipo de detección de anomalías en transacciones financieras para apoyar la identificación y priorización de operaciones potencialmente sospechosas en procesos de auditoría digital bancaria.

### Objetivos específicos

- Identificar y preparar datasets de transacciones financieras adecuados para el desarrollo y evaluación del prototipo.
- Implementar procesos de validación, limpieza y transformación de datos.
- Aplicar y comparar algoritmos de aprendizaje automático para detectar transacciones anómalas.
- Desarrollar una interfaz gráfica para la carga de datos, ejecución de modelos, visualización de alertas y consulta de resultados.
- Evaluar el desempeño de los modelos mediante métricas técnicas y analizar indicadores operativos relacionados con el procesamiento y la revisión de transacciones.
- Documentar las limitaciones del prototipo y las oportunidades de mejora.

## Datasets utilizados

El proyecto contempla el uso de tres conjuntos de datos públicos disponibles en Kaggle. Cada dataset será analizado y evaluado de forma independiente, teniendo en cuenta sus características, variables, etiquetas y objetivos.

| Dataset | Descripción | Aplicación en el proyecto |
|---|---|---|
| IBM Transactions for AML | Datos de transacciones orientados al análisis de patrones relacionados con el lavado de activos. | Exploración de patrones transaccionales y detección de operaciones potencialmente sospechosas. |
| Credit Card Fraud Detection (ULB/Worldline) | Transacciones con tarjeta de crédito etiquetadas como legítimas o fraudulentas. | Entrenamiento y evaluación de modelos supervisados, cuando las etiquetas estén disponibles. |
| PaySim | Dataset sintético de transacciones financieras de dinero móvil. | Evaluación de la detección de operaciones sospechosas en un escenario de transacciones de dinero móvil. |

### Fuentes de datos

- **IBM Transactions for AML:** 
- **Credit Card Fraud Detection:** 
- **PaySim:** 

Los datos deberán descargarse desde sus fuentes correspondientes y almacenarse localmente. Los archivos originales no se incorporarán al repositorio salvo que sus licencias y condiciones de uso lo permitan.

**Importante:** los datasets no necesariamente comparten las mismas variables ni las mismas definiciones de fraude o anomalía. Por ello, cada conjunto de datos tendrá su propio proceso de preparación y evaluación.

## Tecnologías

Las siguientes tecnologías están previstas para el desarrollo del prototipo:

| Tecnología | Uso previsto |
|---|---|
| Python | Lenguaje principal de programación. |
| Streamlit | Desarrollo de la interfaz web interactiva. |
| Pandas | Manipulación y preparación de datos tabulares. |
| NumPy | Operaciones numéricas. |
| Scikit-learn | Entrenamiento, validación y evaluación de modelos de aprendizaje automático. |
| Plotly | Visualización interactiva de datos y resultados. |
| Matplotlib / Seaborn | Gráficos para análisis exploratorio y evaluación. |
| Joblib | Persistencia y carga de modelos entrenados. |
| Git y GitHub | Control de versiones y gestión del código fuente. |

Las dependencias definitivas se especificarán en el archivo `requirements.txt`.

## Modelos de aprendizaje automático

Se contempla evaluar los siguientes algoritmos, según las características y las etiquetas disponibles en cada dataset:

- **Random Forest:** modelo supervisado para clasificación de transacciones.
- **Regresión logística:** modelo de referencia para clasificación supervisada.
- **Isolation Forest:** algoritmo no supervisado para identificar observaciones atípicas.

La selección del modelo final se realizará a partir de los resultados de validación, las métricas obtenidas y los requisitos del sistema. No se presupone de antemano que un algoritmo será superior a los demás.

En los modelos supervisados, las etiquetas de referencia se utilizarán para entrenar y evaluar el sistema, evitando incorporarlas como variables predictoras. Para los métodos no supervisados, se analizarán las puntuaciones de anomalía y, cuando existan etiquetas, se contrastarán los resultados con ellas.

## Funcionalidades previstas

El prototipo contempla los siguientes módulos:

1. **Carga de datos:** selección y carga de archivos CSV o Excel compatibles.
2. **Validación y preparación:** comprobación de columnas, tipos de datos, valores faltantes y consistencia de la información.
3. **Análisis exploratorio:** visualización de distribuciones, características transaccionales y calidad de los datos.
4. **Detección de anomalías:** ejecución del modelo seleccionado sobre las transacciones.
5. **Generación de alertas:** identificación y priorización de operaciones para revisión.
6. **Panel de resultados:** presentación de indicadores, gráficos y tablas de transacciones detectadas.
7. **Evaluación de modelos:** comparación de métricas técnicas cuando se disponga de etiquetas de referencia.
8. **Exportación de resultados:** descarga de las alertas y resultados del análisis en formatos compatibles.

Estas funcionalidades se implementarán progresivamente y se actualizarán conforme avance el desarrollo.

## Métricas de evaluación

La evaluación técnica podrá incluir las siguientes métricas:

| Métrica | Propósito |
|---|---|
| Precision | Medir qué proporción de las operaciones señaladas como positivas corresponde a positivos de referencia. |
| Recall | Medir qué proporción de los positivos de referencia fue identificada por el modelo. |
| F1-score | Combinar precision y recall en una única medida. |
| False Positive Rate (FPR) | Medir la proporción de negativos de referencia clasificados incorrectamente como positivos. |
| ROC-AUC | Evaluar la capacidad de discriminación del modelo a través de distintos umbrales, cuando corresponda. |
| Tiempo de procesamiento | Medir el tiempo requerido para procesar las transacciones. |

Adicionalmente, se estudiarán indicadores operativos como el número de operaciones señaladas, su distribución por nivel de riesgo y la posible reducción del esfuerzo de revisión manual. Esta última deberá calcularse mediante una comparación con una línea base definida y tareas de revisión equivalentes.

Las métricas, los resultados experimentales y el modelo seleccionado se documentarán una vez completadas las pruebas. No se anticipan resultados ni se garantiza un nivel de desempeño antes de la evaluación.

## Arquitectura propuesta

El flujo general del sistema será el siguiente:

```text
                 +------------------------+
                 |      Usuario / Auditor |
                 +------------+-----------+
                              |
                              v
                 +------------------------+
                 |   Interfaz Streamlit   |
                 +------------+-----------+
                              |
                              v
                 +------------------------+
                 | Carga y validación     |
                 | de transacciones       |
                 +------------+-----------+
                              |
                              v
                 +------------------------+
                 | Preprocesamiento       |
                 | y transformación       |
                 +------------+-----------+
                              |
                              v
                 +------------------------+
                 | Motor de detección     |
                 | de anomalías           |
                 +------------+-----------+
                              |
                              v
                 +------------------------+
                 | Alertas y evaluación   |
                 +------------+-----------+
                              |
                              v
                 +------------------------+
                 | Dashboard y exportación|
                 +------------------------+
```

## Estructura del repositorio

```text
Sistema-Auditoria-Financiera/
├── app/                            # ← estructura del sistema
│   ├── api/                        # FastAPI: main.py, esquemas.py y routers
│   ├── simulador/                  # generador, inyector de anomalías, constantes
│   ├── detector/                   # variables, modelo (Isolation Forest), explicación
│   ├── auditoria/                  # revisión de alertas y dashboard
│   ├── db/                         # modelos SQLAlchemy, sesión, esquema
│   ├── evaluacion/                 # métricas, líneas base e indicadores (RF-14, RF-15)
│   └── ui/                         # aplicación Streamlit (Inicio.py + app_pages/)
├── app.py                          # Interfaz Streamlit prototipo (referencia)
├── requirements.txt                # Dependencias del proyecto
├── README.md
├── .gitignore                      # Excluye datasets, modelos, .env y bd locales
├── data/
│   ├── README.md                   # Diccionario de datos
│   ├── enlaces_data.txt            # Enlaces de descarga (Google Drive)
│   └── creditcard.csv              # ← no se versiona (151 MB)
├── notebooks/
│   └── 01_exploracion_creditcard.ipynb   # Análisis exploratorio ejecutable
├── src/                            # ← prototipo (se migrará a app/ en S2/S3)
│   ├── data_processing.py          # Carga, validación y preparación
│   ├── anomaly_detection.py        # Isolation Forest / Random Forest / Log. Regression
│   ├── alerts.py                   # Puntuación y priorización de alertas
│   ├── evaluation.py               # Métricas técnicas y tiempos
│   └── visualization.py            # Gráficos del dashboard (Plotly)
├── tests/
│   ├── test_pipeline.py            # Pruebas unitarias del pipeline (pytest)
│   └── test_visualization.py       # Pruebas de visualización
├── models/                         # Modelos entrenados (.joblib, fuera de Git)
├── reports/                        # Resultados experimentales
├── screenshots/                    # Capturas para la tesis
└── docs/                           # Requisitos, AGENTS.md, avance y lineamientos
```

## Instalación y ejecución

### Requisitos previos

- Python 3.11 o una versión compatible con las dependencias del proyecto.
- Git.
- Visual Studio Code u otro editor de código.
- Los datasets descargados localmente desde sus fuentes autorizadas.

### 1. Clonar el repositorio

```bash
git clone <URL_DEL_REPOSITORIO>
cd sistema-auditoria-anomalias
```

Reemplaza `<URL_DEL_REPOSITORIO>` por la dirección real de tu repositorio de GitHub.

### 2. Crear un entorno virtual

En Windows, desde PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

En Linux o macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar las dependencias

Cuando el archivo `requirements.txt` esté configurado:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Ejecutar el sistema

**API FastAPI (requerida por la interfaz):**

```bash
uvicorn app.api.main:app --reload
# Verificación: abrir http://127.0.0.1:8000/health
```

**Interfaz Streamlit (consume la API; URL base configurable con `API_URL`):**

```bash
streamlit run app/ui/Inicio.py
```

**Pruebas:**

```bash
pytest
```

**Docker (RNF-07):**

```bash
docker compose up
```

Streamlit mostrará la dirección local para abrir la aplicación en el navegador.

## Seguridad y uso responsable de los datos

- Utilizar datasets públicos o sintéticos conforme a sus licencias y condiciones de uso.
- No subir al repositorio información bancaria confidencial, datos personales ni credenciales.
- Mantener los datasets originales fuera del control de versiones, salvo autorización expresa.
- No asumir que una operación detectada es necesariamente fraudulenta.
- Documentar las limitaciones de los datos y de los modelos utilizados.
- Considerar la revisión humana antes de tomar decisiones basadas en las alertas.
- Evitar presentar resultados experimentales como evidencia de efectividad operativa real sin pruebas que los respalden.

## Estado del proyecto

**Estado actual:** prototipo funcional en desarrollo (fase de experimentación).

Las etapas previstas son:

- [x] Definición de requisitos y alcance del prototipo.
- [x] Implementación de los módulos de preparación, detección, alertas y evaluación.
- [x] Desarrollo de la interfaz web con Streamlit (`app.py`).
- [x] Implementación del panel de alertas y visualizaciones.
- [x] Pruebas unitarias del pipeline (`tests/`, 10 casos con `pytest`).
- [x] Notebook de exploración del dataset Credit Card Fraud (`notebooks/`).
- [x] **Sprint S0 (16/12/2026):** estructura `app/`, modelo de datos de 8 tablas, API `/health`, `docker-compose.yml` y documentación en `docs/`.
- [x] **Sprint S1 (16/12/2026):** simulador básico RF-01 a RF-05 — clientes/cuentas, transacción manual, lotes con semilla, inyección de anomalías y histórico de solo agregación (52 pruebas).
- [x] **Sprint S2 (17/12/2026):** detector integrado con la BD — RF-07 y RF-08: ejecución por lote/rango con parámetros registradas, riesgo 0–100 y top-k de alertas ordenadas (64 pruebas).
- [x] **Sprint S3 (17/12/2026):** RF-09 a RF-12 — explicación de alertas (valor/valor típico/desviación), consulta de ejecuciones, revisión del auditor (append-only con tiempo) y dashboard; interfaz Streamlit migrada a `app/ui/` (84 pruebas).
- [x] **Sprint S4 (17/12/2026):** RF-04 (las 7 tipologías del §8 con parámetros configurables y casos parecidos en lo normal), RF-14 (métricas vs dos líneas base con igual k, recall por tipología) y RF-15 (esfuerzo equivalente, tiempo sin datos); variable de velocidad y `version_modelo` 1.1 (127 pruebas).
- [x] **Sprint S5 (17/12/2026):** RF-06 (importación IBM AML, validación externa), RF-13 (exportación CSV de alertas), RF-16 (roles y login); documentación de la tesis.
- [ ] Inspección y preparación de los tres datasets (1 de 3 descargado).
- [ ] Entrenamiento y comparación de los tres modelos sobre cada dataset.
- [ ] Evaluación técnica y operativa (incluye línea base de revisión manual).
- [ ] Pruebas funcionales y documentación de resultados.
- [ ] Preparación de la demostración del prototipo.

Las casillas se actualizan conforme se completa cada etapa.

### Resultados preliminares (dataset Credit Card Fraud)

| Indicador | Valor |
|---|---|
| Registros procesados | 283 726 (284 807 − 1 081 duplicados) |
| Modelo | Isolation Forest (no supervisado) |
| ROC-AUC | 0,9488 |
| Recall (fraudes detectados) | 84,35 % |
| Precision | 2,91 % |
| FPR | 4,86 % |
| Tiempo total | ~7,6 s |

> Estos valores corresponden a una **primera ejecución de referencia** con
> `contamination = 0,05`. La comparación definitiva entre modelos y la
> evaluación operativa aún no se han completado; no constituyen el resultado
> final de la tesis.

## Autor

**Jose Limachi Sarmiento**

Proyecto académico de tesis para la carrera de Ingeniería de Software.

**Línea de investigación:** análisis de datos, aprendizaje automático y sistemas de apoyo a la auditoría digital.

## Licencia

La licencia del código fuente se definirá posteriormente. El uso y la redistribución de cada dataset se regirán por las condiciones establecidas por su respectivo proveedor.

Hasta definir la licencia del proyecto y verificar las condiciones de los datos, no se debe asumir que todo el contenido del repositorio puede redistribuirse libremente.

**Recomendaciones**
1. No subas los datasets directamente a GitHub sin comprobar sus licencias y tamaño. Los archivos pueden ser muy grandes, especialmente IBM AML y PaySim.
2. Añade un .gitignore para excluir .venv/, archivos de datos, credenciales, cachés y modelos generados que no necesites versionar.
3. Cuando la aplicación esté funcionando, agrega capturas de pantalla del dashboard y de la tabla de alertas.
4. Actualiza las secciones de instalación y estado del proyecto según el código real, para que tu profesor pueda clonar y ejecutar el repositorio sin pasos faltantes.
---

*Este proyecto tiene fines académicos y de investigación. Su objetivo es explorar el uso de técnicas de aprendizaje automático como apoyo a la auditoría digital bancaria, no reemplazar el juicio profesional del auditor ni los procedimientos formales de investigación.*
