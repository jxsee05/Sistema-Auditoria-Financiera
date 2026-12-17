"""Errores de validación del simulador (RNF-05: mensajes en español).

Los routers de la API los traducen a códigos HTTP:
    ErrorDeRegla          → 400
    RegistroNoEncontrado  → 404
"""


class ErrorDeRegla(ValueError):
    """Una regla de negocio (RN-01 a RN-05) no se cumple."""


class RegistroNoEncontrado(ValueError):
    """El id referenciado no existe en la base de datos."""
