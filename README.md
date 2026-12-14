# Previsión de demanda eléctrica

Aplicación en Python para crear, evaluar, guardar y cargar modelos de previsión de demanda
eléctrica a partir de ficheros CSV, y para contrastar la demanda real, la programada y la
prevista. Proyecto de Ingeniería de Software (GrIA, 2026-2027).

# Funcionalidades
- Importación de CSV con detección de separadores y mensajes de error.
- Preprocesado de valores inexistentes (eliminar, media, mediana o constante).
- Separación temporal en entrenamiento y test.
- Dos modelos (regresión lineal y boosting) a plazo corto y medio, con MAE, RMSE y MAPE.
- Guardado y carga de modelos (`.joblib` o `.pkl`) con su descripción e hiperparámetros.
- Visualizador con cuatro gráficas (real, programada, prevista y las tres juntas) y
  granularidad configurable.

# Instalación
Requisitos: Python 3.12 o superior (con Tkinter, incluido en el instalador de Windows).

```powershell
git clone https://github.com/CharlezWorker/PROYECTO-SCRUM-ENSO4.git
cd REPOSITORIO
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

# Uso
Ficheros de datos: CSV con las columnas `Hora`, `Real` y `Programada` (la demanda en MW cada 5 minutos).

# Consola
```powershell
python app.py
```
1. **Entrenar modelos**: indique la ruta del CSV, elija cómo tratar los valores inexistentes y
   confirme, escriba los días de test y entrenamiento, y guarde el modelo que quiera en `modelos_guardados/`.
2. **Cargar un modelo**: indique la ruta de un `.joblib` o `.pkl`; se muestran su descripción,
   hiperparámetros y métricas.

# Interfaz gráfica
```powershell
python app.py --gui
```
1. **Cargar CSV de demanda**.
2. **Modelo**: elija uno guardado o pulse *Examinar...*.
3. **Generar previsión**.
4. Cambie la **granularidad** de cada gráfica con su desplegable.

# Pruebas
```powershell
python -m pytest --cov=src --cov-report=term-missing
```
Las pruebas se ejecutan también en GitHub Actions. Plan e informe: `docs/plan_pruebas.md` y
`docs/informe_pruebas.md`. Notas para desarrolladores: `docs/notas_tecnicas.md`.

# Equipo
Carlos Daniel Tataje López (Scrum Master), Alicia Fernández García, Lía Calvar Silva y Sabela Costas Portabales.