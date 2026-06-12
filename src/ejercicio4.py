"""
ejercicio4.py
=============
Módulo que agrupa las funciones de los ejercicios 4A a 4G relacionadas con
la gestión de registros de biodiversidad (IADIZA, iNaturalist, Xeno-canto).
"""

import csv
from pathlib import Path
from commons.rutas import *

from ejercicio3 import latitud_valida, longitud_valida, verificar_fecha, country_code_es_valido
from ejercicio7 import registrar_operacion

# =============================================================================
# EJERCICIO 4A — Crear registro sin campos ID
# =============================================================================

def crear_registro_sin_id(fila: dict[str, str], campos_id: list[str]) -> dict[str, str]:
    """
    Crea un nuevo registro copiando todos los campos de una fila,
    excepto los que funcionan como identificadores.

    Args:
        fila (dict[str, str]): Fila del dataset como diccionario campo→valor.
        campos_id (list[str]): Nombres de los campos a excluir (IDs).

    Returns:
        dict[str, str]: Nuevo registro sin los campos ID.
    """
    return {campo: valor for campo, valor in fila.items() if campo not in campos_id}


def crear_registro_iadiza(fila: dict[str, str]) -> dict[str, str]:
    """
    Crea un registro del dataset IADIZA excluyendo sus campos ID.

    Args:
        fila (dict[str, str]): Fila del dataset IADIZA.

    Returns:
        dict[str, str]: Registro sin los campos 'id', 'occurrenceID' y 'catalogNumber'.
    """
    campos_id = ["id", "occurrenceID", "catalogNumber"]
    return crear_registro_sin_id(fila, campos_id)


def crear_registro_inat(fila: dict[str, str]) -> dict[str, str]:
    """
    Crea un registro del dataset iNaturalist excluyendo sus campos ID.

    Args:
        fila (dict[str, str]): Fila del dataset iNaturalist.

    Returns:
        dict[str, str]: Registro sin los campos 'id', 'occurrenceID' y 'catalogNumber'.
    """
    campos_id = ["id", "occurrenceID", "catalogNumber"]
    return crear_registro_sin_id(fila, campos_id)


def crear_registro_xeno(fila: dict[str, str]) -> dict[str, str]:
    """
    Crea un registro del dataset Xeno-canto excluyendo sus campos ID.

    Args:
        fila (dict[str, str]): Fila del dataset Xeno-canto.

    Returns:
        dict[str, str]: Registro sin los campos 'id', 'CoreId',
                        'associatedObservationReference' e 'Identifier'.
    """
    campos_id = ["id", "CoreId", "associatedObservationReference", "Identifier"]
    return crear_registro_sin_id(fila, campos_id)


# =============================================================================
# EJERCICIO 4B — Crear registro vacío
# =============================================================================

def crear_registro_vacio(columnas: list[str], campos_id: list[str]) -> dict[str, None]:
    """
    Crea un registro vacío (todos los valores en None) a partir de una lista
    de columnas, excluyendo los campos que funcionan como identificadores.

    Args:
        columnas (list[str]): Lista de nombres de columnas del dataset.
        campos_id (list[str]): Nombres de los campos a excluir (IDs).

    Returns:
        dict[str, None]: Registro con las columnas relevantes seteadas en None.
    """
    return {col: None for col in columnas if col not in campos_id}


def registro_vacio_iadiza(columnas: list[str]) -> dict[str, None]:
    """
    Crea un registro vacío para el dataset IADIZA.

    Args:
        columnas (list[str]): Lista de columnas del dataset.

    Returns:
        dict[str, None]: Registro vacío sin los campos ID de IADIZA.
    """
    campos_id = ["id", "occurrenceID", "catalogNumber"]
    return crear_registro_vacio(columnas, campos_id)


def registro_vacio_inat(columnas: list[str]) -> dict[str, None]:
    """
    Crea un registro vacío para el dataset iNaturalist.

    Args:
        columnas (list[str]): Lista de columnas del dataset.

    Returns:
        dict[str, None]: Registro vacío sin los campos ID de iNaturalist.
    """
    campos_id = ["id", "occurrenceID", "catalogNumber"]
    return crear_registro_vacio(columnas, campos_id)


def registro_vacio_xeno(columnas: list[str]) -> dict[str, None]:
    """
    Crea un registro vacío para el dataset Xeno-canto.

    Args:
        columnas (list[str]): Lista de columnas del dataset.

    Returns:
        dict[str, None]: Registro vacío sin los campos ID de Xeno-canto.
    """
    campos_id = ["id", "CoreId", "associatedObservationReference", "Identifier"]
    return crear_registro_vacio(columnas, campos_id)


# =============================================================================
# EJERCICIO 4C — Validar registro
# =============================================================================

_CAMPOS_FECHA: list[str] = ["eventDate", "modified", "year"]


