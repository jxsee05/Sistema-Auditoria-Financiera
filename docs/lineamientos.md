Mi recomendación es que empieces construyendo un prototipo funcional pequeño, pero completo, que permita cargar transacciones financieras, detectar operaciones anómalas, generar alertas y mostrar los resultados en un dashboard para auditoría digital.

Tu tema ya tiene una dirección clara. No necesitas comenzar desde cero ni desarrollar un sistema bancario completo. Necesitas convertir tu propuesta de investigación en una aplicación que puedas demostrar a tu profesor y, posteriormente, evaluar con experimentos reproducibles.

**1\. ¿Qué prototipo debes construir para tu tesis?**

Tu título registrado es Sistema de detección de anomalías en transacciones financieras para el apoyo a la auditoría digital en una entidad bancaria.

En tu avance ya has definido los cuatro componentes centrales del sistema:

- Módulo de carga y preprocesamiento de datos.
- Módulo de detección de anomalías.
- Módulo de generación de alertas.
- Dashboard para visualizar los resultados.

También has planteado evaluar el prototipo con datos transaccionales anonimizados, mediante métricas como precisión, recall, F1-score, tasa de falsos positivos y tiempo de procesamiento, además de indicadores operativos del auditor. Por eso, el prototipo debe permitir tanto demostrar el funcionamiento del sistema como medir sus resultados.

**Así debería verse la solución que vas a desarrollar**

1\. Carga de transacciones

CSV o Excel · Validación de columnas y registros

2\. Preprocesamiento

Limpieza · Datos faltantes · Transformación · Variables de análisis

3\. Motor de detección de anomalías

Isolation Forest

Detección no supervisada

Random Forest

Clasificación supervisada, si hay etiquetas

Comparación experimental; el modelo definitivo se elige según los datos y los resultados.

4\. Alertas y priorización

Puntaje de anomalía · Nivel de riesgo · Motivos de la alerta

5\. Dashboard para el auditor

Indicadores · Transacciones sospechosas · Filtros · Exportación de resultados

Este flujo es una propuesta de arquitectura inicial para tu tesis, no una implementación que ya exista. Más adelante podrás ajustar los modelos, las variables y las tecnologías según los datos disponibles.

La idea central es que tu profesor pueda cargar un archivo, ejecutar el análisis, consultar las transacciones detectadas y entender por qué el sistema las marcó como atípicas.

**2\. Tecnologías que te recomiendo utilizar**

Para tu caso elegiría un stack basado en Python, porque tu tesis combina aprendizaje automático, tratamiento de datos, desarrollo de software y evaluación experimental. Además, podrás mantener el mismo lenguaje para preparar los datos, entrenar los modelos y ejecutar la lógica de detección.

No necesitas incorporar diez tecnologías diferentes. Lo importante es que cada herramienta cumpla una función clara.

**Stack tecnológico propuesto**

