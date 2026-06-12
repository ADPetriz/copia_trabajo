"""
ejercicio7.py
=============
Módulo que implementa el sistema de logging de operaciones (Ejercicio 7).

Arquitectura del logging en el proyecto:
-----------------------------------------
El logging está distribuido en tres módulos para evitar dependencias circulares:

- ejercicio7.py  → provee las funciones base (7A y 7B) y los wrappers de UPDATE (7D).
- ejercicio4.py  → implementa el logging de INSERT (7C) directamente en sus funciones,
                   importando `registrar_operacion` desde este módulo.
- ejercicio6.py  → implementa el logging de DELETE (7E) directamente en sus funciones,
                   importando `registrar_operacion` desde este módulo.

Esta decisión evita la dependencia circular que ocurriría si ejercicio7.py
importara ejercicio4.py o ejercicio6.py, los cuales ya importan ejercicio7.py.
"""

from datetime import datetime
from pathlib import Path
from typing import Any

from ejercicio5_actualizacion_de_registros_en_datasets import actualizar_campos_registro
from commons.rutas import *

# =============================================================================
# EJERCICIO 7A — Fecha y hora actual en formato legible.
# =============================================================================

def obtener_fecha_hora_actual() -> str:
    """Retorna la fecha y hora actual como cadena con formato legible.

    Utiliza la librería estándar ``datetime`` para obtener el instante
    actual del sistema y lo formatea como una cadena de texto.

    Returns:
        str: Fecha y hora con formato ``YYYY-MM-DD HH:MM:SS``.

    Example:
        >>> obtener_fecha_hora_actual()
        '2026-05-04 13:45:00'
    """
    fecha_hora = datetime.now()
    return fecha_hora.strftime("%Y-%m-%d %H:%M:%S")


# =============================================================================
# EJERCICIO 7B — Registro de operaciones en operations.log.
# =============================================================================

def registrar_operacion(
    dataset: str,
    tipo_operacion: str,
    cantidad_registros: int,
    estado: str = "OK",
) -> None:
    """Registra una operación sobre un dataset en ``logs/operations.log``.

    Crea la carpeta ``logs/`` y el archivo si no existen. Cada llamada
    agrega una nueva línea sin sobrescribir el contenido previo (modo
    *append*).

    Esta función es la base del sistema de logging. Es importada y utilizada
    directamente por ``ejercicio4.py`` (INSERT) y ``ejercicio6.py`` (DELETE)
    para evitar dependencias circulares.

    Formato de cada línea::

        YYYY-MM-DD HH:MM:SS | <dataset> | <tipo_operacion> | <cantidad> registros
        YYYY-MM-DD HH:MM:SS | <dataset> | <tipo_operacion> | <cantidad> registros | ERROR

    Args:
        dataset (str): Nombre del dataset afectado (ej. ``"IADIZA"``).
        tipo_operacion (str): Tipo de operación. Valores esperados:
            ``"INSERT"``, ``"UPDATE"`` o ``"DELETE"``.
        cantidad_registros (int): Cantidad de registros afectados.
        estado (str, optional): Estado de la operación. ``"OK"`` para
            operaciones exitosas, ``"ERROR"`` cuando falla. Por defecto
            ``"OK"``.

    Returns:
        None

    Example:
        >>> registrar_operacion("IADIZA", "INSERT", 3)
        >>> registrar_operacion("IADIZA", "DELETE", 0, estado="ERROR")
    """
    # Ruta raíz del proyecto (dos niveles arriba de /src)
    base_path = Path(__file__).resolve().parent.parent
    ruta_log = base_path / "logs" / "operations.log"

    # Creamos la carpeta logs/ si no existe
    ruta_log.parent.mkdir(parents=True, exist_ok=True)

    fecha_hora = obtener_fecha_hora_actual()
    linea = f"{fecha_hora} | {dataset} | {tipo_operacion} | {cantidad_registros} registros"

    if estado == "ERROR":
        linea += " | ERROR"

    linea += "\n"

    with open(ruta_log, "a", encoding="utf-8") as log:
        log.write(linea)


# =============================================================================
# EJERCICIO 7C — INSERT con log.
# =============================================================================
#
# Implementado directamente en ejercicio4.py para evitar dependencia circular:
#   ejercicio7 → ejercicio4 → ejercicio7 (circular).
#
# Las funciones `agregar_registro` y `agregar_multiples_registros` importan
# `registrar_operacion` desde este módulo y lo invocan en cada rama de
# éxito y error.
#
# =============================================================================


# =============================================================================
# EJERCICIO 7D — Actualización con log.
# =============================================================================
#
# ejercicio5.py no importa ejercicio7.py, por lo que no hay riesgo de
# dependencia circular. Los wrappers de UPDATE se implementan aquí.
#
# =============================================================================

