# AGENTS.md

Contexto para agentes de programación (OpenCode u otros). Léelo completo antes de proponer o hacer cambios.
Actualiza este archivo cuando cambie la estructura, los comandos o las reglas.

## Proyecto

Tesis de Ingeniería de Software (UNMSM): **sistema simulador de transacciones bancarias integrado con un módulo de detección de anomalías para el apoyo a la auditoría digital**.

El simulador genera y acumula un histórico de transacciones sintéticas, con anomalías inyectadas cuya etiqueta de verdad se guarda aparte. El detector (Isolation Forest) lee el histórico, calcula un riesgo por transacción y genera alertas que un auditor revisa. Un módulo de evaluación compara las alertas con la verdad de referencia.

Los requisitos están en `docs/requisitos.md` (resumen) y `docs/Documento_de_Requisitos.docx` (formal). Cada tarea debe citar los IDs de requisito que implementa (RF-xx, RNF-xx, RN-xx).

## Stack

- Python 3.11 o superior
- FastAPI (API), SQLAlchemy (acceso a datos), SQLite al inicio y PostgreSQL después
- scikit-learn, pandas y numpy (detector)
- Streamlit (interfaz)
- pytest (pruebas), Docker Compose (despliegue local)

## Estructura

```
app/
  api/          FastAPI: main.py, esquemas.py y routers (simulador, deteccion, auditoria)
  simulador/    generador, inyector de anomalías, constantes, errores
  detector/     variables, modelo (Isolation Forest), explicación, detección
  auditoria/    revisión de alertas (RF-11) y dashboard (RF-12)
  db/           modelos.py (8 tablas), sesion.py (create_all)
  evaluacion/   único lector de verdad_referencia: etiquetas, métricas,
                líneas base, evaluación e indicadores operativos
  ui/           aplicación Streamlit (Inicio.py + app_pages/ y cliente_api.py)
src/            ← prototipo (detector ya migrado; interfaz migrada en S3)
app.py          ← interfaz prototipo (ya migrada a app/ui/ en S3)
tests/          pruebas (RF-01 a RF-12, aislamiento, interfaz AppTest)
docs/           requisitos, AGENTS.md, avance y lineamientos
docker-compose.yml
requirements.txt
```

Si la estructura real difiere, corrige esta sección.

## Comandos

```
pip install -r requirements.txt
pytest                                  # pruebas (127 en S4)
uvicorn app.api.main:app --reload       # API → http://127.0.0.1:8000/health
streamlit run app/ui/Inicio.py          # interfaz (consume la API; URL base en API_URL)
docker compose up                       # API en contenedor
```

Esta máquina tiene dos intérpretes (`python` 3.14 y `pip`/`pytest` 3.11):
usar `pip install -r requirements.txt` y `pytest` (ambos apuntan a 3.11).

## Reglas del proyecto (obligatorias)

1. **Separación de la verdad de referencia.** La tabla `verdad_referencia` solo la puede leer el módulo `evaluacion/`. El módulo `detector/` y la interfaz de auditoría nunca la leen. Si una tarea parece requerirlo, detente y pregunta.
2. **Reproducibilidad.** Toda generación aleatoria recibe una semilla explícita. Misma semilla y parámetros deben dar el mismo resultado.
3. **Histórico de solo agregación.** No se borran ni se modifican transacciones existentes. Las decisiones del auditor se agregan como nuevas revisiones.
4. **Las alertas no son prueba de fraude.** Los textos de la interfaz deben decir que requieren revisión humana.
5. **Solo datos sintéticos o públicos.** Nunca datos personales reales.
6. **Sin secretos en el repositorio.** Claves y credenciales van en variables de entorno. No subas `.env`.
7. **El detector es reemplazable.** Expón el detector detrás de una interfaz simple (por ejemplo, una función `detectar(X) -> riesgo`) para poder cambiar el algoritmo sin tocar el simulador.

## Convenciones de código

- Nombres de variables, funciones y tablas en español, sin tildes ni ñ en los identificadores (por ejemplo, `cuenta_origen`, `riesgo`).
- Mensajes para el usuario, comentarios y docstrings en español.
- Funciones pequeñas con una sola responsabilidad. Tipado con anotaciones de tipo.
- Validación de entrada en la API y en la interfaz según las reglas de negocio RN-01 a RN-05.
- Cada requisito implementado lleva al menos una prueba en `tests/` que verifique su criterio de aceptación.

