"""Menú de consola del subsistema de previsión."""
from src.data.data import ErrorDatos, importar_csv
from src.data.preprocesado import completar_serie, tratar_faltantes
from src.data.separacion import separar
from src.models.modelos import ALGORITMOS, HORIZONTES, entrenar_y_evaluar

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
    for horizonte in HORIZONTES:
        for algoritmo in ALGORITMOS:
            try:
                _, error_ent, error_test = entrenar_y_evaluar(
                    entrenamiento, test, algoritmo, horizonte)
            except ErrorDatos as error:
                print(f"ERROR: {error}")
                continue
            print(f"\n{algoritmo} ({horizonte} plazo)")
            for nombre, valores in (("entrenamiento", error_ent), ("test", error_test)):
                print(f"  {nombre:<14}" + "  ".join(
                    f"{m}={v:.2f}" for m, v in valores.items()))


def ejecutar():
    serie = preprocesar(cargar())
    partes = dividir(serie)
    while partes is None:
        if input("¿Probar con otras ventanas? (s/n): ").strip().lower() != "s":
            return
        partes = dividir(serie)
    modelar(*partes)
