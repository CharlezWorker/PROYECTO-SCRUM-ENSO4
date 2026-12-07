#Carga y limpieza de las series de demanda
import pandas as pd

FRECUENCIA = "5min"


def cargar_csv(ruta, columna="Real"):
    #Leo el archivo CSV y convierto la columna Hora al formato de fecha y hora
    datos = pd.read_csv(ruta, parse_dates=["Hora"])

    #Compruebo que la columna que quiero utilizar existe en el archivo
    #Si no está, muestro un error para evitar trabajar con datos incorrectos
    if columna not in datos.columns:
        raise ValueError(f"El CSV no tiene la columna '{columna}'")

    #Establezco la columna Hora como índice y selecciono la columna de demanda
    #Después ordeno los datos cronológicamente para trabajar con ellos 
    serie = datos.set_index("Hora")[columna].sort_index()

    #Elimino las fechas repetidas y establezco intervalos de 5 minutos
    return serie[~serie.index.duplicated()].asfreq(FRECUENCIA)


def limpiar(serie, umbral=0.2):
    #Calculo la mediana de los valores cercanos utilizando una ventana de 13 datos
    mediana = serie.rolling(13, center=True, min_periods=1).median()

    #Comparo cada valor con la mediana y marco como huecos aquellos que se alejan más del porcentaje establecido en el umbral
    limpia = serie.where((serie - mediana).abs() <= umbral * mediana)
    return limpia.interpolate(limit=12, limit_area="inside")