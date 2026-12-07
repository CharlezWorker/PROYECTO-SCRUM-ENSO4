# Librerías para predicción de series temporales

| Librería | Ventajas | Desventajas |
|---|---|---|
| scikit-learn | API uniforme (`fit`/`predict`), sencilla, muchos algoritmos de regresión | No es específica de series temporales: hay que construir las características y respetar el orden temporal |
| statsmodels | Incluye ARIMA y suavizado exponencial (SES, Holt-Winters) y diagnósticos estadísticos | Más conocimientos estadísticos; ajustar series largas de 5 minutos puede ser lento |
| pandas | Fechas, remuestreo, ventanas móviles y retardos | No entrena modelos predictivos |

Elección: pandas para los datos y scikit-learn para los modelos
(regresión lineal y gradient boosting).