def actualizar_registro_con_log(
    identificador: str,
    columna: str,
    nuevo_valor: Any,
    dataset: str = "IADIZA",
) -> bool:
    """Actualiza un único campo de un registro y registra la operación en el log.

    Busca el registro cuyo ``occurrenceID`` coincida con ``identificador``,
    actualiza el campo indicado y persiste el resultado en
    ``processed_datasets``. La operación queda asentada en
    ``logs/operations.log`` tanto si tiene éxito como si falla.

    Delega la escritura en ``actualizar_campos_registro`` del ejercicio 5.

    Args:
        identificador (str): Valor del ``occurrenceID`` del registro a
            modificar.
        columna (str): Nombre de la columna a actualizar.
        nuevo_valor (Any): Nuevo valor que se asignará a la columna.
        dataset (str, optional): Nombre del dataset afectado. Por defecto
            ``"IADIZA"``.

    Returns:
        bool: ``True`` si el registro fue encontrado y actualizado,
        ``False`` si no existía ningún registro con ese identificador
        (en este caso se registra ``ERROR`` en el log).

    Raises:
        Exception: Relanza cualquier excepción producida durante la
            actualización, previa anotación del error en el log.

    Example:
        >>> actualizar_registro_con_log(
        ...     "IADIZA:occurrence:42", "stateProvince", "Mendoza"
        ... )
        True
    """
    
    try:
        encontrado = actualizar_campos_registro(
            dataset, identificador, {columna: nuevo_valor}
        )
        cantidad = 1 if encontrado else 0
        estado = "OK" if encontrado else "ERROR"
        registrar_operacion(dataset, "UPDATE", cantidad, estado)
        return encontrado
    except Exception as e:
        registrar_operacion(dataset, "UPDATE", 0, "ERROR")
        raise e


def actualizar_multiples_campos_con_log(
    identificador: str,
    cambios: dict[str, Any],
    dataset: str = "IADIZA",
) -> bool:
    """Actualiza múltiples campos de un registro y registra la operación en el log.

    Equivalente a :func:`actualizar_registro_con_log` pero acepta un
    diccionario de cambios para modificar varios campos en una sola
    operación. Persiste en ``processed_datasets`` y anota en
    ``logs/operations.log``.

    Delega la escritura en ``actualizar_campos_registro`` del ejercicio 5.

    Args:
        identificador (str): Valor del ``occurrenceID`` del registro a
            modificar.
        cambios (dict[str, Any]): Diccionario ``{columna: nuevo_valor}``
            con todos los campos a actualizar. Ejemplo::

                {"countryCode": "AR", "stateProvince": "Buenos Aires"}

        dataset (str, optional): Nombre del dataset afectado. Por defecto
            ``"IADIZA"``.

    Returns:
        bool: ``True`` si el registro fue encontrado y actualizado,
        ``False`` si no existía ningún registro con ese identificador
        (en este caso se registra ``ERROR`` en el log).

    Raises:
        Exception: Relanza cualquier excepción producida durante la
            actualización, previa anotación del error en el log.

    Example:
        >>> actualizar_multiples_campos_con_log(
        ...     "IADIZA:occurrence:42",
        ...     {"countryCode": "AR", "stateProvince": "Córdoba"},
        ... )
        True
    """
    try:
        encontrado = actualizar_campos_registro(
            dataset, identificador, cambios
        )
        cantidad = 1 if encontrado else 0
        estado = "OK" if encontrado else "ERROR"
        registrar_operacion(dataset, "UPDATE", cantidad, estado)
        return encontrado
    except Exception as e:
        registrar_operacion(dataset, "UPDATE", 0, "ERROR")
        raise e


# =============================================================================
# EJERCICIO 7E — DELETE con log.
# =============================================================================
#
# Implementado directamente en ejercicio6.py para evitar dependencia circular:
#   ejercicio7 → ejercicio6 → ejercicio7 (circular).
#
# Las funciones `eliminar_registro`, `eliminar_por_lista`,
# `eliminar_por_condicion` y `sanitizar_dataset` importan
# `registrar_operacion` desde este módulo y lo invocan en cada operación.
#
# =============================================================================


# =============================================================================
# EJERCICIO 7F — Registro de errores en el log.
# =============================================================================
#
# El manejo de errores está implementado en todas las funciones que registran
# operaciones, tanto en este módulo como en ejercicio4.py y ejercicio6.py:
#
# - Si la operación no encuentra el registro o no elimina ninguno
#   → se registra estado "ERROR" en el log.
# - Si ocurre una excepción inesperada en los wrappers de UPDATE
#   → se registra "ERROR" en el log y se relanza la excepción.
#
# =============================================================================