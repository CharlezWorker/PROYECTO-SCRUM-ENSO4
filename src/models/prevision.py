#Generación de la curva de demanda prevista con un modelo ya entrenado
import pandas as pd

from src.data.data import ErrorDatos
from src.models.modelos import HORIZONTES, crear_caracteristicas


def prever(info, real):
    """Predice la demanda en los instantes de `real` con el modelo `info`.

    `info` es el diccionario devuelto por cargar_modelo. El modelo usa la
    demanda real de días anteriores, así que no hay previsión en los primeros
    días de la ventana (7 días en el plazo corto, 42 en el medio).
    """
    retardos = HORIZONTES[info["horizonte"]]
    x = crear_caracteristicas(real, real.index, retardos).dropna()
    if x.empty:
        raise ErrorDatos(
            f"Este modelo necesita más de {max(retardos)} días de datos "
            f"reales anteriores y el archivo no los tiene")
    return pd.Series(info["modelo"].predict(x), index=x.index, name="Prevista")