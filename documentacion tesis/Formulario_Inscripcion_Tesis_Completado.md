**Universidad Nacional Mayor de San Marcos**

**Universidad del Perú, DECANA DE AMÉRICA**

**Facultad de Ingeniería de Sistemas e Informática**

**Escuela Profesional de Ingeniería de Software / Sistemas**

**FORMULARIO DE INSCRIPCIÓN DE TESIS**

**PLAN DE TESIS**

**1\. INFORMACIÓN GENERAL DEL PROYECTO**

**1.1 DATOS DE LOS RESPONSABLES**

**TESISTA 1:**

|     |     |     |
| --- | --- | --- |
| **APELLIDO PATERNO** | **APELLIDO MATERNO** | **NOMBRES** |
| Limachi | Sarmiento | Jose Luis |
| **DIRECCIÓN:** Mz. M Lt. 40 Etp. 10 Urb . Santo Domingo de Carabayllo, Lima |     |     |
| **TELÉFONO FIJO** | **TELÉFONO MÓVIL** | **CORREO ELECTRÓNICO** |
| \-  | 978566531 | Jose.limachi@unmsm.edu.pe |

**1.2 TÍTULO DEL PROYECTO**

Sistema de detección de anomalías en transacciones financieras para el apoyo a la auditoría digital en una entidad bancaria

|     |     |
| --- | --- |
| **1.3 ÁREA DE INVESTIGACIÓN** | **1.4 LÍNEA DE INVESTIGACIÓN** |
| Inteligencia Artificial / Ciencia de Datos | Desarrollo de Sistemas de Información; Analítica de Datos y Aprendizaje Automático |

**1.5 TIEMPO DE EJECUCIÓN**

**FECHA DE INICIO: 03/01/2027 FECHA DE TÉRMINO: 15/12/2027**

**1.6 RESUMEN EJECUTIVO**

La digitalización de los servicios bancarios ha incrementado el volumen y la complejidad de las transacciones financieras, haciendo insuficientes los enfoques de auditoría basados exclusivamente en muestreo manual y reglas estáticas. La presente investigación tiene como objetivo diseñar e implementar un sistema de detección de anomalías en transacciones financieras que apoye el proceso de auditoría digital en una entidad bancaria. La propuesta contempla la carga y el preprocesamiento de datos, la detección automatizada de anomalías, la generación de alertas y un tablero de visualización para facilitar la revisión y priorización de casos.

Se plantea una investigación aplicada, con diseño e implementación de un prototipo y evaluación mediante datos transaccionales anonimizados. El desempeño se analizará con métricas técnicas —precisión, recall, F1-score y tasa de falsos positivos— y operativas, como tiempo de detección, cantidad de anomalías identificadas y reducción del tiempo de revisión manual. Se espera obtener un prototipo funcional que complemente el criterio del auditor, mejore la priorización de riesgos y permita examinar la utilidad del análisis automatizado; los resultados deberán establecerse mediante la evaluación y no se presuponen de antemano.

**2\. DESCRIPCIÓN DEL ESTUDIO**

**2.1 ANTECEDENTES Y FUNDAMENTACIÓN CIENTÍFICA, TÉCNICA O HUMANÍSTICA**

**A nivel global:**

A nivel internacional, Yang et al. (2025) estudiaron la minería de datos para auditoría digital mediante XGBoost y Random Forest, reportando un F1-score de 96,83 % en su evaluación. Oliveira, Sant’Anna y Ferreira (2025) analizaron transacciones mediante redes complejas para detectar patrones asociados al lavado de activos. Antwi et al. (2024) revisaron el uso de inteligencia artificial para mejorar la precisión de auditoría y señalaron tanto el potencial de los modelos como retos de calidad de datos e interpretabilidad. En conjunto, estos trabajos respaldan el análisis automatizado, pero también evidencian la necesidad de valorar su utilidad en el flujo de auditoría y la explicabilidad de los hallazgos.

**A nivel local:**

En el documento de avance no se presenta un estudio empírico específico de una entidad bancaria peruana ni resultados medidos para Lima; por ello, esta investigación toma como contexto de aplicación el proceso de auditoría digital bancaria en Lima y reconoce esa ausencia como una brecha por abordar. La tesis propone desarrollar y evaluar un prototipo con transacciones anonimizadas, integrando métricas del modelo con indicadores operativos del trabajo auditor. La disponibilidad, procedencia y representatividad de los datos deberán documentarse durante la ejecución.

