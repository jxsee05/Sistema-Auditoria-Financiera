"""Sistema simulador de transacciones bancarias con detección de anomalías.

Monolito modular (S0 de la tesis) compuesto por:
    api/        FastAPI
    simulador/  generador de transacciones e inyector de anomalías
    detector/   variables, modelo y explicación de alertas
    db/         modelos SQLAlchemy, sesión y creación del esquema
    evaluacion/ métricas y comparación con la línea base
    ui/         aplicación Streamlit
"""
