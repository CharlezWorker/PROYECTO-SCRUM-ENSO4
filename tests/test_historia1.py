import numpy as np
import pandas as pd
import pytest

from src.data.data import ErrorDatos, importar_csv
from src.data.preprocesado import completar_serie, tratar_faltantes
from src.data.separacion import separar
from src.models.modelos import ALGORITMOS, entrenar_y_evaluar


@pytest.fixture
def serie():
    indice = pd.date_range("2025-01-01", periods=60 * 24, freq="h")
    return pd.Series(100 + 10 * np.sin(2 * np.pi * indice.hour / 24), index=indice)


def test_importa_punto_y_coma_y_texto_entrecomillado(tmp_path):
    ruta = tmp_path / "d.csv"
    ruta.write_text('"Hora";"Real"\n"2025-01-01 00:00";"5"\n"2025-01-01 00:05";""\n')
    tabla = importar_csv(ruta)
    assert tabla["Real"].iloc[0] == 5 and tabla["Real"].isna().sum() == 1


@pytest.mark.parametrize("contenido", [b"\x00\x01\x02", b"", b"a,b\n1,2\n"])
def test_archivo_invalido(tmp_path, contenido):
    ruta = tmp_path / "d.csv"
    ruta.write_bytes(contenido)
    with pytest.raises(ErrorDatos):
        importar_csv(ruta)


def test_detecta_pasos_ausentes():
    indice = pd.to_datetime(["2025-01-01 00:00", "2025-01-01 00:05",
                             "2025-01-01 00:10", "2025-01-01 00:20"])
    assert completar_serie(pd.DataFrame({"Real": [1, 2, 3, 4]}, indice)).isna().sum() == 1


@pytest.mark.parametrize("metodo", ["eliminar", "media", "mediana", "constante"])
def test_tratamientos(serie, metodo):
    serie.iloc[10] = np.nan
    assert not tratar_faltantes(serie, metodo, constante=0.0).isna().any()


def test_ventana_invalida(serie):
    with pytest.raises(ErrorDatos):
        tratar_faltantes(serie, "media", ventana="abc")


def test_separacion_ordenada_y_disjunta(serie):
    entrenamiento, test = separar(serie, 10)
    assert len(test) == 240 and len(entrenamiento) == 1200
    assert entrenamiento.index.max() < test.index.min()


def test_separacion_sin_datos_suficientes(serie):
    with pytest.raises(ErrorDatos):
        separar(serie, 30, 365)


@pytest.mark.parametrize("algoritmo", ALGORITMOS)
def test_modelos(serie, algoritmo):
    _, _, error = entrenar_y_evaluar(*separar(serie, 7), algoritmo, "corto")
    assert error["MAPE"] < 1