## Cómo trabajar

1. **Planifica antes de construir.** Para cada requisito, propone primero un plan breve: archivos que tocarás, cambios en el modelo de datos y pruebas. Espera aprobación antes de editar.
2. **Un requisito por vez.** No mezcles funcionalidades en un mismo cambio.
3. **Prueba tu trabajo.** Ejecuta `pytest` y reporta el resultado real. No digas que algo funciona si no lo ejecutaste.
4. **Cambios pequeños y revisables.** Evita reescribir archivos completos sin necesidad. Muestra qué cambiaste y por qué.
5. **No instales dependencias nuevas** sin explicar por qué y sin agregarlas a `requirements.txt`.
6. **Ante ambigüedad, pregunta.** No inventes requisitos ni decisiones de diseño.
7. **Documenta.** Si cambias un comportamiento descrito en `docs/`, actualiza el documento o avisa qué hay que actualizar.

## Definición de terminado

Un requisito está terminado cuando:
- cumple su criterio de aceptación,
- tiene pruebas que pasan,
- respeta las reglas del proyecto,
- está documentado si cambió algo visible, y
- el cambio quedó en un commit pequeño con un mensaje que cita el ID del requisito (por ejemplo, `RF-02: registrar transacción manual`).

## Lo que NO debes hacer

- No leas ni expongas `verdad_referencia` fuera de `evaluacion/`.
- No borres datos ni migraciones sin confirmación.
- No ejecutes comandos destructivos (`rm -rf`, borrado de la base de datos, `git reset --hard`) sin aprobación.
- No cambies los criterios de aceptación de los requisitos por tu cuenta.
- No reportes métricas inventadas: toda cifra debe salir de una ejecución real.

## Estado actual

Actualiza esta sección al cerrar cada sprint.

- Sprint actual: **Tesis** (redacción de la tesis doctoral y validación final del sistema).
- Hecho (S5, 17/12/2026): importación IBM AML, exportación CSV y roles —
  - RF-06: importación de dataset IBM AML al esquema interno; flag `lotes.tiene_etiquetas`; módulo `app/simulador/importador.py`; endpoint `POST /simulador/importar`; evaluación de lotes importados etiquetados.
  - RF-13: exportación de alertas a CSV (`GET /deteccion/alertas/exportar`); columnas en español, orden por riesgo, incluye `origen_dato` y `n_revisiones` (RN-05).
  - RF-16: control de acceso por roles (`operador`, `auditor`, `administrador`); login `POST /auth/login`; gestión de usuarios; guards en todos los routers; fixture `api` con bootstrap y login.
  - 138 pruebas en verde; arranque real de `streamlit run` verificado.
- Hecho (S4, 17/12/2026): inyección por tipología, evaluación y línea base —
  - RF-04: las 7 tipologías del §8 en `app/simulador/inyector.py`
    (registro RNF-10 con parámetros configurables por lote) y datos
    normales con casos parecidos (noche, montos altos, USD legítimos)
    en `generador.py`.
  - RNF-10: variable `velocidad_origen` con ventana configurable
    (`ventana_velocidad_min`, sin mirar el futuro) y `version_modelo`
    subido a `isolation_forest-1.1`; la interfaz `detectar(X) -> scores`
    no cambió.
  - RF-14: `app/evaluacion/` (único lector de `verdad_referencia`) con
    precisión/recall/F1/AUC-ROC/AUC-PR/FP sobre el top-k, dos líneas
    base con el mismo k (monto y reglas combinadas), recall por
    tipología y aviso si las k alertas recalculadas no coinciden con las
    guardadas. Solo evalúa lotes `modo='escenario'`; la contamination
    proviene de la ejecución, nunca de la tasa inyectada.
  - RF-15: `app/evaluacion/operativa.py` — % a revisar, esfuerzo
    equivalente `TP / tasa_base`, reducción `1 − k / esfuerzo` y tiempo
    promedio con «sin datos» cuando no hay revisiones.
  - Interfaz: página Evaluación (RF-14/RF-15) y selector de tipología
    en el simulador.
  - 127 pruebas en verde; arranque real de `streamlit run` verificado.