**2.2 OBJETIVO GENERAL**

Diseñar e implementar un sistema de detección de anomalías en transacciones financieras, mediante técnicas de análisis de datos y aprendizaje automático, para apoyar la identificación y priorización de riesgos y evaluar su contribución a la eficiencia del proceso de auditoría digital en una entidad bancaria.

**2.2.1 OBJETIVOS ESPECÍFICOS**

1.  Analizar el proceso de auditoría digital de transacciones financieras y definir los requerimientos funcionales y de evaluación del sistema propuesto.
2.  Identificar y seleccionar criterios, variables transaccionales y técnicas de detección de anomalías pertinentes para el contexto de auditoría bancaria.
3.  Diseñar e implementar un prototipo que integre la carga y el preprocesamiento de datos, la detección de anomalías, la generación de alertas y la visualización de resultados.
4.  Evaluar el prototipo con datos transaccionales anonimizados mediante métricas técnicas y operativas, incluyendo el tiempo de revisión y la priorización de riesgos.

**2.3 JUSTIFICACIÓN**

**Justificación teórica:**

La investigación articula los conceptos de auditoría digital, detección de anomalías y aprendizaje automático, y propone evaluar conjuntamente el rendimiento técnico del modelo y su utilidad operativa para el auditor. El aporte esperado es una referencia aplicada para analizar la integración de detección automatizada en el proceso de auditoría; no se afirma de antemano que el sistema alcance una precisión determinada.

**Justificación práctica:**

El prototipo estará dirigido a apoyar a auditores y equipos de control interno en la identificación y priorización de transacciones atípicas. La automatización del análisis inicial y la visualización de alertas podrían reducir la revisión repetitiva y orientar mejor los recursos de auditoría. El sistema funcionará como herramienta de apoyo: las alertas requerirán revisión profesional y no constituirán por sí mismas prueba de fraude.

**2.4 METAS ESPECÍFICAS**

- Definir los requerimientos, el alcance, las variables y los criterios de evaluación del sistema, documentados en una especificación.
- Preparar y documentar un conjunto de datos transaccionales anonimizados y reproducible para el desarrollo y la evaluación.
- Implementar un prototipo con módulos de preprocesamiento, detección de anomalías, alertas y dashboard de resultados.
- Elaborar un informe de evaluación con métricas técnicas y operativas, análisis de limitaciones y recomendaciones para auditoría digital.

**2.5 METODOLOGÍA**

El desarrollo del proyecto se estructura en las siguientes fases metodológicas:

1.  **Revisión bibliográfica y análisis del proceso de auditoría digital:** revisión de investigaciones previas, definición del problema y requerimientos.

1.  **Identificación de datos, variables y criterios de anomalía:** selección de variables transaccionales y consideraciones para proteger información sensible.

1.  **Preparación y análisis exploratorio de los datos**: limpieza, transformación y revisión de la calidad de los datos.

1.  **Diseño y configuración del método de detección**: selección de la técnica y evaluación mediante precisión, recall, F1-score, tasa de falsos positivos y tiempo de procesamiento.

1.  **Desarrollo e integración del prototipo**: implementación de los módulos de carga de datos, detección, alertas y dashboard.

1.  **Pruebas, evaluación y documentación**: análisis de resultados técnicos y operativos, limitaciones y recomendaciones para apoyar la auditoría digital.

**2.6 REFERENCIAS BIBLIOGRÁFICAS**

