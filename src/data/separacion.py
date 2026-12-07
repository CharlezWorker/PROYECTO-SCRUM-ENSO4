"""Separación temporal en entrenamiento y test (nunca aleatoria)."""
import pandas as pd

from src.data.data import ErrorDatos


def separar(serie, dias_test, dias_entrenamiento=None):
    """Test: los últimos `dias_test`. Entrenamiento: lo anterior.

    Si `dias_entrenamiento` es None se usan todos los datos anteriores.
    """
    if dias_test <= 0 or (dias_entrenamiento is not None
                          and dias_entrenamiento <= 0):
        raise ErrorDatos("Las ventanas deben ser mayores que cero")
    paso = serie.index.to_series().diff().mode()[0]
    fin = serie.index[-1] + paso
    disponibles = (fin - serie.index[0]) / pd.Timedelta(days=1)
    pedidos = dias_test + (dias_entrenamiento or 0)
    if pedidos > disponibles or dias_test >= disponibles:
        raise ErrorDatos(
            f"Datos insuficientes: hay {disponibles:.0f} días y las "
            f"ventanas necesitan más")
    corte = fin - pd.Timedelta(days=dias_test)
    entrenamiento = serie[serie.index < corte]
    if dias_entrenamiento is not None:
        inicio = corte - pd.Timedelta(days=dias_entrenamiento)
        entrenamiento = entrenamiento[entrenamiento.index >= inicio]
    test = serie[serie.index >= corte]
    if entrenamiento.empty or test.empty:
        raise ErrorDatos("Alguna de las ventanas queda vacía")
    return entrenamiento, test
