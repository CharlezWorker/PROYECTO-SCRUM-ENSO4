#Importación de datos de demanda desde ficheros CSV."""
import csv
import pandas as pd


class ErrorDatos(Exception):
    #Defino un error propio para mostrar mensajes claros cuando hay problemas con los datos
    pass

def detectar_dialecto(ruta):
    #Abro el archivo 
    with open(ruta, encoding="utf-8-sig", newline="") as fichero:
        #Leo una muestra inicial del archivo para analizar su formato
        muestra = fichero.read(8192)

    #Compruebo si el archivo contiene caracteres nulos
    if "\0" in muestra:
        raise ErrorDatos("Archivo corrupto")

    #Si he leído el máximo de caracteres, me quedo solo con las líneas completas
    if len(muestra) == 8192:
        muestra = muestra[: muestra.rfind("\n")]

    #Intento detectar automáticamente el separador utilizado en el CSV
    #Si no consigo identificarlo, muestro un error indicando que el formato no es válido.
    try:
        return csv.Sniffer().sniff(muestra, delimiters=",;\t|")
    except csv.Error as error:
        raise ErrorDatos("Formato de archivo inválido") from error


def importar_csv(ruta, col_fecha="Hora", col_valor="Real"):
    #Compruebo que el archivo que quiero importar tenga la extensión CSV
    if not str(ruta).lower().endswith(".csv"):
        raise ErrorDatos("Formato de archivo inválido: se esperaba un .csv")

    try:
        #Primero detecto el formato del archivo para conocer su separador
        dialecto = detectar_dialecto(ruta)

        #Leo el CSV
        datos = pd.read_csv(
            ruta,
            sep=dialecto.delimiter,
            quotechar=dialecto.quotechar or '"',
            encoding="utf-8-sig",
        )

    #Si no encuentro el archivo, muestro un error indicando su ruta
    except FileNotFoundError as error:
        raise ErrorDatos(f"No existe el archivo {ruta}") from error

    #Si hay problemas al leer el contenido o con su codificación, indico que el archivo puede estar corrupto
    except (UnicodeDecodeError, pd.errors.ParserError) as error:
        raise ErrorDatos("Archivo corrupto") from error

    #Compruebo que estén presentes las dos columnas que necesito
    for columna in (col_fecha, col_valor):
        if columna not in datos.columns:
            raise ErrorDatos(f"Falta la columna '{columna}'")
    #Compruebo que el archivo no esté vacío
    if datos.empty:
        raise ErrorDatos("El archivo no contiene datos")

    #Convierto los valores de la columna de fechas a formato fecha y hora.
    fechas = pd.to_datetime(datos[col_fecha], format="mixed", errors="coerce")

    #Compruebo que todas las fechas sean válidas antes de seguir trabajando
    if fechas.isna().any():
        raise ErrorDatos(f"Hay fechas inválidas en '{col_fecha}'")

    #Convierto los valores de demanda a formato numérico
    valores = pd.to_numeric(datos[col_valor], errors="coerce")

    #Compruebo que exista al menos un valor numérico en la columna de demanda
    if valores.isna().all():
        raise ErrorDatos(f"La columna '{col_valor}' no tiene valores numéricos")

    #Creo una nueva tabla con los valores de demanda y utilizo las fechas como índice
    tabla = pd.DataFrame({col_valor: valores.to_numpy()},
                         index=pd.DatetimeIndex(fechas, name=col_fecha))

    #Ordeno los registros cronológicamente para que las fechas estén en orden.
    tabla = tabla.sort_index()
    return tabla[~tabla.index.duplicated()]