def validar_registro(registro: dict[str, str], columnas_originales: list[str]) -> bool:
    """
    Valida que un registro cumpla con los criterios de calidad de datos:
    coordenadas dentro de rango, fechas con formato válido y código de país correcto.

    Reutiliza las funciones del ejercicio 3:
        - latitud_valida / longitud_valida  (ejercicio 3A/3I)
        - verificar_fecha                   (ejercicio 3C)
        - country_code_es_valido            (ejercicio 3E)

    Args:
        registro (dict[str, str]): Registro a validar con sus campos y valores.
        columnas_originales (list[str]): Columnas esperadas del dataset (sin IDs).

    Returns:
        bool: True si el registro es válido, False en caso contrario.
    """
    columnas_registro = list(registro.keys())

    # Verificamos que el registro tenga la misma cantidad y las mismas columnas que el dataset
    if len(columnas_registro) != len(columnas_originales):
        return False

    if set(columnas_registro) != set(columnas_originales):
        return False

    # Detectar nombre de columnas de coordenadas según el dataset
    if "decimalLatitude" in registro:
        col_lat, col_lon = "decimalLatitude", "decimalLongitude"
    else:
        col_lat, col_lon = "latitudeDecimal", "longitudeDecimal"

    if not latitud_valida(registro[col_lat]) or not longitud_valida(registro[col_lon]):
        return False

    for campo in _CAMPOS_FECHA:
        if campo in registro:
            valor = registro[campo]
            if valor is not None and str(valor).strip() != "":
                es_valido, _ = verificar_fecha(valor)
                if not es_valido:
                    return False

    if registro.get("countryCode") is not None and str(registro.get("countryCode", "")).strip() != "":
        if not country_code_es_valido(registro):
            return False

    return True


# =============================================================================
# EJERCICIO 4D — Completar registro con ID autogenerado
# =============================================================================

def obtener_lista_ids(
    dataset: str,
) -> list[str]:
    """
    Extrae todos los valores de la columna ID de un archivo CSV.

    Args:
        ruta_dataset (str | Path): Ruta al archivo CSV del dataset.
        dataset_nombre (str): Nombre del dataset ('iadiza', 'inat' o 'xeno').
        separador (str): Separador de columnas del CSV. Por defecto ','.

    Returns:
        list[str]: Lista de IDs encontrados en el archivo.
    """
    
    ruta, separador = obtener_ruta_y_separador(dataset)
    
    col_id = "gbifID" if dataset.lower() == "iadiza" else "id"
    ids: list[str] = []

    try:
        with open(ruta, mode="r", encoding="utf-8") as f:
            lector = csv.DictReader(f, delimiter=separador)
            for fila in lector:
                valor = fila.get(col_id)
                if valor:
                    ids.append(valor.strip())
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo en {ruta}")

    return ids


def completar_registro_para_insercion(
    registro_base: dict[str, str],
    dataset: str,
) -> dict[str, str]:
    """
    Completa un registro con un ID autogenerado basado en el máximo existente
    en el dataset, respetando el formato de ID de cada fuente.

    Los IDs se generan así:
    - IADIZA:      gbifID numérico incremental.
    - iNaturalist: id, occurrenceID y catalogNumber numéricos.
    - Xeno-canto:  id con formato '<n>@XC', occurrenceID y catalogNumber con prefijo 'XC'.

    Args:
        registro_base (dict[str, str]): Registro sin campos ID.
        dataset (str): Nombre del dataset ('iadiza', 'inat' o 'xeno').

    Returns:
        dict[str, str]: Copia del registro con los campos ID completados.
    """

    ruta, separador = obtener_ruta_y_separador(dataset)

    ids_existentes = obtener_lista_ids(dataset)
    dataset_lower = dataset.lower()
    ids_numericos: list[int] = []

    for i in ids_existentes:
        i_str = str(i).strip()
        if dataset_lower in ["xeno", "xeno-canto"]:
            num_part = i_str.split("@")[0] if "@" in i_str else i_str
            if num_part.isdigit():
                ids_numericos.append(int(num_part))
        else:
            if i_str.isdigit():
                ids_numericos.append(int(i_str))

    nuevo_id_num = max(ids_numericos) + 1 if ids_numericos else 1
    registro_completo = registro_base.copy()

    if dataset_lower in ["xeno", "xeno-canto"]:
        registro_completo["id"] = f"{nuevo_id_num}@XC"
        registro_completo["occurrenceID"] = f"https://xeno-canto.org/XC{nuevo_id_num}"
        registro_completo["catalogNumber"] = f"XC{nuevo_id_num}"

    elif dataset_lower in ["inat", "inaturalist"]:
        registro_completo["id"] = str(nuevo_id_num)
        registro_completo["occurrenceID"] = f"https://www.inaturalist.org/observations/{nuevo_id_num}"
        registro_completo["catalogNumber"] = str(nuevo_id_num)

    elif dataset_lower == "iadiza":
        registro_completo["gbifID"] = str(nuevo_id_num)

    return registro_completo


