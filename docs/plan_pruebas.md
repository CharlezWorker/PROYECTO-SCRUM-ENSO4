# Plan de pruebas funcionales

**Alcance:** funcionalidades implementadas antes de la release: importación de CSV,
preprocesado, separación temporal, creación y evaluación de modelos, guardado y carga de
modelos, visualizador de demanda.
**Herramientas:** pytest (pruebas automáticas) y ejecución manual desde la consola
(`python app.py`) y la interfaz gráfica (`python app.py --gui`).
**Datos:** `Dataset_Prevision_Demanda.csv` y `Dataset_Optimizacion_Demanda.csv` del campus virtual.

Tipo: **+** escenario positivo, **−** escenario negativo (error esperado).
La columna *Resultado manual* se rellena al ejecutar el caso (OK / FALLO, fecha y quién).

| ID | Funcionalidad | Acciones del usuario | Resultado esperado | Tipo | Prueba automática | Resultado manual |
|---|---|---|---|---|---|---|
| CP-01 | Carga de CSV | Indicar la ruta de un CSV válido | Se muestran las primeras filas | + | `test_importa_punto_y_coma_y_texto_entrecomillado` | |
| CP-02 | Carga de CSV | Indicar un archivo `.txt` | Mensaje "Formato de archivo inválido" | − | `test_importar_extension_incorrecta` | |
| CP-03 | Carga de CSV | Indicar una ruta que no existe | Mensaje "No existe el archivo" y se vuelve a pedir | − | `test_importar_archivo_inexistente` | |
| CP-04 | Carga de CSV | Cargar un archivo binario o vacío | Mensaje "Archivo corrupto" o "Formato inválido" | − | `test_archivo_invalido` | |
| CP-05 | Carga de CSV | Cargar un CSV sin la columna `Real` | Mensaje "Falta la columna 'Real'" | − | `test_importar_falta_columna` | |
| CP-06 | Carga de CSV | Cargar un CSV con fechas inválidas | Mensaje "Hay fechas inválidas" | − | `test_importar_fechas_invalidas` | |
| CP-07 | Preprocesado | Cargar el dataset de optimización (1440 huecos) | Aviso con la cantidad de valores inexistentes | + | `test_detecta_pasos_ausentes` | |
| CP-08 | Preprocesado | Elegir eliminar filas, media, mediana o constante y confirmar | Mensaje de éxito y sin valores inexistentes | + | `test_tratamientos` | |
| CP-09 | Preprocesado | Elegir media con ventana `1D` en un hueco largo | Error claro y se permite cambiar la opción | − | `test_hueco_mayor_que_la_ventana` | |
| CP-10 | Preprocesado | Escribir una ventana inválida (`abc`) | Mensaje "Ventana inválida" | − | `test_ventana_invalida` | |
| CP-11 | Separación | Test de 30 días, entrenamiento "todos" | Tamaños mostrados y mensaje de confirmación | + | `test_separacion_ordenada_y_disjunta` | |
| CP-12 | Separación | Pedir ventanas mayores que los datos | Mensaje de datos insuficientes y cancelación | − | `test_separacion_sin_datos_suficientes` | |
| CP-13 | Separación | Test de 0 días | Mensaje "mayores que cero" | − | `test_separar_ventanas_no_positivas` | |
| CP-14 | Modelos | Entrenar regresión lineal y boosting, plazo corto y medio | Métricas MAE, RMSE y MAPE en entrenamiento y test | + | `test_modelos` | |
| CP-15 | Modelos | Entrenar a plazo medio con pocos días | Error indicando los días necesarios | − | `test_medio_plazo_sin_datos_suficientes` | |
| CP-16 | Guardado | Guardar un modelo como `.joblib` y como `.pkl` | Se crea el fichero y se indica la ruta | + | `test_guardar_y_cargar` | |
| CP-17 | Carga de modelo | Cargar un modelo guardado | Confirmación y descripción, hiperparámetros y métricas | + | `test_describir_incluye_metodo_y_metricas` | |
| CP-18 | Carga de modelo | Cargar un fichero corrupto o de otro formato | Mensaje de error y opción de elegir otro archivo | − | `test_modelo_invalido`, `test_cargar_extension_no_soportada` | |
| CP-19 | Visualizador | Cargar CSV, elegir modelo y generar la previsión | Cuatro gráficas con las curvas real, programada, prevista y superpuestas | + | `test_prevision_cubre_toda_la_ventana_posible` | |
| CP-20 | Visualizador | Cambiar la granularidad de cada gráfica | La gráfica se redibuja con la granularidad elegida | + | `test_granularidades` | |
| CP-21 | Visualizador | Generar la previsión con un CSV de menos de 7 días | Mensaje de que faltan datos anteriores | − | `test_prevision_sin_historia_suficiente` | |
| CP-22 | Visualizador | Cargar un CSV sin columna `Programada` | Mensaje de error y la ventana sigue funcionando | − | `test_columna_programada_obligatoria` | |
