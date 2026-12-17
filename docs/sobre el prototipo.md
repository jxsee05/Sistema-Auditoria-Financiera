Como ha pedido un prototipo funcional que puedas ejecutar y demostrar en una aplicación, te recomiendo desarrollar una aplicación web en Python para detectar transacciones anómalas, enfocada en el apoyo a la auditoría digital bancaria.

Tu tesis no debería quedarse únicamente en entrenar modelos en un notebook: debe permitir que un usuario cargue transacciones, ejecute la detección, consulte alertas y revise resultados desde una interfaz gráfica.

**1\. Cómo aprovechar tus tres datasets**

Los tres conjuntos de datos pueden aportar perspectivas diferentes a la evaluación del prototipo. No te recomiendo mezclarlos directamente en un solo archivo, porque sus variables, estructuras y objetivos pueden ser distintos.

[IBM Financial Crimes Insight Pricing, Cost & Reviews - Capterra Ireland 2026](https://images.openai.com/static-rsc-4/7AP9Vwcfrgdvpo8jT1ROP29DGh0izi4DvExBFzz8qvxhdRDtRAJGTzACObwiFezgGlgpa-Vdwg9I1Usq9ePndT88j-h7ABTJc6UxRtHcJJe1Cou1marT-RIB0tM2RG8zmohx6pH_V4-YPCpzbwiz6GvsSj4Re-dRw1NNxcISovc?purpose=inline)

1\. IBM Transactions for AML

Patrones de lavado de activos

Úsalo para estudiar patrones de transacciones, relaciones entre operaciones y comportamientos potencialmente sospechosos. Es importante verificar la estructura y las etiquetas exactas de la versión que descargaste.

[Build credit card fraud detection model streamlit dashboard by Retro_099 | Fiverr](https://images.openai.com/static-rsc-4/R3bbuF760ndGeo9MmDDyy3fsskoxZTlhUeGGg2D2ETmyBczBNAbVkrLdweasKbLr7Yl99RSWU6grQR4DrPvmFLnIfOY_PLJLDw60Y2_MkCKAM2wwI3GR7NUej9UHIOsB5Hc7uYe0-W4-f58ijLlUtcUBzfMCkPxS_t1fRcQcr2M?purpose=inline)

2\. Credit Card Fraud (ULB/Worldline)

Evaluación supervisada

Es útil para entrenar y evaluar modelos con transacciones etiquetadas como fraudulentas o legítimas. Permite calcular precisión, recall, F1 y otras métricas cuando se respetan las etiquetas de referencia.

[Visualization of amounts and counts of transactions in the PaySim dataset | Download Scientific Diagram](https://images.openai.com/static-rsc-4/1L_Nxwb97IIkJQhhxuU4QxahDmRFviww2w7E_ZP1dAjDhMmdJxT5TH4rAiohuhzBNNgmaasqpjvnJQTq85B5oCLB67ZELKZTQBx6AoEY6d7GxnT7IwSb9tWdm1FEWPRN8wwwatJl8pSqO1VWuGWOkvDuGH7AZbl7Zne79ndWcSM?purpose=inline)

3\. PaySim

Transacciones sintéticas

Permite analizar operaciones de dinero móvil, montos, tipos de transacción y otros campos disponibles en el dataset. Es útil para probar el prototipo en otro escenario financiero.

Importante: estos datasets no necesariamente tienen las mismas variables ni representan el mismo tipo de anomalía. Por ello, conviene evaluarlos por separado y documentar sus diferencias. Además, una transacción marcada como fraudulenta no representa todos los tipos posibles de anomalías relevantes para una auditoría.

**2\. Tecnología que te recomiendo para el prototipo**

Usaremos Python + Streamlit + scikit-learn. Streamlit permitirá crear una aplicación web funcional sin tener que desarrollar por separado un frontend con React.

Aplicación web para el auditor

Carga de archivos, filtros, alertas, gráficos y exportación

Procesamiento y validación de datos

Limpieza, tipos de datos, valores faltantes y selección de variables

IBM AML

Credit Card

PaySim

Motor de detección de anomalías

Entrenamiento, puntuación de riesgo y comparación de modelos

Alertas y evaluación

Ranking de operaciones sospechosas, métricas y resultados exportables

**3\. ¿Qué funcionalidades tendrá la aplicación?**

La versión que presentaremos al profesor debería incluir, como mínimo, estas páginas:

|     |     |
| --- | --- |
| **Página** | **Funcionalidad** |
| Inicio | Descripción del sistema y resumen de las operaciones analizadas. |
| Datos | Carga de CSV, selección del dataset y validación de columnas. |
| Análisis | Distribución de montos, tipos de operación y calidad de datos. |
| Detección | Ejecución del modelo y clasificación por niveles de riesgo. |
| Alertas | Tabla filtrable con operaciones sospechosas y sus puntuaciones. |
| Evaluación | Comparación de modelos, matriz de confusión, precision, recall, F1 y ROC-AUC cuando corresponda. |
| Exportación | Descarga de las operaciones detectadas en CSV. |

Para IBM AML, podemos usar la etiqueta Is Laundering; para Credit Card, Class; y para PaySim, isFraud, si esas columnas están presentes en los archivos descargados. Las etiquetas permitirán evaluar las predicciones, pero no deberán utilizarse como variables de entrada del modelo.

**4\. Modelos que vamos a implementar**

No necesitamos implementar diez algoritmos para que el prototipo sea sólido. Empezaremos con tres enfoques y ampliaremos solo si los resultados lo justifican.

Random Forest

Modelo supervisado para aprender de las etiquetas conocidas. Será un candidato para comparar en los tres datasets cuando sus etiquetas y variables sean compatibles.

Isolation Forest

Método de detección de valores atípicos que puede identificar operaciones inusuales sin requerir etiquetas para entrenarse.

Regresión logística

Modelo de referencia supervisado, útil para comparar el desempeño de Random Forest y entender el efecto del desbalance de clases.

La elección del mejor modelo se basará en los resultados de validación y en los objetivos de auditoría, no solo en la exactitud. Para Credit Card, por ejemplo, únicamente el 0,172 % de las operaciones está etiquetado como fraude en la versión clásica, por lo que una accuracy elevada puede resultar engañosa.

También mediremos el tiempo de procesamiento y, si conseguimos comparar tareas de revisión equivalentes, la posible reducción del esfuerzo manual. El prototipo priorizará operaciones para revisión; no afirmará que toda anomalía es fraude confirmado.

**5\. Empecemos por los archivos reales**