"""Modelos de previsión de demanda a corto y medio plazo."""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

from src.data.data import ErrorDatos

# Retardos en días. El menor marca hasta dónde se puede predecir.
HORIZONTES = {"corto": (1, 2, 7), "medio": (35, 42)}
ALGORITMOS = {
    "regresion_lineal": lambda: Ridge(),
    "boosting": lambda: HistGradientBoostingRegressor(random_state=0),
}


def crear_caracteristicas(serie, indice, retardos):
    """Características de paso temporal y de retardo para `indice`."""
    x = pd.DataFrame(index=indice)
    x["hora"] = indice.hour + indice.minute / 60
    x["dia_semana"] = indice.dayofweek
    x["mes"] = indice.month
    for dias in retardos:
        x[f"retardo_{dias}d"] = serie.reindex(indice - pd.Timedelta(days=dias)).to_numpy()
    return x


def metricas(real, prevista):
    error = real - prevista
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
    retardos = HORIZONTES[horizonte]
    x = crear_caracteristicas(entrenamiento, entrenamiento.index, retardos).dropna()
    if x.empty:
        raise ErrorDatos(
            f"El plazo {horizonte} necesita más de {max(retardos)} días de entrenamiento")
    y = entrenamiento.loc[x.index]
    modelo = ALGORITMOS[algoritmo]().fit(x, y)

    historia = pd.concat([entrenamiento, test])
    x_test = crear_caracteristicas(historia, test.index, retardos).dropna()
    if x_test.empty:
        raise ErrorDatos("No se puede evaluar: faltan datos previos al test")
    prediccion = pd.Series(modelo.predict(x_test), index=x_test.index)
    ajuste = pd.Series(modelo.predict(x), index=x.index)
    return modelo, metricas(y, ajuste), metricas(test.loc[x_test.index], prediccion)
