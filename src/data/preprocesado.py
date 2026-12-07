#Detección y tratamiento de valores inexistentes."""
import numpy as np
import pandas as pd

from src.data.data import ErrorDatos


def completar_serie(tabla):
    #Devuelve la serie con todos sus pasos temporales (los ausentes, NaN)."""
    if len(tabla) < 2:
        raise ErrorDatos("No hay datos suficientes")
    paso = tabla.index.to_series().diff().mode()[0]
    rejilla = pd.date_range(tabla.index[0], tabla.index[-1], freq=paso)
    return tabla.iloc[:, 0].reindex(rejilla.union(tabla.index))


def tratar_faltantes(serie, metodo, ventana="1D", constante=None):
    #Aplica 'eliminar', 'media', 'mediana' o 'constante'."""
    if metodo == "eliminar":
        resultado = serie.dropna()
    elif metodo == "constante":
        if constante is None or not np.isfinite(constante):
            raise ErrorDatos("La constante no es válida")
        resultado = serie.fillna(constante)
    elif metodo in ("media", "mediana"):
        try:
            if pd.Timedelta(ventana) <= pd.Timedelta(0):
                raise ValueError
        except ValueError as error:
            raise ErrorDatos(f"Ventana inválida: {ventana}") from error
        movil = serie.rolling(ventana, center=True, min_periods=1)
        relleno = movil.mean() if metodo == "media" else movil.median()
        resultado = serie.fillna(relleno)
    else:
        raise ErrorDatos(f"Método desconocido: {metodo}")

    if resultado.isna().any():
        raise ErrorDatos("Quedan huecos: use una ventana mayor u otro método")
    return resultado