- Hecho (S5, 17/12/2026): importación IBM AML, exportación CSV y roles —
  - RF-06: importación de dataset IBM AML al esquema interno; flag
    `lotes.tiene_etiquetas`; módulo `app/simulador/importador.py`; endpoint
    `POST /simulador/importar`; evaluación de lotes importados etiquetados.
  - RF-13: exportación de alertas a CSV (`GET /deteccion/alertas/exportar`);
    columnas en español, orden por riesgo, incluye `origen_dato` y
    `n_revisiones` (RN-05).
  - RF-16: control de acceso por roles (`operador`, `auditor`,
    `administrador`); login `POST /auth/login`; gestión de usuarios;
    guards en todos los routers; fixture `api` con bootstrap y login.
  - 135 pruebas en verde; arranque real de `streamlit run` verificado.
- Hecho (S3, 17/12/2026): alertas, revisión del auditor, dashboard e
  interfaz Streamlit en `app/ui/` —
  - RF-09: `app/detector/explicacion.py` guarda en cada alerta al menos
    3 variables con valor, valor típico y desviación.
  - RF-10: `GET /deteccion/ejecuciones` y `GET /deteccion/ejecuciones/{id}`
    (versión, parámetros y rango de datos).
  - RF-11: `app/auditoria/revision.py` + `POST/GET /auditoria/alertas/{id}/revisiones`
    (decisión, comentario y `segundos_revision`; append-only RN-04).
  - RF-12: `app/auditoria/dashboard.py` + `GET /deteccion/dashboard`
    (indicadores, distribución del riesgo, alertas por canal y hora;
    se recalcula en cada consulta).
  - Interfaz: `app/ui/Inicio.py` + `app_pages/` (presentación, simulador,
    detección, alertas, dashboard) que consume la API vía `cliente_api.py`
    (URL base en variable de entorno `API_URL`).
  - 84 pruebas en verde, incluidas 5 con `st.testing.v1.AppTest`;
    arranque real de `streamlit run` verificado (health ok).
- Hecho (S2, 17/12/2026): detector integrado con la base de datos —
  `app/detector/` (`variables.py` interpretables, `modelo.py` con interfaz
  `detectar(X) -> scores` reemplazable, `deteccion.py`) y endpoints
  `POST /deteccion/ejecutar`, `GET /deteccion/alertas`.
  RF-07 (filtro por lote o rango + parámetros + ejecución registrada con
  versión/parámetros/rango) y RF-08 (riesgo 0–100 por percentil y top-k
  de alertas ordenadas). 64 pruebas en verde.
- Hecho (S1, 16/12/2026): simulador básico con RF-01 a RF-05 —
  `app/simulador/` (`clientes.py`, `transacciones.py`, `generador.py`,
  `inyector.py`, `constantes.py`, `errores.py`) y endpoints en
  `app/api/routers/simulador.py` (`/simulador/clientes`,
  `/simulador/transacciones`, `/simulador/lotes`).
  52 pruebas en verde, incluidas las de reproducibilidad (misma semilla →
  mismo lote) y de aislamiento de `verdad_referencia`.
- Hecho (S0, 16/12/2026): merge de `feature/prototipo-funcional` en `main`;
  documentación movida a `docs/`; `requirements.txt` con fastapi/uvicorn/sqlalchemy;
  estructura `app/`; modelo de datos con las 8 tablas (`app/db/modelos.py`,
  `create_all`); API `GET /health`; `docker-compose.yml` mínimo.
- Prototipo (`src/`, `app.py`): detector migrado en S2 e interfaz migrada
  en S3 a `app/ui/`; el código del prototipo queda solo como referencia.
- Pendiente: ver el plan por sprints en `docs/requisitos.md`.
- Nota: Docker no está instalado en esta máquina; `docker-compose.yml` está
  escrito pero sin verificar con `docker compose up`.
- Tipologías: las 7 del §8 implementadas en S4 (`monto_atipico`,
  `horario_inusual`, `fraccionamiento`, `rafaga`, `cuenta_de_paso`,
  `nuevo_beneficiario`, `cambio_moneda_inusual`).
