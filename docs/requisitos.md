# Requisitos del sistema (versión para agentes)

Fuente de verdad resumida. El documento formal está en `docs/Documento_de_Requisitos.docx`.
Prioridad MoSCoW: Must, Should, Could.

## Requisitos funcionales

### Simulador

| ID | Requisito | Prioridad | Criterio de aceptación |
|---|---|---|---|
| RF-01 | Registrar clientes y cuentas simuladas (banco, moneda, saldo inicial). | Must | Se crea un cliente con al menos una cuenta. No se permiten cuentas duplicadas. |
| RF-02 | Registrar una transacción manualmente mediante un formulario (origen, destino, monto, moneda, canal, fecha y hora). | Must | Valida monto > 0, cuentas existentes y origen distinto de destino. La transacción aparece de inmediato en el historial. |
| RF-03 | Generar transacciones automáticas por escenario (cantidad, periodo, tasa de anomalías, semilla). | Must | Con la misma semilla y parámetros se obtiene exactamente el mismo lote. |
| RF-04 | Inyectar anomalías según tipologías configurables, guardando la etiqueta de verdad en una tabla separada. | Must | Cada anomalía inyectada queda en verdad_referencia con su tipología. El detector no puede leer esa tabla. |
| RF-05 | Acumular las transacciones en un histórico persistente de solo agregación. | Must | Un nuevo lote se suma al histórico sin borrar datos previos. Cada transacción registra su lote y su origen (manual, simulado, importado). |
| RF-06 | Importar datasets públicos (IBM AML, ULB) al mismo esquema para validación externa. | Should | El archivo se carga mapeando sus columnas al esquema y las filas quedan marcadas como importadas. |

### Detección

| ID | Requisito | Prioridad | Criterio de aceptación |
|---|---|---|---|
| RF-07 | Ejecutar la detección sobre un rango de fechas o un lote, con parámetros configurables. | Must | Se elige el rango o lote y los parámetros del modelo; la ejecución queda registrada. |
| RF-08 | Calcular un puntaje de riesgo por transacción y generar alertas priorizadas. | Must | Cada transacción recibe un riesgo de 0 a 100. Se listan las k alertas de mayor riesgo, ordenadas. |
| RF-09 | Explicar cada alerta mostrando las variables que más contribuyen. | Should | Cada alerta muestra al menos 3 variables con su valor, su valor típico y su desviación. |
| RF-10 | Registrar versión del modelo, parámetros y rango de datos de cada ejecución. | Should | Cada ejecución es consultable con su versión, parámetros y rango. |

### Auditoría

| ID | Requisito | Prioridad | Criterio de aceptación |
|---|---|---|---|
| RF-11 | Revisar alertas: confirmar, descartar y comentar. | Must | La decisión y el comentario quedan guardados. Se registra el tiempo de revisión de cada alerta. |
| RF-12 | Mostrar un dashboard con indicadores, distribución del riesgo y alertas por canal y hora. | Should | El dashboard se actualiza al ejecutar una nueva detección. |
| RF-13 | Exportar alertas y reportes. | Could | Las alertas se descargan en CSV. |

### Evaluación

| ID | Requisito | Prioridad | Criterio de aceptación |
|---|---|---|---|
| RF-14 | Evaluar el detector frente a la verdad de referencia y a una línea base de reglas. | Must | Calcula precisión, recall, F1, AUC-ROC, AUC-PR y falsos positivos, y compara con la regla estática usando el mismo número de alertas k. |
| RF-15 | Medir indicadores operativos de la auditoría. | Should | Muestra el porcentaje de transacciones a revisar, el tiempo promedio de revisión y la reducción frente a una revisión por muestreo. |

### Seguridad

| ID | Requisito | Prioridad | Criterio de aceptación |
|---|---|---|---|
| RF-16 | Controlar el acceso por roles (operador de simulación, auditor, administrador). | Could | Cada rol solo accede a sus funciones. |

## Requisitos no funcionales

