#Carga y limpieza de las series de demanda."""
import pandas as pd

FRECUENCIA = "5min"


def cargar_csv(ruta, columna="Real"):
    #Devuelve la serie de `columna` indexada por fecha, cada 5 minutos."""
    datos = pd.read_csv(ruta, parse_dates=["Hora"])
    if columna not in datos.columns:
        raise ValueError(f"El CSV no tiene la columna '{columna}'")
    serie = datos.set_index("Hora")[columna].sort_index()
    return serie[~serie.index.duplicated()].asfreq(FRECUENCIA)


def limpiar(serie, umbral=0.2):
    #Marca como hueco lo que se aleja más de `umbral` de la mediana de 1 h.
    #Los huecos cortos (hasta 1 h) se interpolan; los largos quedan como NaN.
    mediana = serie.rolling(13, center=True, min_periods=1).median()
    limpia = serie.where((serie - mediana).abs() <= umbral * mediana)
    return limpia.interpolate(limit=12, limit_area="inside")