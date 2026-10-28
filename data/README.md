# Datasets

Los archivos de datos **no se versionan** por su tamaño y por sus licencias.
Descárgalos desde los enlaces registrados en `enlaces_data.txt` y colócalos aquí:

| Archivo | Dataset | Etiqueta de referencia |
|---|---|---|
| `HI-Small_Trans.csv` | IBM Transactions for AML | `Is Laundering` |
| `creditcard.csv` | Credit Card Fraud Detection (ULB/Worldline) | `Class` |
| `paysim.csv` | PaySim (dinero móvil) | `isFraud` |

Estructura esperada:

```text
data/
├── HI-Small_Trans.csv
├── creditcard.csv
├── paysim.csv
└── README.md
```

Los CSV quedan excluidos de Git mediante `.gitignore`.
