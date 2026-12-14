"""Carga y agregación de las curvas de demanda real y programada."""
import pandas as pd

from src.data.data import importar_csv
from src.data.preprocesado import completar_serie

GRANULARIDADES = {
    "Original (5 min)": None,
    "15 minutos": "15min",
    "30 minutos": "30min",
    "1 hora": "1h",
    "1 día": "1D",
    "1 semana": "1W",
}

def cargar_demanda(ruta):
    """Devuelve un DataFrame con las columnas Real y Programada.

    Los instantes sin dato quedan como NaN: no se inventan valores.
    """
    real = completar_serie(importar_csv(ruta, col_valor="Real"))
    programada = completar_serie(importar_csv(ruta, col_valor="Programada"))
    return pd.DataFrame({"Real": real, "Programada": programada})

def agregar(serie, regla):
    """Promedia la serie en intervalos de `regla` (None: sin cambios)."""
    if regla is None:
        return serie
    return serie.resample(regla).mean()