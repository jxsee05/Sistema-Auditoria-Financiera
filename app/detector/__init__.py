"""Módulo detector de anomalías (RF-07 a RF-10).

REGLA DEL PROYECTO (RNF-02): este módulo NO puede leer la tabla
`verdad_referencia`; solo calcula riesgo sobre las transacciones del
histórico. La interfaz debe ser reemplazable: detectar(X) -> riesgo.
"""