# =============================================================================
# EJERCICIO 4F — Insertar un único registro por teclado
# =============================================================================

def agregar_registro(
    dataset: str,
) -> None:
    """
    Solicita los campos de un nuevo registro por teclado, lo valida y lo
    escribe al final del dataset en processed_datasets.

    Los campos generados automáticamente (IDs) no se solicitan al usuario.
    Si el registro no pasa la validación no se escribe ningún archivo.

    Args:
        dataset (str): Nombre del dataset ('iadiza', 'inat' o 'xeno').
    """

    dataset_lower = dataset.lower()

    ruta_entrada, ruta_salida, separador = obtener_rutas_y_separador(dataset)

    with open(ruta_entrada, mode="r", encoding="utf-8") as f:
        columnas = csv.DictReader(f, delimiter=separador).fieldnames

    if dataset_lower == "iadiza":
        campos_auto: set[str] = {"gbifid"}
    else:
        campos_auto = {"id", "occurrenceid", "catalognumber"}

    nuevo_registro: dict[str, str] = {}
    print(f"\n--- Insertando registro en {dataset} ---")

    for col in columnas:
        if col.lower() in campos_auto:
            continue
        nuevo_registro[col] = input(f"Ingrese {col}: ").strip()

    columnas_sin_id = [c for c in columnas if c.lower() not in campos_auto]
    if not validar_registro(nuevo_registro, columnas_sin_id):
        print("❌ Error: Registro inválido, no se realizará la inserción.")
        registrar_operacion(dataset, "INSERT", 1, "ERROR")
        return

    registro_con_ids = completar_registro_para_insercion(
        nuevo_registro, dataset
    )

    archivo_existe = ruta_salida.exists()
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)

    with open(ruta_salida, mode="a" if archivo_existe else "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=columnas, delimiter=separador)
        if not archivo_existe:
            escritor.writeheader()
        escritor.writerow(registro_con_ids)

    registrar_operacion(dataset, "INSERT", 1)
    print(f"\n✅ Registro insertado correctamente en {ruta_salida}")


# =============================================================================
# EJERCICIO 4G — Carga interactiva de múltiples registros
# =============================================================================

def agregar_multiples_registros(
    dataset: str,
) -> None:
    """
    Permite ingresar múltiples registros por teclado, validarlos y guardarlos
    en la carpeta 'processed_datasets' conservando el nombre del archivo original.

    Los campos generados automáticamente (IDs) no se solicitan al usuario.
    Solo se escriben al archivo los registros que pasen la validación.

    Args:
        ruta_original (str | Path): Ruta al CSV original del dataset.
        dataset_nombre (str): Nombre del dataset ('iadiza', 'inat' o 'xeno').
        separador (str): Separador de columnas del CSV. Por defecto ','.
    """
    dataset_lower = dataset.lower()

    ruta_entrada, ruta_salida, separador = obtener_rutas_y_separador(dataset)

    with open(ruta_entrada, mode="r", encoding="utf-8") as f:
        columnas = csv.DictReader(f, delimiter=separador).fieldnames

    if dataset_lower == "iadiza":
        campos_auto: set[str] = {"gbifid"}
    else:
        campos_auto = {"id", "occurrenceid", "catalognumber"}

    registros_finales: list[dict[str, str]] = []

    while True:
        nuevo_registro: dict[str, str] = {}
        print(f"\n--- Insertando registro en {dataset} ---")

        for col in columnas:
            if col.lower() in campos_auto:
                continue
            nuevo_registro[col] = input(f"Ingrese {col}: ").strip()

        columnas_sin_id = [c for c in columnas if c.lower() not in campos_auto]
        if validar_registro(nuevo_registro, columnas_sin_id):
            registro_con_ids = completar_registro_para_insercion(
                nuevo_registro,dataset
            )
            registros_finales.append(registro_con_ids)
            print("✅ Registro validado y preparado.")
        else:
            print("❌ Error: Registro inválido, no se incluirá en la operación.")
            registrar_operacion(dataset, "INSERT", 1, "ERROR")

        if input("\n¿Desea agregar otro registro? (s/n): ").lower() != "s":
            break

    if registros_finales:
        archivo_existe = ruta_salida.exists()
        ruta_salida.parent.mkdir(parents=True, exist_ok=True)

        with open(ruta_salida, mode="a" if archivo_existe else "w", newline="", encoding="utf-8") as f:
            escritor = csv.DictWriter(f, fieldnames=columnas, delimiter=separador)
            if not archivo_existe:
                escritor.writeheader()
            escritor.writerows(registros_finales)

        registrar_operacion(dataset, "INSERT", len(registros_finales))
        print(f"\n🚀 Operación exitosa: Se insertaron {len(registros_finales)} registros en {ruta_salida}")
    else:
        print("\nNo se realizaron inserciones.")