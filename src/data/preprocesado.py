#Detección y tratamiento de valores inexistentes
import numpy as np
import pandas as pd

from src.data.data import ErrorDatos


def completar_serie(tabla):
    #Compruebo que tengo al menos dos datos
    if len(tabla) < 2:
        raise ErrorDatos("No hay datos suficientes")

    #Calculo el intervalo de tiempo que más se repite entre los registros
    paso = tabla.index.to_series().diff().mode()[0]

    #Creo una secuencia de fechas desde el primer dato hasta el último, respetando el intervalo temporal
    rejilla = pd.date_range(tabla.index[0], tabla.index[-1], freq=paso)

    #Reorganizo la serie para incluir todos los pasos temporales
    return tabla.iloc[:, 0].reindex(rejilla.union(tabla.index))

def tratar_faltantes(serie, metodo, ventana="1D", constante=None):
    #Selecciono el método que quiero utilizar para tratar los valores que faltan
    if metodo == "eliminar":
        #Elimino directamente los registros que contienen valores inexistentes
        resultado = serie.dropna()

    elif metodo == "constante":
        #Compruebo que la constante que voy a utilizar sea válida
        if constante is None or not np.isfinite(constante):
            raise ErrorDatos("La constante no es válida")

        #Sustituyo los valores que faltan por la constante indicada
        resultado = serie.fillna(constante)

    elif metodo in ("media", "mediana"):
        #Compruebo que la ventana temporal tenga una duración válida y positiva
        try:
            if pd.Timedelta(ventana) <= pd.Timedelta(0):
                raise ValueError
        except ValueError as error:
            raise ErrorDatos(f"Ventana inválida: {ventana}") from error

        #Calculo una ventana móvil para obtener valores de referencia
        movil = serie.rolling(ventana, center=True, min_periods=1)

        #Calculo la media o la mediana de esa ventana según el método elegido
        relleno = movil.mean() if metodo == "media" else movil.median()

        #Sustituyo los valores inexistentes por los valores calculados
        resultado = serie.fillna(relleno)

    else:
        #Si el método indicado no está entre los disponibles, muestro un error
        raise ErrorDatos(f"Método desconocido: {metodo}")

    #Compruebo que no queden valores inexistentes después del tratamiento
    if resultado.isna().any():
        raise ErrorDatos("Quedan huecos: use una ventana mayor u otro método")

    return resultado
