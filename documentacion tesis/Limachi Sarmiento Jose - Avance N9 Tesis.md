**UNIVERSIDAD NACIONAL MAYOR DE SAN MARCOS**

**(Universidad del Perú, Decana de América)**

**Facultad de Ingeniería de Sistemas e Informática Escuela Profesional de Ingeniería de Software**

**Sistema de detección de anomalías en transacciones financieras para el apoyo a la auditoría digital en una entidad bancaria, Lima, 2026**

**Autor:**

LIMACHI SARMIENTO, Jose Luis

**Lima, 2026**

INDICE

[CAPÍTULO 1: PLANTEAMIENTO METODOLÓGICO 5](#_Toc223267795)

[1\. Antecedentes 5](#_Toc223267796)

[1.1 Primer antecedente 5](#_Toc223267797)

[1.2 Segundo antecedente 5](#_Toc223267798)

[1.3 Tercer antecedente 6](#_Toc223267799)

[1.4 Cuarto antecedente 6](#_Toc223267800)

[2\. Realidad Problemática 7](#_Toc223267801)

[2.1 El impacto económico y la escala del fraude digital 7](#_Toc223267802)

[2.2 Limitaciones de los sistemas actuales y reglas estáticas 7](#_Toc223267803)

[2.3 La brecha de la detección proactiva vs. Retrospectiva 7](#_Toc223267804)

[2.4 El problema de la "Caja Negra" y la eficiencia del auditor 8](#_Toc223267805)

[2.5 Necesidad de la investigación 8](#_Toc223267806)

[3\. Formulación del Problema 8](#_Toc223267807)

[3.1. Problema general 8](#_Toc223267808)

[3.2. Problemas específicos 8](#_Toc223267809)

[4\. Objetivos 9](#_Toc223267810)

[4.1. Objetivo general 9](#_Toc223267811)

[4.2. Objetivos específicos 9](#_Toc223267812)

[5\. Justificación 9](#_Toc223267813)

[5.1. Justificación teórica 9](#_Toc223267814)

[5.2. Justificación práctica 9](#_Toc223267815)

[5.3. Justificación metodológica 10](#_Toc223267816)

[5.4 Justificación social e institucional 10](#_Toc223267817)

[6\. Hipótesis 10](#_Toc223267818)

[7\. Variables e Indicadores 10](#_Toc223267819)

[Variable Independiente 10](#_Toc223267820)

[Variable Dependiente 10](#_Toc223267821)

[8\. Universo y Muestra 11](#_Toc223267822)

[8.1. Universo 11](#_Toc223267823)

[8.2. Muestra 11](#_Toc223267824)

[9\. Propuesta 11](#_Toc223267825)

[10\. Organización de la tesis 12](#_Toc223267826)

[CAPÍTULO 2: MARCO TEÓRICO 12](#_Toc223267827)

[1\. Auditoría Digital y Transformación del Sector Bancario 12](#_Toc223267828)

[2\. Detección de Anomalías 13](#_Toc223267829)

[3\. Machine Learning en Auditoría 13](#_Toc223267830)

[4\. Métricas de Evaluación 13](#_Toc223267831)

[5\. Algoritmos de Inteligencia Artificial para la Auditoría 14](#_Toc223267832)

[CAPÍTULO 3: ESTADO DEL ARTE 15](#_Toc223267833)

[1\. Transformación digital y evolución de la auditoría financiera 15](#_Toc223267834)

[2\. Detección de anomalías en entornos financieros 15](#_Toc223267835)

[3\. Modelos basados en redes y análisis estructural 16](#_Toc223267836)

[4\. Machine Learning en auditoría financiera 17](#_Toc223267837)

[5\. Limitaciones identificadas en la literatura 17](#_Toc223267838)

[6\. Tendencias actuales en la detección de anomalías para auditoría 18](#_Toc223267839)

[7\. Aporte diferencial de la presente investigación 19](#_Toc223267840)

[REFERENCIAS BIBLIOGRÁFICAS 19](#_Toc223267841)

# CAPÍTULO 1: PLANTEAMIENTO METODOLÓGICO

## 1\. Antecedentes

### 1.1 Primer antecedente

Yang, Chen, Xu, Huang, Deng y Tang (2025) desarrollaron un modelo de minería de datos y detección de anomalías orientado a la auditoría digital, integrando los algoritmos XGBoost y Random Forest optimizados mediante técnicas bayesianas. El estudio surge como respuesta a las limitaciones de la auditoría tradicional basada en muestreo manual y reglas estáticas, las cuales resultan ineficientes frente a grandes volúmenes de datos financieros. Los resultados experimentales evidenciaron un alto nivel de precisión y eficiencia computacional, alcanzando un puntaje F1 del 96.83% y tiempos de procesamiento reducidos incluso con grandes volúmenes de datos. Los autores concluyen que el modelo propuesto mejora significativamente la detección de anomalías en entornos de auditoría digital complejos.

**Relación con la presente tesis:**

Este antecedente sustenta la viabilidad del uso de sistemas automatizados de detección de anomalías como apoyo a la auditoría digital, sirviendo como base conceptual y técnica para el diseño del sistema propuesto en esta investigación.

### 1.2 Segundo antecedente

Oliveira et al. (2025) propusieron un enfoque de detección de anomalías en transacciones financieras basado en redes complejas y modelos de aprendizaje automático, orientado a la prevención del lavado de activos. El estudio empleó técnicas de análisis de redes, detección de comunidades y modelos de Graph Neural Networks para identificar patrones transaccionales atípicos. Los resultados demostraron una adecuada separación entre cuentas normales y anómalas, evidenciada por métricas como el índice Silhouette y Davies-Bouldin. Los autores resaltan que el análisis de datos transaccionales permite priorizar casos de auditoría e investigación financiera de manera más eficiente.

**Relación con la presente tesis:**

Este trabajo respalda el uso del análisis de datos transaccionales para la identificación de comportamientos anómalos, aportando fundamentos metodológicos aplicables al apoyo de la auditoría digital bancaria.

### 1.3 Tercer antecedente

Antwi, Adelakun, Fatogun y Olaiya (2024) analizaron el rol de la inteligencia artificial en la mejora de la precisión de las auditorías financieras, con énfasis en la detección de anomalías y fraudes. El estudio destaca que los modelos de aprendizaje automático permiten analizar la totalidad de los datos financieros, superando las limitaciones del muestreo tradicional. Asimismo, se evidencia que estos sistemas identifican patrones complejos e irregularidades que podrían pasar desapercibidas para los auditores humanos. No obstante, los autores señalan desafíos relacionados con la interpretabilidad de los modelos y la calidad de los datos.

**Relación con la presente tesis:**

Este antecedente justifica la implementación de un sistema de detección de anomalías como herramienta de apoyo al auditor digital, reforzando el enfoque de análisis automatizado de datos propuesto en esta tesis.

### 1.4 Cuarto antecedente

Onyenahazi (2025) evaluó la integración de la inteligencia artificial en los procesos de auditoría financiera, destacando su impacto en la eficiencia, precisión y cumplimiento normativo. El estudio señala que las técnicas de aprendizaje automático permiten el monitoreo continuo de transacciones y la detección temprana de anomalías, facilitando la toma de decisiones del auditor. Además, se analizaron casos de adopción de estas tecnologías en grandes firmas de auditoría, evidenciando mejoras en los tiempos del ciclo de auditoría y en la trazabilidad de los hallazgos.

**Relación con la presente tesis:**

Este trabajo aporta un marco conceptual que respalda el desarrollo de sistemas de detección de anomalías orientados al apoyo de la auditoría digital, alineándose con el objetivo de mejorar la eficiencia del proceso auditor mediante el uso de datos.

## 2\. Realidad Problemática

### 2.1 El impacto económico y la escala del fraude digital

El crecimiento exponencial de la banca digital y el "neo-banking" ha traído consigo un aumento paralelo en la sofisticación de los delitos financieros. Se proyecta que el costo global de las transacciones ilícitas digitales alcance los **48 mil millones de dólares para el año 2023**, una cifra que subraya la imposibilidad de que los proveedores de servicios financieros autentiquen manualmente cada operación en un ecosistema de **Big Data** (Abbassi et al, 2024). Los métodos de auditoría basados en el muestreo manual resultan insuficientes para enfrentar esta escala, complejidad y velocidad, lo que compromete gravemente el cumplimiento regulatorio y la exactitud financiera (Onyenahazi, 2025).

### 2.2 Limitaciones de los sistemas actuales y reglas estáticas

Gran parte de la auditoría digital "tradicional" aún depende de sistemas basados en **reglas deterministas o estáticas**. Estas herramientas presentan dos debilidades críticas:

- **Falta de Adaptabilidad:** Los ciberdelincuentes desarrollan constantemente nuevos comportamientos para evadir detecciones basadas en patrones conocidos, y los algoritmos convencionales suelen ignorar los cambios sutiles en los hábitos legítimos de consumo de los clientes (Abbassi et al, 2024).
- **Carga de Falsos Positivos:** Los sistemas rígidos generan una alta tasa de falsos positivos (FPR), lo que obliga a los equipos de auditoría a investigar transacciones legítimas por error, diluyendo la eficiencia operativa y aumentando los costos (Abbassi et al, 2024).

### 2.3 La brecha de la detección proactiva vs. Retrospectiva

La literatura científica destaca una necesidad esencial de migrar de la verificación retrospectiva al **monitoreo en tiempo real**. Sin una arquitectura de baja latencia (como las propuestas basadas en _Isolation Forest_), las anomalías solo se identifican después de que el daño financiero ha ocurrido. Las auditorías actuales operan mayoritariamente en modo de "revisión posterior", lo que deja una ventana de vulnerabilidad ante riesgos operativos y fraudes complejos que requieren una **precisión preventiva** para ser mitigados antes de su ejecución definitiva (Danach et al, 2025).

### 2.4 El problema de la "Caja Negra" y la eficiencia del auditor

Incluso cuando se incorporan modelos avanzados de Inteligencia Artificial (IA), los auditores enfrentan el desafío de la **falta de interpretabilidad**. La naturaleza de "caja negra" de muchos algoritmos de aprendizaje profundo dificulta que el auditor justifique decisiones automatizadas ante las autoridades regulatorias o clientes. Esta falta de transparencia, sumada a la inversión de tiempo en tareas repetitivas de limpieza y análisis de datos, impide que el profesional se enfoque en el **análisis crítico y la asesoría estratégica**, funciones vitales que la automatización debería potenciar en lugar de obstaculizar (Pan, 2025).

### 2.5 Necesidad de la investigación

En este contexto, existe una brecha crítica en las entidades bancarias de Lima para el año 2026: la falta de sistemas que no solo detecten anomalías con alta exactitud (cercana al 99%), sino que lo hagan en tiempo real, garantizando la **inmutabilidad de los registros** mediante tecnologías como Blockchain y la **explicabilidad** de los hallazgos mediante herramientas de XAI (_Explainable AI_). Por tanto, es imperativo desarrollar un sistema que actúe como un soporte robusto para la toma de decisiones, optimizando la identificación de riesgos y fortaleciendo el control interno de manera sostenible (Wijaya et al, 2025).

## 3\. Formulación del Problema

### 3.1. Problema general

¿De qué manera un sistema de detección de anomalías en transacciones financieras puede apoyar el proceso de auditoría digital en una entidad bancaria?

### 3.2. Problemas específicos

1.  ¿Cómo influye el uso de un sistema automatizado en la identificación de transacciones financieras atípicas durante el proceso de auditoría digital?
2.  ¿De qué manera la detección temprana de anomalías contribuye a la mejora de la eficiencia del proceso de auditoría digital?
3.  ¿Cómo puede un sistema de detección de anomalías reducir el tiempo de revisión manual de transacciones financieras?
4.  ¿En qué medida el sistema propuesto apoya la toma de decisiones del auditor en la identificación de riesgos financieros?

## 4\. Objetivos

### 4.1. Objetivo general

Diseñar e implementar un sistema de detección de anomalías en transacciones financieras que apoye el proceso de auditoría digital en una entidad bancaria.

### 4.2. Objetivos específicos

1.  Analizar el proceso actual de auditoría digital aplicado a transacciones financieras.
2.  Identificar criterios y reglas de detección de anomalías relevantes para la auditoría bancaria.
3.  Diseñar la arquitectura del sistema de detección de anomalías en transacciones financieras.
4.  Implementar un prototipo funcional del sistema propuesto.
5.  Evaluar el impacto del sistema en la eficiencia del proceso de auditoría digital.

## 5\. Justificación

### 5.1. Justificación teórica

La presente investigación contribuye al fortalecimiento del conocimiento en el ámbito de la auditoría digital y el análisis de datos financieros, al integrar conceptos de detección de anomalías y auditoría basada en datos. El estudio permite ampliar el marco teórico relacionado con el uso de sistemas automatizados como apoyo a los procesos de auditoría en el sector bancario.

### 5.2. Justificación práctica

Desde una perspectiva práctica, el sistema propuesto permitirá mejorar la identificación de transacciones financieras atípicas, optimizando el tiempo y los recursos empleados por los auditores. Asimismo, la automatización del análisis de datos contribuirá a reducir la carga operativa del auditor y a fortalecer el control interno de la entidad bancaria.

### 5.3. Justificación metodológica

La investigación propone un enfoque aplicado basado en el análisis de datos y el diseño de un sistema de detección de anomalías, lo cual puede servir como referencia metodológica para futuras investigaciones relacionadas con auditoría digital y sistemas de información financieros.

### 5.4 Justificación social e institucional

La implementación de sistemas de detección de anomalías en auditoría digital contribuye al fortalecimiento de la transparencia, la confiabilidad de la información financiera y la prevención de riesgos operativos y financieros, generando beneficios tanto para la institución bancaria como para los usuarios del sistema financiero.

## 6\. Hipótesis

La implementación de un sistema de detección de anomalías en transacciones financieras mejora significativamente la eficiencia y efectividad del proceso de auditoría digital en una entidad bancaria.

## 7\. Variables e Indicadores

### Variable Independiente

Sistema de detección de anomalías.

**Indicadores:**

- Precisión del modelo
- Recall
- F1-score
- Tasa de falsos positivos
- Tiempo de procesamiento

### Variable Dependiente

Eficiencia del proceso de auditoría digital.

**Indicadores:**

- Tiempo de detección de anomalías
- Cantidad de anomalías identificadas
- Reducción de revisión manual
- Nivel de priorización de riesgos

## 8\. Universo y Muestra

### 8.1. Universo

Conjunto total de transacciones financieras generadas por la entidad bancaria durante un período determinado.

### 8.2. Muestra

Subconjunto representativo de transacciones financieras (por ejemplo, 100,000 registros anonimizados) utilizadas para entrenamiento y evaluación del sistema.

## 9\. Propuesta

Se propone el diseño e implementación de un sistema basado en análisis de datos y modelos híbridos de aprendizaje automático para la detección automatizada de anomalías en transacciones financieras.

El sistema incluirá:

- Módulo de carga y preprocesamiento de datos
- Módulo de detección de anomalías
- Módulo de generación de alertas
- Dashboard para visualización de resultados

## 10\. Organización de la tesis

La presente investigación se estructura en los siguientes capítulos:

- **Capítulo I:** Planteamiento metodológico.
- **Capítulo II:** Marco teórico.
- **Capítulo III:** Estado del arte
- **Capítulo IV:** Desarrollo de la propuesta y diseño del sistema.
- **Capítulo V:** Implementación y evaluación del sistema.
- **Capítulo VI:** Conclusiones y recomendaciones.

# CAPÍTULO 2: MARCO TEÓRICO

## 1\. Auditoría Digital y Transformación del Sector Bancario

La auditoría tradicional, basada en el muestreo manual y la verificación retrospectiva, ha quedado obsoleta frente a la escala y velocidad de los datos modernos (Onyenahazi, 2025). La **auditoría digital** surge como la evolución necesaria, permitiendo el procesamiento de grandes volúmenes de datos (**Big Data**) en tiempo real.

- **Monitoreo en tiempo real:** A diferencia de la auditoría retrospectiva, los sistemas digitales permiten identificar irregularidades en el momento en que ocurren, facilitando una respuesta inmediata ante riesgos operativos (Antwi et al, 2024).
- **Auditoría Sostenible:** Se define como el uso de inteligencia artificial para fortalecer la transparencia y la precisión en los informes financieros, promoviendo la rendición de cuentas en los ecosistemas digitales (Wijaya et al, 2025).

## 2\. Detección de Anomalías

La detección de anomalías consiste en identificar patrones de comportamiento que difieren significativamente del comportamiento esperado. En el contexto financiero, estas anomalías pueden representar errores, irregularidades o fraude.

Yang et al. (2025) y Wang (2025) demuestran que los modelos híbridos de machine learning mejoran la precisión en la identificación de patrones anómalos frente a métodos tradicionales.

## 3\. Machine Learning en Auditoría

El aprendizaje automático permite analizar grandes volúmenes de datos financieros para identificar patrones ocultos. Según Antwi et al. (2024), los modelos de machine learning permiten evaluar el 100% de las transacciones, reduciendo el riesgo de omisiones.

- **Supervisado vs. No Supervisado:** Aunque los modelos supervisados son precisos, dependen de etiquetas que son raras y costosas de obtener en fraudes financieros (Hanae Abbassi et al, 2024). El **aprendizaje no supervisado** es preferible para descubrir nuevas modalidades de ataque sin conocimiento previo, detectando desviaciones inherentes en los datos.
- **Reducción de Sesgos:** El uso de modelos híbridos (como la integración de ML con el método de decisión **PROMETHEE**) permite automatizar la asignación de pesos a los criterios de riesgo, reduciendo la subjetividad humana y mejorando la consistencia de las clasificaciones en un 40.2% (Danach et al, 2025).

## 4\. Métricas de Evaluación

La evaluación de modelos en finanzas exige métricas que soporten el **desequilibrio de clases** (donde las transacciones fraudulentas son una ínfima minoría).

- **Métricas Operativas:** La exactitud (_accuracy_) puede ser engañosa; por ello, se priorizan el **F1-score**, la **Curva ROC** y el **AUC**. El AUC se considera una estadística más valiosa ya que mide la eficiencia global del modelo sin depender de un umbral fijo (Hanae Abbassi et al, 2024).
- **Explicabilidad y Trazabilidad:** Métricas derivadas de herramientas como **SHAP** y **LIME** cuantifican la contribución de cada variable a la puntuación de anomalía, permitiendo a los auditores justificar decisiones automatizadas ante las autoridades (Wijaya et al 2024).
- **Consistencia:** Se utiliza el **Coeficiente de Spearman (SRCC)** para medir la estabilidad de los rankings de riesgo generados por el sistema a través del tiempo (Wijaya et al 2024).

## 5\. Algoritmos de Inteligencia Artificial para la Auditoría

Se identifica tres familias de algoritmos esenciales para el apoyo a la auditoría digital:

- **Bosques de Aislamiento (Isolation Forest - IForest):** Es un algoritmo de aprendizaje no supervisado altamente eficiente para detectar fraudes en tiempo real con bajos recursos computacionales (Hanae Abbassi et al, 2024). Su principio es "aislar" las anomalías, que por definición son pocas y diferentes, mediante particiones aleatorias de datos.
- **Redes Neuronales de Grafos (GNN):** Herramientas poderosas para modelar las intrincadas interdependencias en los datos de FinTech (Truong et al, 2025). Permiten analizar la relación entre cuentas, dispositivos y usuarios, capturando patrones complejos de lavado de activos o fraude sistémico que los métodos tradicionales ignoran.
- **Autoencoders (AE):** Modelos de aprendizaje profundo que aprenden representaciones de datos normales y detectan anomalías basándose en el **error de reconstrucción**; si el modelo no puede reconstruir fielmente una transacción, esta se marca como sospechosa (Wijaya et al, 2025).
- **Modelos Híbridos (XGBoost, LightGBM, Random Forest):** Los enfoques que combinan clasificadores (ej. **LightGBM-SVM**) muestran una mayor robustez ante el ruido y mejoran la capacidad de clasificación en auditorías inteligentes (Yang et al, 2025).

# CAPÍTULO 3: ESTADO DEL ARTE

## 1\. Transformación digital y evolución de la auditoría financiera

La digitalización del sector financiero ha generado una transformación estructural en los procesos bancarios, caracterizada por el incremento exponencial del volumen de transacciones electrónicas, la automatización de operaciones y la interconexión de plataformas digitales. Este escenario ha modificado sustancialmente el rol de la auditoría financiera, que tradicionalmente se basaba en revisiones manuales y técnicas de muestreo.

Según Onyenahazi (2025), la auditoría tradicional presenta limitaciones significativas frente a entornos de datos masivos (big data), debido a que los procedimientos convencionales no permiten analizar la totalidad de las transacciones. El autor sostiene que la incorporación de inteligencia artificial en auditoría no solo mejora la precisión del análisis, sino que permite evolucionar hacia un modelo de auditoría continua, en el cual las transacciones son evaluadas de manera automatizada y en tiempo casi real.

Esta transición implica pasar de un enfoque retrospectivo —centrado en la revisión posterior de eventos financieros— a un enfoque predictivo y preventivo, donde los sistemas automatizados apoyan la identificación temprana de riesgos. En este contexto, la detección de anomalías se posiciona como un componente clave dentro de la auditoría digital moderna.

## 2\. Detección de anomalías en entornos financieros

La detección de anomalías consiste en identificar observaciones que difieren significativamente del comportamiento esperado dentro de un conjunto de datos. En el ámbito financiero, estas anomalías pueden representar errores operativos, incumplimientos normativos o posibles fraudes.

Yang et al. (2025) desarrollaron un modelo de minería de datos aplicado a auditoría digital que integra XGBoost y Random Forest. El estudio demuestra que la combinación de algoritmos mejora significativamente el rendimiento predictivo frente a modelos individuales. Los autores reportaron un F1-score de 96.83%, evidenciando alta capacidad de detección con bajo nivel de falsos positivos. Este hallazgo respalda la tendencia hacia modelos híbridos como estrategia para aumentar la robustez de los sistemas de auditoría automatizados.

Asimismo, Wang (2025) propuso un marco multimodal híbrido basado en Support Vector Machines (SVM) y LightGBM para auditoría financiera inteligente. El autor concluye que la combinación de algoritmos permite capturar patrones lineales y no lineales en los datos, mejorando la capacidad de generalización del modelo. Además, se destaca la reducción significativa en la tasa de falsos positivos, aspecto crítico en entornos bancarios donde una sobrecarga de alertas puede afectar la eficiencia operativa del auditor.

Estos estudios coinciden en que los modelos híbridos presentan ventajas comparativas en términos de precisión y estabilidad, consolidándose como una de las principales líneas de investigación en detección de anomalías financieras.

## 3\. Modelos basados en redes y análisis estructural

Una de las limitaciones de los modelos tradicionales es su enfoque centrado únicamente en variables individuales, sin considerar la estructura relacional entre entidades financieras. En respuesta a ello, Oliveira, Sant’Anna y Ferreira (2025) desarrollaron un modelo basado en Graph Neural Networks (GNN) para la detección de lavado de dinero.

El estudio demuestra que el análisis de relaciones entre cuentas bancarias permite identificar patrones complejos que no pueden ser detectados mediante modelos convencionales. Los autores resaltan que las transacciones financieras forman redes dinámicas, donde el comportamiento anómalo puede manifestarse en la estructura de las conexiones más que en los atributos individuales.

Este enfoque estructural amplía el alcance de la detección de anomalías, incorporando el análisis de comportamiento colectivo y relaciones indirectas. Sin embargo, su implementación requiere mayor capacidad computacional y complejidad técnica, lo que puede representar un desafío para su adopción en entornos bancarios con infraestructura limitada.

## 4\. Machine Learning en auditoría financiera

El uso de técnicas de aprendizaje automático en auditoría financiera ha sido ampliamente estudiado en los últimos años. Antwi et al. (2024) analizaron el impacto del Machine Learning en la mejora del proceso de auditoría, destacando que estos modelos permiten analizar el 100% de las transacciones, eliminando la dependencia del muestreo estadístico tradicional.

Los autores argumentan que esta capacidad reduce significativamente el riesgo de omisión de anomalías relevantes y aumenta la cobertura del análisis. Asimismo, señalan que la automatización contribuye a optimizar el tiempo del auditor, permitiéndole concentrarse en actividades de análisis crítico y toma de decisiones.

Por otro lado, Srinivasa y Vangibhurathachhi (2025) evaluaron la aplicación de modelos de aprendizaje profundo en la detección de fraude financiero. Sus resultados indican que las redes neuronales profundas presentan ventajas en la identificación de patrones no lineales complejos, especialmente en bases de datos de gran tamaño. No obstante, los autores advierten que estos modelos pueden carecer de interpretabilidad, lo cual representa un desafío en auditoría, donde la trazabilidad y justificación de decisiones es fundamental.

Esta observación introduce una tensión importante en el estado del arte: mientras los modelos complejos ofrecen mayor capacidad predictiva, los procesos de auditoría requieren transparencia y explicabilidad en los resultados.

## 5\. Limitaciones identificadas en la literatura

A pesar de los avances significativos en modelos de detección de anomalías, se identifican algunas limitaciones comunes en la literatura revisada:

1.  Enfoque predominantemente técnico:  
    La mayoría de investigaciones se concentran en mejorar métricas de rendimiento (precisión, recall, F1-score), pero no profundizan en la integración formal del sistema dentro del proceso de auditoría digital.
2.  Escasa evaluación del impacto operativo:  
    Pocos estudios analizan cómo estos sistemas influyen directamente en la eficiencia del auditor, reducción de tiempos o priorización de riesgos.
3.  Limitaciones en explicabilidad:  
    Algunos modelos avanzados, como redes neuronales profundas, presentan dificultades en la interpretación de resultados, lo cual puede afectar su adopción en entornos regulados.
4.  Contexto generalizado:  
    Varias investigaciones no están específicamente orientadas al contexto bancario latinoamericano ni a escenarios reales de auditoría interna.

Estas brechas evidencian la necesidad de desarrollar propuestas que no solo optimicen métricas técnicas, sino que también evalúen su impacto práctico dentro del proceso de auditoría digital.

## 6\. Tendencias actuales en la detección de anomalías para auditoría

Del análisis comparativo de la literatura se identifican las siguientes tendencias:

- Migración de modelos basados en reglas hacia modelos basados en aprendizaje automático.
- Uso creciente de modelos híbridos para mejorar precisión y estabilidad.
- Incorporación de análisis estructural mediante redes complejas.
- Enfoque en reducción de falsos positivos.
- Transición hacia auditoría continua basada en monitoreo automatizado.

Estas tendencias reflejan una evolución hacia sistemas más inteligentes, integrados y orientados a la toma de decisiones.

## 7\. Aporte diferencial de la presente investigación

Considerando las contribuciones y limitaciones identificadas en el estado del arte, la presente investigación propone:

- Diseñar un sistema de detección de anomalías específicamente orientado al apoyo del proceso de auditoría digital bancaria.
- Integrar métricas técnicas con indicadores operativos de eficiencia.
- Evaluar no solo el rendimiento del modelo, sino su impacto en la reducción del tiempo de revisión manual.
- Priorizar un enfoque balanceado entre precisión e interpretabilidad.

De esta manera, la investigación busca cerrar la brecha entre el desarrollo técnico de modelos de detección y su aplicación efectiva dentro del proceso formal de auditoría digital.

# REFERENCIAS BIBLIOGRÁFICAS

Abbassi, H., EL MENDILI, S., & GAHI, Y. (2024). Digital banking fortification: a real-time isolation forest architecture for detecting online transaction fraud. _Engineering Research Express_. https://doi.org/10.1088/2631-8695/ad4958

Al‐dahasi, E. M., Alsheikh, R. K., Khan, F. A., & Jeon, G. (2024). Optimizing fraud detection in financial transactions with machine learning and imbalance mitigation. _Expert Systems_. https://doi.org/10.1111/exsy.13682

Al Otaibi, D. F. K., & Mohamed, E. (2024). El papel de la auditoría digital en la mejora de la eficiencia en la detección de errores y fraudes financieros. _المجلة العربية للآداب والدراسات الإنسانية_, _8_(32), 633-658. https://doi.org/10.21608/ajahs.2024.365890

Ameen, D. W. H. (2025). AI-Driven Secure Audit Trails for Financial Compliance Using Immutable Blockchain Logs. En _2025 3rd International Conference on Cyber Resilience (ICCR)_ (pp. 1–7). IEEE. https://doi.org/10.1109/iccr67387.2025.11292506

Angeles, E. J. A. A., Mabazza, G. B. M., Pascua, A. E. G. B. P., Salta, K. E. S., Santiago, Z. J. V. S., Marquez, J. M., & Catacutan, K. J. (2023). Shift to digital audit: A study investigating the benefits and challenges of digitalization on the audit profession. _Asian Journal of Management Analytics_, _2_(4), 415-440. https://doi.org/10.55927/ajma.v2i4.6294

Antwi, Bernard & Adelakun, Beatrice & Fatogun, Damilola & Olaiya, Omolara. (2024). Enhancing audit accuracy: The role of AI in detecting financial anomalies and fraud. Finance & Accounting Research Journal. 6. 1049-1068. https://doi.org/10.51594/farj.v6i6.1235

Bakumenko, A., & Elragal, A. (2022). Detecting Anomalies in Financial Data Using Machine Learning Algorithms. Systems, 10(5), 130. https://doi.org/10.3390/systems10050130

Bhatia, R. (2025). Resilient Digital Finance Through Hybrid Cloud-Fog Architectures Integrating Fraud Detection and Governance. En _2025 9th International Conference on Information Technology (InCIT)_ (pp. 783–789). IEEE. https://doi.org/10.1109/incit66780.2025.11276000

Cherif, A., Badhib, A., Ammar, H., Alshehri, S., Kalkatawi, M., & Imine, A. (2022). Credit card fraud detection in the era of disruptive technologies: A systematic review. _Journal of King Saud University - Computer and Information Sciences_. https://doi.org/10.1016/j.jksuci.2022.11.008

Cunningham, Lauren & Stein, Sarah. (2018). Using Visualization Software in the Audit of Revenue Transactions to Identify Anomalies. Issues in Accounting Education. 33. https://doi.org/10.2308/iace-52146

Dakalbab, F., Talib, M. A., Nasir, Q., & Saroufil, T. (2024). Artificial intelligence techniques in financial trading: A systematic literature review. _Journal of King Saud University - Computer and Information Sciences_, _36_(3), 102015. https://doi.org/10.1016/j.jksuci.2024.102015

Danach, k., Harb, H., Ramadan, A., & Haddad, S. (2025). Enhancing Multi-Criteria Decision-Making in Blockchain Security: A Hybrid Machine Learning and PROMETHEE Approach. _Engineering Research Express_. https://doi.org/10.1088/2631-8695/ae05eb

G. Manoharan, A. Dharmaraj, S. C. Sheela, K. Naidu, M. Chavva and J. K. Chaudhary, "Machine Learning-Based Real-Time Fraud Detection in Financial Transactions," _2024 International Conference on Advances in Computing, Communication and Applied Informatics (ACCAI)_, Chennai, India, 2024, pp. 1-6, https://doi.org/10.1109/ACCAI61061.2024.10602350

Hoang, V. T., Dinh, N., Le, V.-T., Tran-Trung, K., Van, B. N., & Meethongjan, K. (2025). Detecting Anomalies in FinTech: A Graph Neural Network and Feature Selection Perspective. _Computers, Materials & Continua_, 1–10. https://doi.org/10.32604/cmc.2025.068733

Kulkarni, R., Mrayat, O. I. A., Soni, M., Prasad, K. D. V., Kaushik, S. S., & Omonov, S. (diciembre de 2025). Detección de anomalías impulsada por aprendizaje automático en transacciones blockchain para banca digital de alta seguridad. En _2025, la 5ª Conferencia Internacional IEEE sobre TIC en Negocios, Industria y Gobierno (ICTBIG)_ (pp. 1-6). IEEE. https://doi.org/10.1109/ICTBIG68706.2025.11323950

Lingam, K., & Srinivasan, S. (2025). Apply AI and Blockchain to Enhance Cybersecurity in SAP S/4HANA Implementations: Threat Mitigation, Fraud Detection, and Enterprise Data Protection. En _2025 IEEE 5th International Conference on ICT in Business Industry & Government (ICTBIG)_ (pp. 1–6). IEEE. https://doi.org/10.1109/ictbig68706.2025.11323634

Md. Sobuj Mia, Sujit Roy, Md Amimul Ihsan, Sadek Hossain, Md. Khabir Uddin Ahamed, Data-driven financial fraud detection using hybrid artificial and quantum intelligence, BenchCouncil Transactions on Benchmarks, Standards and Evaluations, Volume 5, Issue 4, 2025, 100252, ISSN 2772-4859, https://doi.org/10.1016/j.tbench.2025.100252

Mousavian, S., & Miah, S. J. (2025). Review of artificial intelligence-based applications for money laundering detection. _Intelligent Systems with Applications_, _27_, 200572. https://doi.org/10.1016/j.iswa.2025.200572

Mothukuri, V., Parizi, R. M., Massa, J. L., & Yazdinejad, A. (2024). An AI Multi-Model Approach to DeFi Project Trust Scoring and Security. En _2024 IEEE International Conference on Blockchain (Blockchain)_ (pp. 19–28). IEEE. https://doi.org/10.1109/blockchain62396.2024.00013

Nuritdinovich, M. A., Salami, Z. A., Hameed, M., Karimov, N., & Mishra, N. (2025). Fintech 4.0: Artificial Intelligence empowered Block chain intelligence for smart Accounting Systems in industry 4.0. En _2025 International Conference on Computational Innovations and Engineering Sustainability (ICCIES)_ (pp. 1–5). IEEE. https://doi.org/10.1109/iccies63851.2025.11032507

Oliveira, R.M., Sant’Anna, Â.M., & Ferreira, P.H. (2025). Complex networks-based anomaly detection for financial transactions in anti-money laundering. _Forensic Sci. Int. Digit. Investig., 55_, 302005. https://doi.org/10.1016/j.fsidi.2025.302005

Olufemi, Bello & Bello, Oluwabusayo & Olufemi, Komolafe & Author, Corresponding. (2024). Artificial intelligence in fraud prevention: Exploring techniques and applications challenges and opportunities. 5. 1505 - 1520. https://doi.org/10.51594/csitrj.v5i6.1252

Onyenahazi, Obinna. (2025). Integrating Artificial Intelligence in Financial Auditing to Enhance Accuracy, Efficiency, and Regulatory Compliance Outcomes. International Journal of Research Publication and Reviews. 02. 23-44. https://doi.org/10.55248/gengpi.6.0725.2402

Pan, X. (2025). Detection and Compliance in Financial Management via 6G-Enabled Standardized AI-Powered Digital Twins. _IEEE Communications Standards Magazine_, 1–10. https://doi.org/10.1109/mcomstd.2025.3639269

Popoola, Temilade. (2023). Big Data-Driven Financial Fraud Detection and Anomaly Detection Systems for Regulatory Compliance and Market Stability. https://doi.org/10.7753/IJCATR1209.1004

Rafi Muhammad Zakaria, Mohammad Mahmudur Rahman, M Tazwar Hossain choudhury, Hasibur Rahman, & Mainuddin Adel Rafi. (2025). Detecting Financial Fraud in Real-Time Transactions Using Graph Neural Networks and Anomaly Detection Techniques. _Journal of Economics, Finance and Accounting Studies_ , _7_(6), 01-13. https://doi.org/10.32996/jefas.2025.7.6.1

Raju, V. (2025). Designing a Secure Python Payment Gateway with Integrated Artificial Intelligence Technology for FinTech Applications. En _2025 International Conference on Recent Innovation in Science Engineering and Technology (ICRISET)_ (pp. 1–12). IEEE. https://doi.org/10.1109/icriset64803.2025.11252051

Rani, S., & Mittal, A. (2023, September). Securing digital payments a comprehensive analysis of AI driven fraud detection with real time transaction monitoring and anomaly detection. In _2023 6th International Conference on Contemporary Computing and Informatics (IC3I)_ (Vol. 6, pp. 2345-2349). IEEE. https://doi.org/10.1109/IC3I59117.2023.10397958

Rasul, I., Shaboj, S. I., Rafi, M. A., Miah, M. K., Islam, M. R., & Ahmed, A. (2024). Detecting financial fraud in real-time transactions using graph neural networks and anomaly detection. _Journal of Economics, Finance and Accounting Studies_, _6_(1), 131-142. https://doi.org/10.32996/jefas.2024.6.1.13

R, R., Zokarkar, S., Rupani, J., Sidhu, K. S., S, S. S., & Bhasha, A. (2025). Improving Financial Audits and Management of Compliance using Artificial Intelligence and Secure Cloud Technology. En _2025 World Skills Conference on Universal Data Analytics and Sciences (WorldSUAS)_ (pp. 1–7). IEEE. https://doi.org/10.1109/worldsuas66815.2025.11199152

Srinivasa, Kalyan & Vangibhurathachhi, & Vangibhurathachhi, Srinivasa Kalyan. (2025). Machine Learning for Fraud Detection in Financial Transactions. https://doi.org/10.13140/RG.2.2.24887.23200

Udeh, E. O., Amajuoyi, P., Adeusi, K. B., & Scott, A. O. (2024). The role of big data in detecting and preventing financial fraud in digital transactions. _World Journal of Advanced Research and Reviews_, _22_(2), 1746-1760. https://doi.org/10.30574/wjarr.2024.22.2.1575

Wijaya, A. F., Lestari, M., Sari, M. K., Budidarma, I. G. A. M., & Sheverando, W. (diciembre de 2025). Implementación de inteligencia artificial en la detección de anomalías en informes financieros para apoyar auditorías sostenibles. En _2025, la Conferencia Internacional sobre Informática, Multimedia, Ciberseguridad y Sistemas de Información (ICIMCIS)_ (pp. 294-299). IEEE. https://doi.org/10.1109/ICIMCIS68501.2025.11327356

Xuewu Yang, Xiaming Chen, Kangwang Xu, Lanyan Huang, Yiquan Deng, and Yi Tang. 2025. Digital audit data mining and anomaly detection based on XGBoost-RF. In Proceedings of the 2nd International Symposium on Integrated Circuit Design and Integrated Systems (ICDIS '25). Association for Computing Machinery, New York, NY, USA, 89–94. https://doi.org/10.1145/3772326.3773936

Yang Wang. 2025. Multimodal anomaly detection framework in intelligent financial audit: based on LightGBM-SVM hybrid model and dynamic feature enhancement. In Proceedings of the 2nd Guangdong-Hong Kong-Macao Greater Bay Area Education Digitalization and Computer Science International Conference (EDCS '25). Association for Computing Machinery, New York, NY, USA, 821–825. https://doi.org/10.1145/3746469.3746597

Zainal, A. (2023). Role of Artificial Intelligence and Big Data Technologies in Enhancing Anomaly Detection and Fraud Prevention in Digital Banking Systems. _International Journal of Advanced Cybersecurity Systems, Technologies, and Applications_, _7_(12), 1-10. https://theaffine.com/index.php/IJACSTA/article/view/2023-12-04