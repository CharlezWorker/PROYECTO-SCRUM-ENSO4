# Notas técnicas

## Arquitectura
Tres capas, de modo que la lógica no depende de la interfaz y se puede probar sin ventanas:

```
src/
├── data/      importación (data.py), huecos (preprocesado.py), separación temporal
│              (separacion.py) y curvas de demanda (demanda.py)
├── models/    algoritmos, métricas y entrenamiento (modelos.py), guardado y carga
│              (persistencia.py) y previsión con un modelo guardado (prevision.py)
└── ui/        consola.py (menú de texto) y visualizador.py (interfaz gráfica Tkinter)
app.py         punto de entrada: consola por defecto, interfaz con --gui
tests/         pruebas con pytest
```

Flujo de la consola: importar CSV → detectar y tratar valores inexistentes → separar en
entrenamiento y test → entrenar y evaluar → guardar un modelo.
Flujo de la interfaz: cargar CSV de demanda → elegir un modelo guardado → generar la
previsión → ver las cuatro gráficas.

## Modelos
- Dos algoritmos: regresión lineal con regularización (`Ridge`) y `HistGradientBoostingRegressor`.
- Características: hora del día, día de la semana, mes y la demanda real de días anteriores
  (retardos). Plazo corto: 1, 2 y 7 días; plazo medio: 35 y 42 días.
- La separación es siempre temporal (el test son los últimos días), nunca aleatoria.
- Métricas: MAE, RMSE y MAPE.
- **Limitación:** por usar retardos de hasta 7 o 42 días, la previsión no existe en los primeros
  días de la ventana. El error de medio plazo es alto (13–19 % en el dataset de previsión).

## Persistencia
Los modelos se guardan con `joblib` (por defecto) o `pickle` en un diccionario con el modelo,
el algoritmo, el horizonte, las métricas, el paso temporal, la variable y la fecha.
**Cargar solo ficheros propios**: ambos formatos pueden ejecutar código al abrirse.
Hay que cargar con la misma versión de scikit-learn con la que se guardó.

## Estilo y diseño
- PEP 8, nombres en español con `snake_case`, docstrings breves y una sola responsabilidad
  por función.
- `ErrorDatos`: excepción propia con mensajes aptos para el usuario; las capas de interfaz
  la capturan y la muestran.
- El diccionario `ALGORITMOS` actúa como registro: añadir un modelo es añadir una entrada
  (patrón estrategia/factoría).
- La interfaz solo llama a funciones de `data` y `models`, sin lógica de negocio propia.

## Integración continua
`.github/workflows/ci.yml` ejecuta `pytest --cov=src` en cada push o Pull Request a `main`
que modifique `src/` o `tests/`. Las pruebas no abren ventanas, de modo que funcionan sin pantalla.