[GitHub - thevkrant/morse_code: Morse code is a method of transmitting text information as a series of on-off tones lights or clicks that can be directly understood by a skilled listener or observer without special equipment. It is named for Samuel F. B. Morse. Every character in the English language is substituted by a series of dots and dashes or something just singular dot or dash. · GitHub](https://images.openai.com/static-rsc-4/urfnHK6zfHhc4B3R1e0oqA7y8Vz4MVLbH4OkbEzp4ebiLf4GTPEzcrMq0g_u9dOKD9WtiCsX1xicbi1zCOCmsU7j0U2CpN8O76md71nd7cu1RcWbDdn6SDRiXMKinT5IfvrkoqB5kmNDq66qlVhyACf4H_8owV3q1znxDE3C7JE?purpose=inline)

Python — lenguaje principal

Imprescindible

Será el lenguaje de todo el procesamiento de datos, los algoritmos de aprendizaje automático y la lógica del sistema.

Bibliotecas: pandas, NumPy, scikit-learn.

[Descargar Python](https://www.python.org/downloads/?utm_source=chatgpt.com)

[Visual studio code 2019 Icons, Logos, Symbols – Free Download PNG, SVG](https://images.openai.com/static-rsc-4/GILPu0zp24qL03rxp3SNyJwdDcz7dP3lpXjZwuWcmPPZkgx5zMrAfgpTp29fN-Hnnf8MT97IclakqWR1QOJ61GLxa4xo0WKyNuJy4tfiq8Q14TNGf9t1-CSO-Ra_oBxrTerFb4dFWLbNcUG0osVhIotml8pgIS_-UHZcL3HuSik?purpose=inline)

Visual Studio Code — entorno de desarrollo

Te permitirá organizar el proyecto en archivos Python, módulos, pruebas y documentación.

[Descargar VS Code](https://code.visualstudio.com/?utm_source=chatgpt.com)

[Scikit learn Logo PNG Vector (SVG) Free Download](https://images.openai.com/static-rsc-4/cm6QRPaJr-Z8y6AAaM41VhKXFS4PNFfe7VurLShSYRnHXYy8jAPB9KB3Q2-2u-obuVSu2phb_6NtBTzBBQwbnqN3FhWJ94xrDWBaCjrVdd3-qNlqAlVHPRpQhAQVBmr6NWrsqrAWvXgiX1pxmoygmbj1LHzq1B-7PNIfvPwfGPM?purpose=inline)

scikit-learn — aprendizaje automático

Para implementar Isolation Forest, Random Forest, Local Outlier Factor y otros métodos; comparar resultados y calcular métricas.

[Documentación oficial](https://scikit-learn.org/stable/?utm_source=chatgpt.com)

[Streamlitとは？詳細情報を解説 | OSSサポートのOpenStandia™【NRI】](https://images.openai.com/static-rsc-4/GOyg18v14yi6u3SdfOjmmFtL4CqoEm5TOn5vhpNVC7qymxe8BY1T19cLqovvnAkLhNmJkfoO10GncGlk4jG36xsRyRGwpFGsgsYX21w8uRhrnlpagCubPUTsC0Y6R9e9pK8bYUGSBXlNMn8zasmLj00LFpY8OBZltE-U0QJf1JU?purpose=inline)

Streamlit — interfaz web del prototipo

Te permitirá crear una aplicación que funcione en el navegador, con carga de archivos, botones, tablas, filtros, indicadores y gráficos, sin tener que desarrollar un frontend complejo.

[Sitio oficial](https://streamlit.io/?utm_source=chatgpt.com)

[Postgresql Logo PNG Transparent With Clear Background ID 473068 | TOPpng](https://images.openai.com/static-rsc-4/x6sDZ8oKI9URixQ5E82vqCQV1aR38qK7E8n0HKggx6_cD8G7QtlPuHlyO99GalHPJOycjs41bPgfrRTqdHFqayPWJl57hxNttQynREzHXSUSsui_zVAB_ssyc1xdm_msJ5GiDzf23C9Z2RuuoyVCc6J0AbuAqX5Aul_x1J78q2I?purpose=inline)

PostgreSQL — base de datos

Para almacenar las transacciones de prueba, los resultados de análisis y el historial de alertas.

Opcional en la primera versión

Puedes empezar leyendo CSV y guardar resultados en archivos; incorpora PostgreSQL cuando necesites persistencia y trazabilidad entre sesiones.

[Sitio oficial](https://www.postgresql.org/?utm_source=chatgpt.com)

[Git Logo PNG Transparent & SVG Vector - Freebie Supply](https://images.openai.com/static-rsc-4/d_fGF3MDlnzDLUqOq9Eub1ExZRkrnml9ZIGcG_OTZX6WehgdLwHbRHdlqudpWfh8CxBiC-9f5DYBentV54VNrthUAJ6AHSub_kPMXwK4Ri2DgxiLVcJvUH72CME8VSn8qxz_14OkPNq3z_HJESGKDEKWc_ahlK0RKK5F8On_Hbc?purpose=inline)

Git y GitHub — control de versiones

Para conservar versiones del código, documentar cambios y recuperar una versión funcional si algo falla.

[Git](https://git-scm.com/?utm_source=chatgpt.com) · [GitHub](https://github.com/?utm_source=chatgpt.com)

**¿Qué otras bibliotecas vas a necesitar?**

|     |     |
| --- | --- |
| **Biblioteca** | **Para qué la usarás** |
| pandas | Leer, limpiar y transformar las transacciones. |
| numpy | Operaciones numéricas y cálculos. |
| scikit-learn | Modelos, validación y métricas. |
| matplotlib y seaborn | Gráficos exploratorios y evaluación. |
| plotly | Gráficos interactivos en el dashboard. |
| joblib | Guardar y reutilizar el modelo entrenado. |
| pytest | Probar las funciones del sistema. |
| shap | Explicar la contribución de variables, si el modelo elegido lo permite adecuadamente. |

Mi recomendación para la primera versión: Python + pandas + scikit-learn + Streamlit + Plotly. PostgreSQL, SHAP y otros componentes pueden incorporarse después, cuando la primera versión funcione.

No usaría React, Node.js, Docker, Kubernetes, servicios cloud o blockchain desde el principio. Podrían ser útiles en un sistema de producción, pero añaden complejidad sin ser necesarios para demostrar los objetivos principales de tu investigación.

**3\. ¿Qué modelo de inteligencia artificial debes implementar?**

En tu marco teórico mencionas Isolation Forest, redes neuronales de grafos, autoencoders y modelos híbridos. Eso te proporciona alternativas, pero no significa que debas implementar todos esos algoritmos.

Primero necesitas identificar qué tipo de datos tendrás y si dispones de etiquetas que indiquen cuáles transacciones son realmente anómalas.

**Selecciona el enfoque según tus datos**

**Ruta recomendada**

Enfoque inicial: prepara una evaluación de Isolation Forest y, cuando definas el dataset, decide si corresponde compararlo con otro método no supervisado o con modelos supervisados.

El volumen indicado es razonable para un prototipo local con una preparación eficiente de datos, aunque dependerá del número de variables y del equipo.

**¿Con cuál comenzaría yo?**

Empezaría con Isolation Forest como modelo principal candidato porque tu investigación trata sobre detección de anomalías y no has confirmado todavía que dispondrás de etiquetas verificadas. Es una decisión inicial, no una afirmación de que será el mejor modelo.

Después:

1.  Seleccionaría un segundo algoritmo de detección de anomalías para comparar.
2.  Evaluaría ambos con el mismo conjunto de datos y los mismos criterios.
3.  Si dispones de etiquetas fiables, incorporaría un modelo supervisado como comparación adicional.
4.  Seleccionaría el modelo definitivo a partir de las métricas y su utilidad para el auditor.

Una precisión metodológica importante: Isolation Forest no produce automáticamente probabilidades de fraude. Produce puntuaciones de anomalía y una clasificación según un umbral configurado. Debes definir cómo convertir esos resultados en niveles de prioridad para la auditoría.

**Estructura de datos que debería manejar tu sistema**

Independientemente del dataset elegido, tu aplicación debe normalizar los registros a una estructura que pueda procesar.

|     |     |     |
| --- | --- | --- |
| **Campo propuesto** | **Descripción** | **Uso** |
| transaction_id | Identificador de la operación | Trazabilidad |
| timestamp | Fecha y hora | Análisis temporal |
| amount | Importe de la operación | Detección de importes atípicos |
| transaction_type | Tipo de operación | Comparación por categoría |
| channel | Canal de operación | Análisis de patrones |
| account_id | Identificador seudonimizado | Análisis por cuenta, si está disponible |
| is_anomaly | Etiqueta de referencia, si existe | Evaluación del modelo |
| anomaly_score | Puntuación calculada por el sistema | Ordenamiento de alertas |
| risk_level | Nivel de prioridad asignado | Apoyo a la revisión del auditor |

No es obligatorio que el dataset tenga todos estos campos. La aplicación debe mapear los nombres reales de las columnas a un esquema común y permitir omitir las variables que no estén disponibles.

También debes separar los datos de entrada de los resultados generados por el modelo. anomaly_score y risk_level, por ejemplo, no deben utilizarse accidentalmente como variables de entrada durante el entrenamiento.

**5\. ¿Cómo debe funcionar el prototipo por dentro?**

Te recomiendo desarrollar seis módulos. Los cuatro primeros corresponden directamente a tu propuesta; los otros dos facilitan el control técnico y la evaluación de la tesis.

Módulo 1. Carga y validación

El usuario sube un CSV o Excel. El sistema verifica que existan las columnas requeridas, identifica registros duplicados, campos vacíos, importes inválidos y fechas incorrectas. Debe informar los errores en lugar de fallar silenciosamente.

Módulo 2. Preprocesamiento

Limpia los datos, transforma las variables categóricas, trata los valores faltantes y prepara las variables para el algoritmo. Los pasos de preparación se ajustan con los datos de entrenamiento para evitar fuga de información.

Módulo 3. Detección de anomalías

Ejecuta el modelo seleccionado y calcula la puntuación de anomalía. Permite comparar algoritmos durante el desarrollo, pero utiliza el modelo elegido para la demostración final.

Módulo 4. Alertas y priorización

Genera una lista ordenada de transacciones que requieren revisión. Cada alerta debe mostrar su puntuación, prioridad y los motivos que puedan justificarse a partir de los datos.

Módulo 5. Dashboard de auditoría

Muestra indicadores, distribución de alertas, operaciones de mayor prioridad, filtros por fecha y tipo de transacción y una tabla de detalle exportable.

Módulo 6. Evaluación y trazabilidad

Registra tiempos de ejecución, métricas del modelo, parámetros, versión del modelo y resultados experimentales. Si implementas un historial de alertas, conserva también el estado de revisión y las observaciones del auditor.

**¿Qué debería poder hacer un usuario en la aplicación?**

Como mínimo, tu prototipo debería permitir este flujo:

1.  Ingresar a la aplicación de demostración.
2.  Cargar un archivo de transacciones.
3.  Consultar un resumen de la calidad de los datos.
4.  Ejecutar la detección de anomalías.
5.  Ver cuántas transacciones se marcaron y cuáles requieren atención prioritaria.
6.  Seleccionar una alerta y consultar sus detalles.
7.  Filtrar los resultados y descargar el reporte.
8.  Consultar las métricas y los tiempos del análisis.

No necesitas implementar autenticación bancaria empresarial ni conexión con sistemas transaccionales reales para una primera demostración académica. Sí debes aclarar que es un prototipo experimental y que las alertas requieren validación profesional; no constituyen prueba automática de fraude.

**6\. ¿Qué debe mostrar tu dashboard?**

Como tu sistema está dirigido a auditoría digital, el dashboard no debería limitarse a mostrar gráficos bonitos. Debe ayudar a responder preguntas concretas: ¿cuántas operaciones necesitan revisión?, ¿cuáles son prioritarias?, ¿qué patrones se repiten? y ¿cuánto tarda el análisis?

**Panel de auditoría digital**

Vista conceptual del prototipo

Demostración

Transacciones analizadas

**100 000**

Valor ilustrativo

Alertas generadas

**1 250**

Valor ilustrativo

Prioridad alta

**180**

Valor ilustrativo

Tiempo de ejecución

**4,8 s**

Valor ilustrativo

**Distribución ilustrativa de alertas**

**Tabla de transacciones para revisión**

|     |     |     |     |
| --- | --- | --- | --- |
| ID  | Importe | Prioridad | Motivo |
| TX-1042 | S/ 8 900 | Alta | Importe atípico |
| TX-1088 | S/ 4 200 | Media | Patrón inusual |
| TX-1120 | S/ 1 500 | Baja | Revisar comportamiento |

Los importes, identificadores y conteos son inventados para el ejemplo. La aplicación real debe calcular todos los indicadores a partir del dataset procesado.

**Indicadores que sí deberías implementar**

- Número total de transacciones analizadas.
- Cantidad y porcentaje de transacciones marcadas como anómalas.
- Distribución de alertas por nivel de prioridad.
- Distribución por importe, fecha, tipo de operación o canal, según las variables disponibles.
- Tiempo total de procesamiento.
- Ranking de transacciones para revisión.
- Métricas de rendimiento del modelo cuando existan etiquetas de referencia.

Un detalle metodológico importante: no debes llamar “fraudes confirmados” a todas las anomalías detectadas. Tampoco debes afirmar que el sistema reduce el tiempo de auditoría hasta que hayas medido ese efecto con un procedimiento de comparación.

**7\. ¿Cómo evaluarás científicamente el prototipo?**

Esta parte es fundamental porque tu tesis no consiste solamente en desarrollar una aplicación. Tu plan contempla evaluar tanto el rendimiento técnico como la utilidad operativa del sistema.

**A. Evaluación técnica**

|     |     |
| --- | --- |
| **Métrica** | **Qué demuestra** |
| Precisión (precision) | De las operaciones marcadas, qué proporción corresponde a anomalías verificadas. |
| Recall | Qué proporción de las anomalías de referencia logra identificar el sistema. |
| F1-score | Equilibrio entre precisión y recall. |
| Tasa de falsos positivos (FPR) | Qué proporción de las operaciones normales se marca incorrectamente. |
| ROC-AUC | Capacidad de discriminación entre clases cuando se dispone de etiquetas y puntuaciones apropiadas. |
| Tiempo de procesamiento | Cuánto tarda el sistema en analizar un conjunto de transacciones. |

Si utilizas datos sin etiquetas, no puedes calcular precisión, recall, F1 o ROC-AUC de manera válida como si conocieras la clasificación real. Necesitarás un conjunto de referencia etiquetado, una revisión experta u otro procedimiento de validación documentado.

**B. Evaluación operativa**

Tu variable dependiente es la eficiencia del proceso de auditoría digital. En tu avance aparecen como indicadores el tiempo de detección, la cantidad de anomalías identificadas, la reducción de la revisión manual y la priorización de riesgos.

Para evaluar estos indicadores, diseña un experimento reproducible.

**Diseño experimental sugerido**

1.  Selecciona un conjunto de transacciones de prueba y documenta su procedencia.
2.  Define un procedimiento de revisión convencional o de referencia para identificar y revisar las operaciones.
3.  Ejecuta el mismo conjunto de transacciones con tu prototipo y registra los tiempos y los resultados.
4.  Compara el tiempo total, las operaciones revisadas, las anomalías relevantes identificadas y los casos que el sistema no detectó.
5.  Repite las mediciones bajo condiciones controladas y documenta el hardware, los parámetros y las limitaciones.

Para medir la reducción del tiempo de revisión manual, puedes utilizar:

{Reducción (\\%)} = {T_{referencia}}-T_{prototipo}} \* 100 / {T_{referencia}}

Donde ambos tiempos deben medir tareas comparables y cubrir el mismo conjunto de casos. Si el prototipo incluye la ejecución automática del modelo, registra por separado el tiempo de procesamiento y el tiempo que necesita el auditor para revisar las alertas.

Si el profesor exige demostrar una mejora estadísticamente significativa, tendrás que definir previamente la variable de comparación, el número de observaciones y la prueba estadística apropiada. No basta con presentar dos tiempos diferentes.

**8\. Organización del proyecto en Visual Studio**

No desarrolles toda la aplicación en un único archivo. Desde el comienzo conviene separar la interfaz, el procesamiento de datos, los modelos y la evaluación.

Esta sería una estructura inicial:

sistema-auditoria-anomalias/

app.py

Interfaz principal en Streamlit

requirements.txt

Dependencias del proyecto

README.md

Instalación y guía de uso

data/

Datasets de prueba autorizados

models/

Modelos entrenados y configuración

src/

Lógica de la aplicación

tests/

Pruebas unitarias y funcionales

reports/

Métricas y resultados experimentales

src/

data_processing.py — limpieza y preparación

anomaly_detection.py — entrenamiento y predicción

alerts.py — puntuación y priorización

evaluation.py — métricas y experimentos

visualization.py — gráficos y resúmenes

Esta organización es suficientemente sencilla para comenzar, pero te permite añadir nuevas técnicas sin reescribir toda la aplicación.

**Instalación inicial**

Si trabajas en Windows, abre la terminal de Visual Studio Code y ejecuta:

mkdir sistema-auditoria-anomalias

cd sistema-auditoria-anomalias

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

python -m pip install --upgrade pip

pip install pandas numpy scikit-learn streamlit plotly matplotlib seaborn joblib openpyxl pytest

Crea un archivo requirements.txt para registrar las versiones de las bibliotecas instaladas. Para garantizar la reproducibilidad, guarda después las versiones exactas que hayas probado.

Cuando tengas el archivo app.py, podrás ejecutar la interfaz con:

streamlit run app.py

La aplicación se abrirá en el navegador. Si prefieres trabajar inicialmente en Google Colab para experimentar con los modelos, también es válido; sin embargo, te recomiendo pasar pronto a una estructura de proyecto en VS Code para integrar el sistema y sus pruebas.

**9\. Plan de trabajo: desde cero hasta el prototipo funcional**

Puedes organizar el trabajo siguiendo estas fases, que mantienen la secuencia de tu metodología.

|     |     |     |
| --- | --- | --- |
| **Fase** | **Actividad** | **Entregable** |
| 1   | Definir requerimientos y alcance | Documento de requerimientos |
| 2   | Seleccionar el dataset | Dataset documentado y diccionario de datos |
| 3   | Explorar y preparar los datos | Notebook de análisis y preprocesamiento |
| 4   | Entrenar y comparar modelos | Experimentos, métricas y modelo seleccionado |
| 5   | Diseñar y desarrollar el sistema | Aplicación web funcional |
| 6   | Integrar los módulos | Prototipo completo con dashboard y alertas |
| 7   | Ejecutar pruebas técnicas y funcionales | Evidencias, casos de prueba y resultados |
| 8   | Evaluar la eficiencia del proceso auditor | Informe de evaluación técnica y operativa |
| 9   | Documentar y presentar los resultados | Capítulos de implementación, evaluación y conclusiones |

**¿Qué debes hacer primero, esta semana?**

No comiences programando directamente el dashboard. Te sugiero este orden:

**Lista de tareas iniciales**

0 de 6

Definir el alcance de la primera versión

Decidir qué hará el sistema y qué quedará fuera.

Elegir y descargar un dataset

Revisar columnas, cantidad de registros, etiquetas y calidad.

Crear el proyecto en VS Code

Configurar Python, entorno virtual y estructura de carpetas.

Desarrollar un notebook de exploración

Analizar distribuciones, valores faltantes, clases y variables útiles.

Implementar el primer modelo

Entrenar Isolation Forest y revisar sus resultados.

Crear una primera interfaz

Cargar datos, ejecutar el modelo y mostrar las alertas.

Mi recomendación es que tu primer hito sea una demostración en la que cargas un CSV, ejecutas un modelo y visualizas una lista de anomalías. Después, añade la comparación de modelos, la evaluación y las funciones más avanzadas.

**10\. Aspectos de tu avance que conviene revisar antes de implementar**

He identificado cuatro decisiones que te recomiendo conversar con tu profesor antes de cerrar el diseño técnico.

1\. Definir qué significa una anomalía en tu investigación. Una transacción atípica no es necesariamente fraudulenta. Debes establecer qué comportamientos se van a estudiar y cómo se validarán las alertas.

2\. Precisar el enfoque de aprendizaje automático. Tu documento menciona modelos híbridos, pero todavía debes definir cuáles compararás realmente y con qué criterio elegirás el mejor. No necesitas incorporar GNN, autoencoders y blockchain para demostrar el objetivo principal.

3\. Alinear las métricas con los datos disponibles. Si no consigues etiquetas de referencia, tendrás que diseñar una estrategia de validación adecuada. Las puntuaciones de anomalía por sí solas no permiten demostrar que el modelo identifica fraudes reales.

4\. Delimitar el alcance del sistema. En tu avance se habla de detección temprana y en tiempo real, pero tu propuesta también contempla la carga de archivos. Para la primera versión te aconsejo implementar análisis por lotes y medir el tiempo de ejecución. Si el monitoreo en tiempo real es un requisito formal, deberás diseñar y evaluar esa funcionalidad por separado.

También conviene revisar las afirmaciones de tu realidad problemática que sugieren una exactitud cercana al 99 % como necesidad del sistema. No deberías convertir esa cifra en una meta arbitraria: la selección del modelo debe basarse en resultados experimentales, balance de errores y utilidad para auditoría.

**11\. ¿Qué deberías presentar al profesor como primer prototipo?**

Yo prepararía una primera entrega con estos cinco elementos:

- Un diagrama de arquitectura del sistema.
- Una especificación de requerimientos funcionales y no funcionales.
- Un dataset documentado y un notebook que demuestre el preprocesamiento.
- Un primer modelo de detección de anomalías con resultados medibles.
- Una interfaz básica donde se puedan cargar transacciones y consultar alertas.

Con esto tendrás una base técnica defendible para seguir construyendo los módulos restantes.
