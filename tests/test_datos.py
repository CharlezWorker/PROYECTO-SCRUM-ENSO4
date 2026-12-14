"""Casos negativos y límite de importación, preprocesado y separación (#20)."""
import numpy as np
import pandas as pd
import pytest

from src.data.data import ErrorDatos, importar_csv
from src.data.preprocesado import completar_serie, tratar_faltantes
from src.data.separacion import separar


def escribir(tmp_path, texto, nombre="d.csv"):
    ruta = tmp_path / nombre
    ruta.write_text(texto)
    return ruta


@pytest.fixture
def serie():
    indice = pd.date_range("2025-01-01", periods=30 * 24, freq="h")
    return pd.Series(100.0 + np.arange(len(indice)) % 24, index=indice)


#Importo el csv
def test_importar_extension_incorrecta(tmp_path):
    with pytest.raises(ErrorDatos, match="csv"):
        importar_csv(escribir(tmp_path, "a,b\n1,2\n", "d.txt"))


def test_importar_archivo_inexistente(tmp_path):
    with pytest.raises(ErrorDatos):
        importar_csv(tmp_path / "no_existe.csv")


def test_importar_falta_columna(tmp_path):
    ruta = escribir(tmp_path, "Hora,Otra\n2025-01-01 00:00,1\n2025-01-01 00:05,2\n")
    with pytest.raises(ErrorDatos, match="Falta la columna"):
        importar_csv(ruta)


def test_importar_solo_cabecera(tmp_path):
    with pytest.raises(ErrorDatos):
        importar_csv(escribir(tmp_path, "Hora,Real\n"))


def test_importar_fechas_invalidas(tmp_path):
    ruta = escribir(tmp_path, "Hora,Real\nayer,1\n2025-01-01 00:05,2\n")
    with pytest.raises(ErrorDatos, match="fechas"):
        importar_csv(ruta)


def test_importar_valores_no_numericos(tmp_path):
    ruta = escribir(tmp_path, "Hora,Real\n2025-01-01 00:00,a\n2025-01-01 00:05,b\n")
    with pytest.raises(ErrorDatos, match="numéricos"):
        importar_csv(ruta)


def test_importar_ordena_y_quita_duplicados(tmp_path):
    ruta = escribir(tmp_path, "Hora,Real\n2025-01-01 00:05,2\n"
                              "2025-01-01 00:00,1\n2025-01-01 00:00,9\n")
    tabla = importar_csv(ruta)
    assert list(tabla["Real"]) == [1, 2]


#Hago el preprocesado
def test_completar_serie_con_una_fila():
    tabla = pd.DataFrame({"Real": [1]}, index=pd.to_datetime(["2025-01-01"]))
    with pytest.raises(ErrorDatos):
        completar_serie(tabla)


def test_eliminar_quita_los_nan(serie):
    serie.iloc[3] = np.nan
    assert len(tratar_faltantes(serie, "eliminar")) == len(serie) - 1


def test_constante_rellena_con_el_valor(serie):
    serie.iloc[3] = np.nan
    assert tratar_faltantes(serie, "constante", constante=7.0).iloc[3] == 7.0


@pytest.mark.parametrize("constante", [None, np.nan, np.inf])
def test_constante_invalida(serie, constante):
    with pytest.raises(ErrorDatos):
        tratar_faltantes(serie, "constante", constante=constante)


def test_metodo_desconocido(serie):
    with pytest.raises(ErrorDatos, match="desconocido"):
        tratar_faltantes(serie, "magia")


def test_ventana_cero(serie):
    with pytest.raises(ErrorDatos):
        tratar_faltantes(serie, "mediana", ventana="0D")


def test_hueco_mayor_que_la_ventana(serie):
    serie.iloc[100:200] = np.nan
    with pytest.raises(ErrorDatos, match="huecos"):
        tratar_faltantes(serie, "media", ventana="1h")


#Hago la separación de entrenamiento y test
@pytest.mark.parametrize("test,entrenamiento", [(0, None), (-5, None), (5, 0)])
def test_separar_ventanas_no_positivas(serie, test, entrenamiento):
    with pytest.raises(ErrorDatos):
        separar(serie, test, entrenamiento)


def test_separar_test_igual_a_todo(serie):
    with pytest.raises(ErrorDatos, match="insuficientes"):
        separar(serie, 30)


def test_separar_limita_el_entrenamiento(serie):
    entrenamiento, test = separar(serie, 5, 10)
    assert len(test) == 5 * 24 and len(entrenamiento) == 10 * 24
    assert entrenamiento.index.max() < test.index.min()