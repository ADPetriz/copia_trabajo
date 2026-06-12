# Ejercicio 5 - Actualización de registros en datasets

import csv
from commons.rutas import *

def buscar_registros(dataset: str,criterios: dict[str, str]) -> list[dict[str, str]]:
    """
    Busca registros que cumplan con múltiples condiciones simultáneamente.
    Args:
        dataset: Nombre del dataset ("inat", "xeno" o "iadiza").
        criterios: Diccionario con formato {columna: valor}.
    Returns:
        Una lista de diccionarios con los registros encontrados.
    """
    resultados = []

    ruta_dataset, separador = obtener_ruta_y_separador(dataset)

    with open(ruta_dataset, "r", encoding="utf-8", newline="") as archivo:
        lector = csv.DictReader(archivo, delimiter=separador)
        for registro in lector:
            cumple_criterios = all(registro.get(columna) == str(valor)for columna, valor in criterios.items())
            if cumple_criterios:
                resultados.append(registro)
    return resultados

def actualizar_registro(dataset: str, identificador: str,columna: str,nuevo_valor: str) -> bool:
    """
    Actualiza un campo de un registro identificado por occurrenceID.
    Args:
        identificador: Valor del occurrenceID del registro a modificar.
        columna: Nombre de la columna que se quiere actualizar.
        nuevo_valor: Nuevo valor para esa columna.
    Returns:
        True si encontró y actualizó el registro. False en caso contrario.
    """

    cambios = {columna: nuevo_valor}
    return actualizar_campos_registro(dataset, identificador,cambios)

def actualizar_multiples_campos(dataset: str, identificador: str,cambios: dict[str, str]) -> bool:
    """
    Actualiza múltiples campos de un registro identificado por occurrenceID.
    Args:
        dataset: Nombre del dataset ("inat", "xeno" o "iadiza").
        identificador: Valor del occurrenceID del registro a modificar.
        cambios: Diccionario con columnas y nuevos valores.
    Returns:
        True si encontró y actualizó el registro. False en caso contrario.
    """
    
    return actualizar_campos_registro(dataset,identificador,cambios)

def actualizar_campos_registro(dataset: str, identificador: str, cambios: dict[str, str]) -> bool:
    """
    Actualiza uno o más campos de un registro.
    Antes de escribir el archivo de salida, valida que las columnas existan
    y que los nuevos valores sean consistentes.
    Args:
        dataset: Nombre del dataset ("inat", "xeno" o "iadiza").
        identificador: Valor del occurrenceID del registro a modificar.
        cambios: Diccionario con columnas y valores nuevos.

    Returns:
        True si encontró y actualizó el registro. False en caso contrario.
    """
    registros = []
    encontrado = False
    ruta_entrada, ruta_salida, separador = obtener_rutas_y_separador(dataset)

    with open(ruta_entrada, "r", encoding="utf-8", newline="") as archivo_entrada:
        lector = csv.DictReader(archivo_entrada, delimiter=separador)
        columnas = lector.fieldnames
        validar_columnas(columnas, cambios)
        validar_cambios(cambios)
        for registro in lector:
            if str(registro["occurrenceID"]) == str(identificador):
                for columna, valor in cambios.items():
                    registro[columna] = valor
                encontrado = True
            registros.append(registro)
    if encontrado:
        escribir_registros(dataset, columnas, registros)
    return encontrado


def validar_columnas(columnas: list[str] | None,cambios: dict[str, str]) -> None:
    """
    Valida que el dataset tenga occurrenceID y las columnas a modificar.
    Args:
        columnas: Lista de columnas del dataset.
        cambios: Diccionario con las columnas que se quieren modificar.
    Raises:
        ValueError: Si falta occurrenceID o alguna columna a modificar.
    """
    if columnas is None:
        raise ValueError("El dataset no tiene encabezados.")
    if "occurrenceID" not in columnas:
        raise ValueError("El dataset no tiene la columna occurrenceID.")
    for columna in cambios:
        if columna not in columnas:
            raise ValueError(f"La columna '{columna}' no existe en el dataset.")


def validar_cambios(cambios: dict[str, str]) -> None:
    """
    Valida los valores nuevos antes de modificar el registro.
    Args:
        cambios: Diccionario con columnas y valores nuevos.
    Raises:
        ValueError: Si algún valor no es válido.
    """
    for columna, valor in cambios.items():
        if valor is None or str(valor).strip() == "":
            raise ValueError(f"El valor para la columna '{columna}' no puede estar vacío.")
        if columna in ["decimalLatitude", "latitudeDecimal"]:
            validar_latitud(valor)
        if columna in ["decimalLongitude", "longitudeDecimal"]:
            validar_longitud(valor)


def validar_latitud(valor: str) -> None:
    """
    Valida que la latitud sea numérica y esté entre -90 y 90.
    Args:
        valor: Valor de latitud a validar.
    Raises:
        ValueError: Si la latitud no es válida.
    """
    try:
        latitud = float(valor)
    except ValueError:
        raise ValueError("La latitud debe ser un número.")

    if latitud < -90 or latitud > 90:
        raise ValueError("La latitud debe estar entre -90 y 90.")


def validar_longitud(valor: str) -> None:
    """
    Valida que la longitud sea numérica y esté entre -180 y 180.
    Args:
        valor: Valor de longitud a validar.
    Raises:
        ValueError: Si la longitud no es válida.
    """
    try:
        longitud = float(valor)
    except ValueError:
        raise ValueError("La longitud debe ser un número.")
    if longitud < -180 or longitud > 180:
        raise ValueError("La longitud debe estar entre -180 y 180.")

def escribir_registros(dataset: str, columnas: list[str],registros: list[dict[str, str]]) -> None:
    """
    Escribe los registros en el archivo de salida.
    Args:
        ruta_salida: Ruta donde se guardará el archivo actualizado.
        columnas: Encabezados del archivo.
        registros: Lista de registros a escribir.
        separador: Delimitador del archivo.
    """
    ruta_entrada, ruta_salida, separador = obtener_rutas_y_separador(dataset)

    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta_salida, "w", encoding="utf-8", newline="") as archivo_salida:
        escritor = csv.DictWriter( archivo_salida,fieldnames=columnas,delimiter=separador)
        escritor.writeheader()
        escritor.writerows(registros)