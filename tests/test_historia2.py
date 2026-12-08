import pytest
from sklearn.linear_model import Ridge

from src.data.data import ErrorDatos
from src.models.persistencia import cargar_modelo, describir, guardar_modelo


@pytest.mark.parametrize("nombre", ["m.pkl", "m.joblib"])
def test_guardar_y_cargar(tmp_path, nombre):
    modelo = Ridge().fit([[1], [2]], [1, 2])
    ruta = guardar_modelo(tmp_path / nombre, modelo, "regresion_lineal",
                          "corto", {"MAPE": 1.0})
    info = cargar_modelo(ruta)
    assert info["modelo"].predict([[3]]) == pytest.approx(modelo.predict([[3]]))
    assert "alpha = 1.0" in describir(info)


@pytest.mark.parametrize("contenido", [None, b"basura"])
def test_modelo_invalido(tmp_path, contenido):
    ruta = tmp_path / "m.joblib"
    if contenido:
        ruta.write_bytes(contenido)
    with pytest.raises(ErrorDatos):
        cargar_modelo(ruta)
