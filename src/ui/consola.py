"""Menú de consola del subsistema de previsión."""
from src.data.data import ErrorDatos, importar_csv
from src.data.preprocesado import completar_serie, tratar_faltantes
from src.data.separacion import separar
from src.models.modelos import (ALGORITMOS, HORIZONTES, entrenar_y_evaluar)
from src.models.persistencia import cargar_modelo, describir, guardar_modelo

METODOS = {"1": "eliminar", "2": "media", "3": "mediana", "4": "constante"}


def cargar():
    while True:
        ruta = input("Ruta del CSV: ").strip().strip('"')
        try:
            tabla = importar_csv(ruta)
            print("\nPrimeras filas:\n", tabla.head(), sep="")
            return completar_serie(tabla)
        except (ErrorDatos, OSError) as error:
            print(f"ERROR: {error}")


def preprocesar(serie):
    faltan = int(serie.isna().sum())
    print(f"\nAVISO: {faltan} valores inexistentes de {len(serie)}")
    if not faltan:
        print("Preprocesado completado con éxito (no había nada que tratar).")
        return serie
    while True:
        print("1) Eliminar filas  2) Media de ventana  "
              "3) Mediana de ventana  4) Valor constante")
        metodo = METODOS.get(input("Opción: ").strip())
        if metodo is None:
            print("ERROR: opción no válida")
            continue
        try:
            opciones = {}
            if metodo in ("media", "mediana"):
                opciones["ventana"] = input("Ventana (p. ej. 1D, 7D): ").strip()
            if metodo == "constante":
                opciones["constante"] = float(input("Constante: "))
            if input("¿Aplicar los cambios? (s/n): ").strip().lower() != "s":
                continue
            resultado = tratar_faltantes(serie, metodo, **opciones)
        except (ErrorDatos, ValueError) as error:
            print(f"ERROR: {error}")
            continue
        print("Preprocesado completado con éxito.")
        return resultado


def dividir(serie):
    """Devuelve (entrenamiento, test), o None si no hay datos suficientes."""
    try:
        dias_test = int(input("\nDías de test (p. ej. 30): "))
        texto = input("Días de entrenamiento (Intro = todos los anteriores): ").strip()
        entrenamiento, test = separar(serie, dias_test, int(texto) if texto else None)
    except (ErrorDatos, ValueError) as error:
        print(f"ERROR: {error}. Separación cancelada.")
        return None
    print(f"Separación correcta: {len(entrenamiento)} filas de entrenamiento "
          f"y {len(test)} de test.")
    return entrenamiento, test


def modelar(entrenamiento, test):
    """Entrena, muestra los errores y devuelve los modelos creados."""
    creados = []
    for horizonte in HORIZONTES:
        for algoritmo in ALGORITMOS:
            try:
                modelo, error_ent, error_test = entrenar_y_evaluar(
                    entrenamiento, test, algoritmo, horizonte)
            except ErrorDatos as error:
                print(f"ERROR: {error}")
                continue
            print(f"\n{algoritmo} ({horizonte} plazo)")
            for nombre, valores in (("entrenamiento", error_ent), ("test", error_test)):
                print(f"  {nombre:<14}" + "  ".join(
                    f"{m}={v:.2f}" for m, v in valores.items()))
            creados.append((modelo, algoritmo, horizonte, error_test))
    return creados


def guardar(creados):
    while creados:
        print()
        for numero, (_, algoritmo, horizonte, error) in enumerate(creados, 1):
            print(f"{numero}) {algoritmo} ({horizonte} plazo) MAPE={error['MAPE']:.2f}")
        texto = input("Número del modelo a guardar (Intro = salir): ").strip()
        if not texto:
            return
        try:
            if not 1 <= int(texto) <= len(creados):
                raise ValueError
            nombre = input("Nombre del fichero: ").strip()
            if not nombre:
                raise ValueError
            ruta = guardar_modelo(f"modelos_guardados/{nombre}", *creados[int(texto) - 1])
        except (ValueError, OSError):
            print("ERROR: no se ha podido guardar, revise el número y el nombre")
            continue
        print(f"Modelo guardado en {ruta}")


def usar_guardado():
    """Opción "Cargar Modelo": permite reintentar si el fichero no es válido."""
    while True:
        ruta = input("Ruta del modelo (.pkl o .joblib): ").strip().strip('"')
        try:
            texto = describir(cargar_modelo(ruta))
        except (ErrorDatos, AttributeError, KeyError, TypeError, ValueError) as error:
            print(f"ERROR: {error}")
            if input("¿Cargar otro archivo? (s/n): ").strip().lower() != "s":
                return
            continue
        print("\nModelo recuperado con éxito.\n" + texto)
        return


def entrenar_nuevos():
    serie = preprocesar(cargar())
    partes = dividir(serie)
    while partes is None:
        if input("¿Probar con otras ventanas? (s/n): ").strip().lower() != "s":
            return
        partes = dividir(serie)
    guardar(modelar(*partes))


def ejecutar():
    acciones = {"1": entrenar_nuevos, "2": usar_guardado}
    while True:
        print("\n1) Entrenar modelos  2) Cargar un modelo  3) Salir")
        opcion = input("Opción: ").strip()
        if opcion == "3":
            return
        if opcion in acciones:
            acciones[opcion]()
        else:
            print("ERROR: opción no válida")