| ID | Atributo | Descripción |
|---|---|---|
| RNF-01 | Reproducibilidad | Las simulaciones usan semillas fijas, de modo que los mismos parámetros produzcan los mismos datos y resultados. |
| RNF-02 | Integridad de la evaluación | El módulo detector no tiene acceso a verdad_referencia. Solo el módulo de evaluación la lee. |
| RNF-03 | Rendimiento | Valor objetivo por definir y medir. Propuesta inicial: analizar 100 000 transacciones en pocos minutos en un equipo personal estándar. |
| RNF-04 | Trazabilidad | Cada ejecución del modelo y cada revisión del auditor quedan registradas con fecha y parámetros. |
| RNF-05 | Usabilidad | Simular, ejecutar la detección y revisar alertas se hace desde la interfaz, sin escribir código. Los mensajes de error están en español. |
| RNF-06 | Mantenibilidad y modularidad | El detector se puede reemplazar sin modificar el simulador. El núcleo cuenta con pruebas automáticas. |
| RNF-07 | Portabilidad | El sistema se levanta localmente con Docker Compose. |
| RNF-08 | Privacidad | Solo se usan datos sintéticos o públicos. No se cargan datos personales reales. |
| RNF-09 | Seguridad básica | No se guardan claves ni secretos en el repositorio. La configuración sensible va en variables de entorno. |
| RNF-10 | Extensibilidad | Agregar una nueva tipología de anomalía no requiere cambiar el resto del sistema. |

## Reglas de negocio

- **RN-01**: Una transacción requiere cuenta de origen distinta de la de destino, monto mayor que cero, y moneda y canal válidos.
- **RN-02**: Las etiquetas de verdad solo las genera el inyector de anomalías.
- **RN-03**: Una alerta no es prueba de fraude. Requiere revisión de un auditor.
- **RN-04**: El histórico de transacciones es de solo agregación. Las decisiones del auditor se registran como nuevas revisiones y no se sobrescriben.
- **RN-05**: Los datos importados se marcan como tales y se reportan por separado de los simulados.

## Modelo de datos

- `clientes`: id, nombre_simulado, segmento, fecha_alta
- `cuentas`: id, cliente_id, banco, moneda, saldo_inicial, fecha_apertura
- `lotes`: id, creado_en, modo (manual/escenario/importado), parametros, semilla
- `transacciones`: id, fecha_hora, cuenta_origen_id, cuenta_destino_id, monto, moneda, canal, tipo_operacion, lote_id, origen_dato
- `verdad_referencia`: transaccion_id, es_anomalia, tipologia, lote_id (acceso restringido al módulo de evaluación)
- `ejecuciones_modelo`: id, fecha, version_modelo, parametros, rango_inicio, rango_fin, n_transacciones
- `alertas`: id, ejecucion_id, transaccion_id, riesgo, explicacion, estado
- `revisiones`: id, alerta_id, auditor, decision, comentario, fecha, segundos_revision

## Tipologías de anomalías

- **Monto atípico**: Operación de monto muy superior al habitual de la cuenta.
- **Horario inusual**: Operación en horas de baja actividad.
- **Fraccionamiento**: Varias operaciones pequeñas cuya suma es un monto alto.
- **Ráfaga**: Muchas operaciones de una cuenta en un lapso corto.
- **Cuenta de paso**: Cuenta que recibe fondos y los reenvía rápidamente.
- **Nuevo beneficiario**: Monto alto hacia una cuenta destino sin historial previo con el origen.
- **Cambio de moneda inusual**: Operación con conversión de moneda poco frecuente para la cuenta.

## Plan por sprints

| Sprint | Entregable | Requisitos |
|---|---|---|
| S0 | Repositorio Git, estructura del proyecto, modelo de datos y AGENTS.md. | — |
| S1 | Simulador básico, base de datos y API. | RF-01 a RF-05 |
| S2 | Integración del detector existente con la base de datos. | RF-07, RF-08 |
| S3 | Alertas, revisión del auditor y dashboard. | RF-09 a RF-12 |
| S4 | Inyección de anomalías por tipología, evaluación y línea base. | RF-04, RF-14, RF-15 |
| S5 | Validación con IBM AML, pruebas, documentación y redacción de la tesis. | RF-06, RF-13, RF-16 |
