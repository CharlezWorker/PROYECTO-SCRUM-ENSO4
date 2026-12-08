# Cómo guardar modelos en Python

| Método | Ventajas | Desventajas |
|---|---|---|
| `pickle` | Biblioteca estándar, sirve para casi cualquier objeto | Menos eficiente con arrays grandes; cargar un fichero ajeno puede ejecutar código |
| `joblib` | Eficiente con arrays de NumPy, admite compresión | Dependencia externa; mismo riesgo de seguridad que pickle |
| `skops` | Pensado para scikit-learn, controla qué tipos se cargan | Dependencia adicional, no admite cualquier objeto |

Elección: `joblib` por defecto y `pickle` como alternativa. Los modelos
deben cargarse con la misma versión de scikit-learn con la que se guardaron.
