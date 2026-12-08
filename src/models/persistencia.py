"""Guardado y carga de modelos predictivos (historia #2)."""
from datetime import datetime
from pathlib import Path

import pickle

import joblib

from src.data.data import ErrorDatos

CLAVES = {"modelo", "algoritmo", "horizonte", "metricas", "fecha",
          "paso", "variable"}


def guardar_modelo(ruta, modelo, algoritmo, horizonte, metricas,
                   paso="5 minutos", variable="Real"):
    """Guarda el modelo y sus datos en .joblib (por defecto) o .pkl."""
    ruta = Path(ruta)
    if ruta.suffix not in (".pkl", ".joblib"):
        ruta = ruta.with_name(ruta.name + ".joblib")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    info = {"modelo": modelo, "algoritmo": algoritmo, "horizonte": horizonte,
            "metricas": metricas, "paso": paso, "variable": variable,
            "fecha": datetime.now().isoformat(timespec="seconds")}
    if ruta.suffix == ".pkl":
        with open(ruta, "wb") as fichero:
            pickle.dump(info, fichero)
    else:
        joblib.dump(info, ruta)
    return ruta


def cargar_modelo(ruta):
    """Carga un .pkl o .joblib.

    Abrir solo ficheros propios: al cargarlos se puede ejecutar código.
    """
    if Path(ruta).suffix not in (".pkl", ".joblib"):
        raise ErrorDatos("Formato inválido: se esperaba .pkl o .joblib")
    if not Path(ruta).is_file():
        raise ErrorDatos(f"No existe el modelo {ruta}")
    try:
        # joblib también lee los ficheros creados con pickle
        info = joblib.load(ruta)
    except Exception as error:  # un fichero dañado lanza errores muy variados
        raise ErrorDatos("El fichero del modelo está corrupto") from error
    if not isinstance(info, dict) or not CLAVES <= info.keys():
        raise ErrorDatos("El fichero no contiene un modelo válido")
    return info

def describir(info):
    """Texto con la descripción, el método, los hiperparámetros y las métricas."""
    modelo = info["modelo"]
    lineas = [
        f"Descripción: previsión de demanda eléctrica a {info['horizonte']} plazo",
        f"  Variable observada: {info['variable']} (MW)",
        f"  Paso temporal: {info['paso']}",
        f"  Guardado el: {info['fecha']}",
        f"Método: {info['algoritmo']} ({type(modelo).__name__})",
        f"  Características: {', '.join(getattr(modelo, 'feature_names_in_', []))}",
        "Hiperparámetros:",
        *[f"  {n} = {v}" for n, v in modelo.get_params().items()],
        "Métricas en test:",
        *[f"  {n} = {v:.2f}" for n, v in info["metricas"].items()],
    ]
    return "\n".join(lineas)