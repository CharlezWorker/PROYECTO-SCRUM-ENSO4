import numpy as np
import pandas as pd
import pytest

from src.data.data import ErrorDatos
from src.data.demanda import GRANULARIDADES, agregar, cargar_demanda
from src.models.modelos import entrenar_y_evaluar
from src.models.persistencia import cargar_modelo, guardar_modelo
from src.models.prevision import prever


@pytest.fixture
def csv(tmp_path):
    indice = pd.date_range("2025-01-01", periods=20 * 288, freq="5min")
    real = 30000 + 5000 * np.sin(2 * np.pi * indice.hour / 24)
    tabla = pd.DataFrame({"Hora": indice.strftime("%Y-%m-%d %H:%M"),
                          "Real": real.round(), "Prevista": real.round(),
                          "Programada": (real * 1.01).round()})
    ruta = tmp_path / "d.csv"
    tabla.to_csv(ruta, index=False)
    return ruta


def test_cargar_demanda(csv):
    demanda = cargar_demanda(csv)
    assert list(demanda.columns) == ["Real", "Programada"]
    assert len(demanda) == 20 * 288


def test_columna_programada_obligatoria(tmp_path):
    ruta = tmp_path / "d.csv"
    ruta.write_text("Hora,Real\n2025-01-01 00:00,1\n2025-01-01 00:05,2\n")
    with pytest.raises(ErrorDatos):
        cargar_demanda(ruta)


@pytest.mark.parametrize("nombre,regla", GRANULARIDADES.items())
def test_granularidades(csv, nombre, regla):
    serie = cargar_demanda(csv)["Real"]
    resultado = agregar(serie, regla)
    assert len(resultado) <= len(serie)
    assert resultado.mean() == pytest.approx(serie.mean(), rel=0.01)


def test_prevision_cubre_toda_la_ventana_posible(csv, tmp_path):
    real = cargar_demanda(csv)["Real"]
    modelo, _, error = entrenar_y_evaluar(real.iloc[:-3 * 288], real.iloc[-3 * 288:],
                                          "regresion_lineal", "corto")
    ruta = guardar_modelo(tmp_path / "m", modelo, "regresion_lineal", "corto", error)
    prevista = prever(cargar_modelo(ruta), real)
    assert prevista.index[0] == real.index[7 * 288]
    assert prevista.index[-1] == real.index[-1]


def test_prevision_sin_historia_suficiente(csv, tmp_path):
    real = cargar_demanda(csv)["Real"].iloc[: 3 * 288]
    modelo, _, error = entrenar_y_evaluar(
        cargar_demanda(csv)["Real"].iloc[:-288], cargar_demanda(csv)["Real"].iloc[-288:],
        "regresion_lineal", "corto")
    ruta = guardar_modelo(tmp_path / "m", modelo, "regresion_lineal", "corto", error)
    with pytest.raises(ErrorDatos):
        prever(cargar_modelo(ruta), real)