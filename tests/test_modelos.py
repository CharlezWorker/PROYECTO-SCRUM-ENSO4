#Pruebas de modelos, métricas y persistencia 
import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import Ridge

from src.data.data import ErrorDatos
from src.models.modelos import entrenar_y_evaluar, metricas
from src.models.persistencia import cargar_modelo, describir, guardar_modelo


@pytest.fixture
def serie():
    indice = pd.date_range("2025-01-01", periods=15 * 24, freq="h")
    return pd.Series(100 + 10 * np.sin(2 * np.pi * indice.hour / 24), index=indice)


def test_metricas_valores_conocidos():
    real = pd.Series([100.0, 200.0])
    resultado = metricas(real, pd.Series([110.0, 180.0]))
    assert resultado["MAE"] == pytest.approx(15)
    assert resultado["RMSE"] == pytest.approx(np.sqrt(250))
    assert resultado["MAPE"] == pytest.approx(10)


def test_metricas_prevision_perfecta():
    real = pd.Series([1.0, 2.0, 3.0])
    assert metricas(real, real) == {"MAE": 0, "RMSE": 0, "MAPE": 0}


def test_medio_plazo_sin_datos_suficientes(serie):
    with pytest.raises(ErrorDatos):
        entrenar_y_evaluar(serie.iloc[:-48], serie.iloc[-48:], "boosting", "medio")


def test_entrenar_devuelve_metricas_de_ambos_conjuntos(serie):
    modelo, error_ent, error_test = entrenar_y_evaluar(
        serie.iloc[:-72], serie.iloc[-72:], "regresion_lineal", "corto")
    assert hasattr(modelo, "predict")
    assert set(error_ent) == set(error_test) == {"MAE", "RMSE", "MAPE"}


def test_cargar_extension_no_soportada(tmp_path):
    ruta = tmp_path / "modelo.txt"
    ruta.write_text("x")
    with pytest.raises(ErrorDatos, match="Formato"):
        cargar_modelo(ruta)


def test_cargar_diccionario_incompleto(tmp_path):
    import joblib
    ruta = tmp_path / "m.joblib"
    joblib.dump({"modelo": Ridge()}, ruta)
    with pytest.raises(ErrorDatos, match="válido"):
        cargar_modelo(ruta)


def test_guardar_crea_la_carpeta_y_la_extension(tmp_path):
    ruta = guardar_modelo(tmp_path / "nueva" / "m", Ridge(), "regresion_lineal",
                          "corto", {})
    assert ruta.suffix == ".joblib" and ruta.is_file()


def test_describir_incluye_metodo_y_metricas(tmp_path):
    ruta = guardar_modelo(tmp_path / "m", Ridge(), "regresion_lineal", "corto",
                          {"MAPE": 2.5})
    texto = describir(cargar_modelo(ruta))
    for esperado in ("regresion_lineal", "Ridge", "MAPE = 2.50", "Paso temporal"):
        assert esperado in texto