1.  Abbassi, H., EL MENDILI, S., & GAHI, Y. (2024). Digital banking fortification: a real-time isolation forest architecture for detecting online transaction fraud. _Engineering Research Express_. https://doi.org/10.1088/2631-8695/ad4958
2.  Al‐dahasi, E. M., Alsheikh, R. K., Khan, F. A., & Jeon, G. (2024). Optimizing fraud detection in financial transactions with machine learning and imbalance mitigation. _Expert Systems_. https://doi.org/10.1111/exsy.13682
3.  Al Otaibi, D. F. K., & Mohamed, E. (2024). El papel de la auditoría digital en la mejora de la eficiencia en la detección de errores y fraudes financieros. _المجلة العربية للآداب والدراسات الإنسانية_, _8_(32), 633-658. https://doi.org/10.21608/ajahs.2024.365890
4.  Ameen, D. W. H. (2025). AI-Driven Secure Audit Trails for Financial Compliance Using Immutable Blockchain Logs. En _2025 3rd International Conference on Cyber Resilience (ICCR)_ (pp. 1–7). IEEE. https://doi.org/10.1109/iccr67387.2025.11292506
5.  Angeles, E. J. A. A., Mabazza, G. B. M., Pascua, A. E. G. B. P., Salta, K. E. S., Santiago, Z. J. V. S., Marquez, J. M., & Catacutan, K. J. (2023). Shift to digital audit: A study investigating the benefits and challenges of digitalization on the audit profession. _Asian Journal of Management Analytics_, _2_(4), 415-440. https://doi.org/10.55927/ajma.v2i4.6294
6.  Antwi, Bernard & Adelakun, Beatrice & Fatogun, Damilola & Olaiya, Omolara. (2024). Enhancing audit accuracy: The role of AI in detecting financial anomalies and fraud. Finance & Accounting Research Journal. 6. 1049-1068. https://doi.org/10.51594/farj.v6i6.1235
7.  Bakumenko, A., & Elragal, A. (2022). Detecting Anomalies in Financial Data Using Machine Learning Algorithms. Systems, 10(5), 130. https://doi.org/10.3390/systems10050130
8.  Bhatia, R. (2025). Resilient Digital Finance Through Hybrid Cloud-Fog Architectures Integrating Fraud Detection and Governance. En _2025 9th International Conference on Information Technology (InCIT)_ (pp. 783–789). IEEE. https://doi.org/10.1109/incit66780.2025.11276000
9.  Cherif, A., Badhib, A., Ammar, H., Alshehri, S., Kalkatawi, M., & Imine, A. (2022). Credit card fraud detection in the era of disruptive technologies: A systematic review. _Journal of King Saud University - Computer and Information Sciences_. https://doi.org/10.1016/j.jksuci.2022.11.008
10. Cunningham, Lauren & Stein, Sarah. (2018). Using Visualization Software in the Audit of Revenue Transactions to Identify Anomalies. Issues in Accounting Education. 33. https://doi.org/10.2308/iace-52146
11. Dakalbab, F., Talib, M. A., Nasir, Q., & Saroufil, T. (2024). Artificial intelligence techniques in financial trading: A systematic literature review. _Journal of King Saud University - Computer and Information Sciences_, _36_(3), 102015. https://doi.org/10.1016/j.jksuci.2024.102015
12. Danach, k., Harb, H., Ramadan, A., & Haddad, S. (2025). Enhancing Multi-Criteria Decision-Making in Blockchain Security: A Hybrid Machine Learning and PROMETHEE Approach. _Engineering Research Express_. https://doi.org/10.1088/2631-8695/ae05eb
13. G. Manoharan, A. Dharmaraj, S. C. Sheela, K. Naidu, M. Chavva and J. K. Chaudhary, "Machine Learning-Based Real-Time Fraud Detection in Financial Transactions," _2024 International Conference on Advances in Computing, Communication and Applied Informatics (ACCAI)_, Chennai, India, 2024, pp. 1-6, https://doi.org/10.1109/ACCAI61061.2024.10602350
14. Hoang, V. T., Dinh, N., Le, V.-T., Tran-Trung, K., Van, B. N., & Meethongjan, K. (2025). Detecting Anomalies in FinTech: A Graph Neural Network and Feature Selection Perspective. _Computers, Materials & Continua_, 1–10. https://doi.org/10.32604/cmc.2025.068733
15. Kulkarni, R., Mrayat, O. I. A., Soni, M., Prasad, K. D. V., Kaushik, S. S., & Omonov, S. (diciembre de 2025). Detección de anomalías impulsada por aprendizaje automático en transacciones blockchain para banca digital de alta seguridad. En _2025, la 5ª Conferencia Internacional IEEE sobre TIC en Negocios, Industria y Gobierno (ICTBIG)_ (pp. 1-6). IEEE. https://doi.org/10.1109/ICTBIG68706.2025.11323950
16. Lingam, K., & Srinivasan, S. (2025). Apply AI and Blockchain to Enhance Cybersecurity in SAP S/4HANA Implementations: Threat Mitigation, Fraud Detection, and Enterprise Data Protection. En _2025 IEEE 5th International Conference on ICT in Business Industry & Government (ICTBIG)_ (pp. 1–6). IEEE. https://doi.org/10.1109/ictbig68706.2025.11323634
17. Md. Sobuj Mia, Sujit Roy, Md Amimul Ihsan, Sadek Hossain, Md. Khabir Uddin Ahamed, Data-driven financial fraud detection using hybrid artificial and quantum intelligence, BenchCouncil Transactions on Benchmarks, Standards and Evaluations, Volume 5, Issue 4, 2025, 100252, ISSN 2772-4859, https://doi.org/10.1016/j.tbench.2025.100252
18. Mousavian, S., & Miah, S. J. (2025). Review of artificial intelligence-based applications for money laundering detection. _Intelligent Systems with Applications_, _27_, 200572. https://doi.org/10.1016/j.iswa.2025.200572
19. Mothukuri, V., Parizi, R. M., Massa, J. L., & Yazdinejad, A. (2024). An AI Multi-Model Approach to DeFi Project Trust Scoring and Security. En _2024 IEEE International Conference on Blockchain (Blockchain)_ (pp. 19–28). IEEE. https://doi.org/10.1109/blockchain62396.2024.00013
20. Nuritdinovich, M. A., Salami, Z. A., Hameed, M., Karimov, N., & Mishra, N. (2025). Fintech 4.0: Artificial Intelligence empowered Block chain intelligence for smart Accounting Systems in industry 4.0. En _2025 International Conference on Computational Innovations and Engineering Sustainability (ICCIES)_ (pp. 1–5). IEEE. https://doi.org/10.1109/iccies63851.2025.11032507
21. Oliveira, R.M., Sant’Anna, Â.M., & Ferreira, P.H. (2025). Complex networks-based anomaly detection for financial transactions in anti-money laundering. _Forensic Sci. Int. Digit. Investig., 55_, 302005. https://doi.org/10.1016/j.fsidi.2025.302005
22. Olufemi, Bello & Bello, Oluwabusayo & Olufemi, Komolafe & Author, Corresponding. (2024). Artificial intelligence in fraud prevention: Exploring techniques and applications challenges and opportunities. 5. 1505 - 1520. https://doi.org/10.51594/csitrj.v5i6.1252
23. Onyenahazi, Obinna. (2025). Integrating Artificial Intelligence in Financial Auditing to Enhance Accuracy, Efficiency, and Regulatory Compliance Outcomes. International Journal of Research Publication and Reviews. 02. 23-44. https://doi.org/10.55248/gengpi.6.0725.2402
24. Pan, X. (2025). Detection and Compliance in Financial Management via 6G-Enabled Standardized AI-Powered Digital Twins. _IEEE Communications Standards Magazine_, 1–10. https://doi.org/10.1109/mcomstd.2025.3639269
25. Popoola, Temilade. (2023). Big Data-Driven Financial Fraud Detection and Anomaly Detection Systems for Regulatory Compliance and Market Stability. https://doi.org/10.7753/IJCATR1209.1004
26. Rafi Muhammad Zakaria, Mohammad Mahmudur Rahman, M Tazwar Hossain choudhury, Hasibur Rahman, & Mainuddin Adel Rafi. (2025). Detecting Financial Fraud in Real-Time Transactions Using Graph Neural Networks and Anomaly Detection Techniques. _Journal of Economics, Finance and Accounting Studies_ , _7_(6), 01-13. https://doi.org/10.32996/jefas.2025.7.6.1
27. Raju, V. (2025). Designing a Secure Python Payment Gateway with Integrated Artificial Intelligence Technology for FinTech Applications. En _2025 International Conference on Recent Innovation in Science Engineering and Technology (ICRISET)_ (pp. 1–12). IEEE. https://doi.org/10.1109/icriset64803.2025.11252051
28. Rani, S., & Mittal, A. (2023, September). Securing digital payments a comprehensive analysis of AI driven fraud detection with real time transaction monitoring and anomaly detection. In _2023 6th International Conference on Contemporary Computing and Informatics (IC3I)_ (Vol. 6, pp. 2345-2349). IEEE. https://doi.org/10.1109/IC3I59117.2023.10397958
29. Rasul, I., Shaboj, S. I., Rafi, M. A., Miah, M. K., Islam, M. R., & Ahmed, A. (2024). Detecting financial fraud in real-time transactions using graph neural networks and anomaly detection. _Journal of Economics, Finance and Accounting Studies_, _6_(1), 131-142. https://doi.org/10.32996/jefas.2024.6.1.13
30. R, R., Zokarkar, S., Rupani, J., Sidhu, K. S., S, S. S., & Bhasha, A. (2025). Improving Financial Audits and Management of Compliance using Artificial Intelligence and Secure Cloud Technology. En _2025 World Skills Conference on Universal Data Analytics and Sciences (WorldSUAS)_ (pp. 1–7). IEEE. https://doi.org/10.1109/worldsuas66815.2025.11199152
31. Srinivasa, Kalyan & Vangibhurathachhi, & Vangibhurathachhi, Srinivasa Kalyan. (2025). Machine Learning for Fraud Detection in Financial Transactions. https://doi.org/10.13140/RG.2.2.24887.23200
32. Udeh, E. O., Amajuoyi, P., Adeusi, K. B., & Scott, A. O. (2024). The role of big data in detecting and preventing financial fraud in digital transactions. _World Journal of Advanced Research and Reviews_, _22_(2), 1746-1760. https://doi.org/10.30574/wjarr.2024.22.2.1575
33. Wijaya, A. F., Lestari, M., Sari, M. K., Budidarma, I. G. A. M., & Sheverando, W. (diciembre de 2025). Implementación de inteligencia artificial en la detección de anomalías en informes financieros para apoyar auditorías sostenibles. En _2025, la Conferencia Internacional sobre Informática, Multimedia, Ciberseguridad y Sistemas de Información (ICIMCIS)_ (pp. 294-299). IEEE. https://doi.org/10.1109/ICIMCIS68501.2025.11327356
34. Xuewu Yang, Xiaming Chen, Kangwang Xu, Lanyan Huang, Yiquan Deng, and Yi Tang. 2025. Digital audit data mining and anomaly detection based on XGBoost-RF. In Proceedings of the 2nd International Symposium on Integrated Circuit Design and Integrated Systems (ICDIS '25). Association for Computing Machinery, New York, NY, USA, 89–94. https://doi.org/10.1145/3772326.3773936
35. Yang Wang. 2025. Multimodal anomaly detection framework in intelligent financial audit: based on LightGBM-SVM hybrid model and dynamic feature enhancement. In Proceedings of the 2nd Guangdong-Hong Kong-Macao Greater Bay Area Education Digitalization and Computer Science International Conference (EDCS '25). Association for Computing Machinery, New York, NY, USA, 821–825. https://doi.org/10.1145/3746469.3746597
36. Zainal, A. (2023). Role of Artificial Intelligence and Big Data Technologies in Enhancing Anomaly Detection and Fraud Prevention in Digital Banking Systems. _International Journal of Advanced Cybersecurity Systems, Technologies, and Applications_, _7_(12), 1-10. https://theaffine.com/index.php/IJACSTA/article/view/2023-12-04

**2.7 CALENDARIO DE ACTIVIDADES**

Colocar en la primera línea los meses correspondientes a la ejecución del estudio (Ej. E, F, M, A, M, J, J, A, S, O, N, D).

|     |     |     |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Actividad** | **Año 2027 - Meses** |     |     |     |     |     |     |     |     |     |     |     |
| **E** | **F** | **M** | **A** | **M** | **J** | **J** | **A** | **S** | **O** | **N** | **D** |
| 1\. Revisión bibliográfica y formulación detallada | X   | X   | X   |     |     |     |     |     |     |     |     |     |
| 2\. Requerimientos y diseño metodológico |     | X   | X   |     |     |     |     |     |     |     |     |     |
| 3\. Identificación y preparación de datos |     |     | X   | X   | X   |     |     |     |     |     |     |     |
| 4\. Análisis exploratorio e ingeniería de variables |     |     |     | X   | X   |     |     |     |     |     |     |     |
| 5\. Selección y configuración del modelo |     |     |     |     | X   | X   |     |     |     |     |     |     |
| 6\. Diseño de arquitectura y base de datos |     |     |     |     | X   | X   |     |     |     |     |     |     |
| 7\. Implementación del sistema y dashboard |     |     |     |     |     | X   | X   | X   |     |     |     |     |
| 8\. Integración y pruebas del prototipo |     |     |     |     |     |     |     | X   | X   |     |     |     |
| 9\. Evaluación técnica y operativa |     |     |     |     |     |     |     |     | X   | X   |     |     |
| 10\. Análisis final, redacción y revisión de tesis |     |     |     |     |     |     |     |     |     | X   | X   | X   |

**ASESOR:**

|     |     |     |
| --- | --- | --- |
| **APELLIDOS** | **NOMBRES** | **FIRMA** |
| Por confirmar | Por confirmar | Pendiente |

**LUGAR Y FECHA: Lima, 2026**

|     |     |
| --- | --- |
| Limachi Sarmiento, Jose Luis  <br>Tesista Responsable 1 |     |