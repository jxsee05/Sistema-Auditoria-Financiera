# models

Modelos entrenados persistidos con `joblib`.

Los archivos `.joblib` están excluidos de Git (`.gitignore`). Se regeneran
entrenando nuevamente con la misma semilla (`random_state = 42`) para
garantizar reproducibilidad.
