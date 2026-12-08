
"""Modelos de previsión de demanda a corto y medio plazo."""

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

from src.data.data import ErrorDatos


#dias anteriores que utilizaremos para hacer las predicciones
HORIZONTES = {"corto": (1, 2, 7), "medio": (35, 42)}

#modelos que podemos elegir para realizar las predicciones
ALGORITMOS = {
    "regresion_lineal": lambda: Ridge(),
    "boosting": lambda: HistGradientBoostingRegressor(random_state=0),
}


def crear_caracteristicas(serie, indice, retardos):
    """Características de paso temporal y de retardo para `indice`."""

    #creamos una tabla donde guardaremos los datos que necesita el modelo
    x = pd.DataFrame(index=indice)

    #añadimos info sobre la hora, el día de la semana y el mes
    x["hora"] = indice.hour + indice.minute / 60
    x["dia_semana"] = indice.day_of_week
    x["mes"] = indice.month

    #añadimos la demanda que hubo en los días anteriores 
    for dias in retardos:
        x[f"retardo_{dias}d"] = serie.reindex(indice - pd.Timedelta(days=dias)).to_numpy()

    return x


def metricas(real, prevista):

    #calculamos la diferencia entre los valores reales y los predichos para saber el error del modelo
    error = real - prevista

    #calculamos las tres medidas para comprobar cuanto se equivoca el modelo
    return {
        "MAE": float(error.abs().mean()),
        "RMSE": float(np.sqrt((error**2).mean())),
        "MAPE": float((error / real.replace(0, np.nan)).abs().mean() * 100),
    }


def entrenar_y_evaluar(entrenamiento, test, algoritmo, horizonte):
    """Ajusta solo con entrenamiento y mide el error en ambos conjuntos.

    En test, los retardos son observaciones reales anteriores al instante
    predicho (previsión repetida a 1 día, o a 35 días).
    """

    #elegimos los días anteriores que vamos a utilizar según el horizonte
    retardos = HORIZONTES[horizonte]

    #preparamos los datos de entrenamiento y quitamos las filas incompletas
    x = crear_caracteristicas(entrenamiento, entrenamiento.index, retardos).dropna()

    #comprobamos que haya suficientes datos para entrenar el modelo
    if x.empty:
        raise ErrorDatos(
            f"El plazo {horizonte} necesita más de {max(retardos)} días de entrenamiento")

    #obtenemos los valores que queremos que aprenda el modelo
    y = entrenamiento.loc[x.index]

    #creamos y entrenamos el modelo
    modelo = ALGORITMOS[algoritmo]().fit(x, y)

    #juntamos los datos de entrenamiento y test para tener todo el historial
    historia = pd.concat([entrenamiento, test])

    #preparamos los datos de test y eliminamos las filas incompletas
    x_test = crear_caracteristicas(historia, test.index, retardos).dropna()

    #comprobamos que haya datos suficientes para poder hacer predicciones
    if x_test.empty:
        raise ErrorDatos("No se puede evaluar: faltan datos previos al test")

    #hacemos las predicciones para los datos de test.
    prediccion = pd.Series(modelo.predict(x_test), index=x_test.index)

    #comprobamos como predice el modelo
    ajuste = pd.Series(modelo.predict(x), index=x.index)

    #devolvemos el modelo y los errores
    return modelo, metricas(y, ajuste), metricas(test.loc[x_test.index], prediccion)
