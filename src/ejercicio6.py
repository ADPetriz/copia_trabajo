import csv
import operator
from pathlib import Path
from ejercicio7 import registrar_operacion
from commons.rutas import *

# Importamos las validaciones atómicas desarrolladas en la sección anterior

from ejercicio3 import (
    country_code_es_valido,
    latitud_completa,
    longitud_completa,
    verificar_fecha
)



# --------------------------------------------------------------------------
# FUNCIÓN AUXILIAR (Base para 6A, 6B y 6C)
# --------------------------------------------------------------------------
def eliminar_registros_por_condicion(dataset: str, condicion):
    """
    Función auxiliar para eliminar registros que cumplan una condición.
    Queda preparada para reutilizarse en los ejercicios 6.A, 6.B y 6.C.
    Retorna la cantidad de registros eliminados y el total leído.
    """
    registros_conservados = []
    eliminados = 0
    total = 0
    
    ruta_entrada, ruta_salida, delimitador = obtener_rutas_y_separador(dataset)

    with open(ruta_entrada, "r", encoding="utf-8", newline="") as archivo_entrada:
        lector = csv.DictReader(archivo_entrada, delimiter=delimitador)
        columnas = lector.fieldnames
        
        for registro in lector:
            total += 1
            if condicion(registro):
                eliminados += 1
            else:
                registros_conservados.append(registro)
                
    # Aseguramos que la carpeta processed_datasets y sus subcarpetas existan
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    
    with open(ruta_salida, "w", encoding="utf-8", newline="") as archivo_salida:
        escritor = csv.DictWriter(archivo_salida, fieldnames=columnas, delimiter=delimitador)
        escritor.writeheader()
        escritor.writerows(registros_conservados)
        
    return eliminados, total


# --------------------------------------------------------------------------
# Ejercicio 6.A
# --------------------------------------------------------------------------
def eliminar_registro(dataset: str, identificador, col_id="id"):
    """
    Elimina un registro del dataset a partir de su identificador.
    Recibe la columna ID por parámetro para adaptarse a cualquier dataset.
    Retorna True si encontró y eliminó el registro, False en caso contrario.
    """

    def condicion(registro):
        # Usamos .get() de forma segura y comparamos como strings
        return str(registro.get(col_id, "")) == str(identificador)
        
    eliminados, _ = eliminar_registros_por_condicion(dataset, condicion)
    
    if eliminados == 0:
        print(f"[!] Error: No se encontró el registro con {col_id} = '{identificador}'")
        registrar_operacion(
            dataset=obtener_ruta(dataset).name,
            tipo_operacion="DELETE",
            cantidad_registros=0,
            estado="ERROR")
        
        return False
    registrar_operacion(
        dataset=obtener_ruta(dataset).name,
        tipo_operacion="DELETE",
        cantidad_registros=eliminados)
    
    return True


# --------------------------------------------------------------------------
# Ejercicio 6.B
# --------------------------------------------------------------------------
def eliminar_por_lista(dataset: str, columna: str, lista_valores: list):
    """
    Elimina registros cuyo valor en una columna pertenezca a una lista de valores suministrada por el usuario.
    """
    
    # Normalizamos la lista a strings para evitar problemas de tipos de datos
    lista_str = [str(v) for v in lista_valores]
    
    def condicion(registro):
        return str(registro.get(columna, "")) in lista_str
        
    eliminados, _ = eliminar_registros_por_condicion(dataset, condicion)
    registrar_operacion(
    dataset=obtener_ruta(dataset).name,
    tipo_operacion="DELETE",
    cantidad_registros=eliminados,
    estado="OK" if eliminados > 0 else "ERROR")
    return eliminados > 0


# --------------------------------------------------------------------------
# Ejercicio 6.C
# --------------------------------------------------------------------------
def eliminar_por_condicion(dataset: str, columna: str, operador_str: str, valor_referencia):
    """
    Elimina registros que cumplan una condición lógica referida a una columna.
    Soporta: '!=', '==', '>', '>=', '<', '<='.
    """
    # Mapeo de strings a operadores lógicos de Python
    operadores = {
        "==": operator.eq, "!=": operator.ne,
        ">":  operator.gt, ">=": operator.ge,
        "<":  operator.lt, "<=": operator.le
    }
    
    if operador_str not in operadores:
        raise ValueError(f"Operador '{operador_str}' no soportado.")
        
    op = operadores[operador_str]
    
    def condicion(registro):
        val = registro.get(columna)
        if val is None or str(val).strip() == "":
            return False 
            
        # Intentamos comparar numéricamente si ambos son casteables a float
        try:
            v1 = float(val)
            v2 = float(valor_referencia)
        except ValueError:
            v1 = str(val).strip()
            v2 = str(valor_referencia).strip()
            
        return op(v1, v2)
        
    eliminados, _ = eliminar_registros_por_condicion(dataset, condicion)
    registrar_operacion(
    dataset=obtener_ruta(dataset).name,
    tipo_operacion="DELETE",
    cantidad_registros=eliminados,
    estado="OK" if eliminados > 0 else "ERROR")
    return eliminados > 0


# --------------------------------------------------------------------------
# Ejercicio 6.E y 6.F (Integrados)
# --------------------------------------------------------------------------
def sanitizar_dataset(dataset: str):
    """
    6.E: Sanitiza el dataset de forma automática evaluando con las validaciones
         desarrolladas en el Ejercicio 3.
    6.F: Reporta cantidad eliminada, porcentaje y motivos.
    """

    ruta_entrada, ruta_salida, delimitador = obtener_rutas_y_separador(dataset)
    registros_conservados = []
    eliminados = 0
    total = 0
    motivos_eliminacion = {} 
    
    with open(ruta_entrada, "r", encoding="utf-8", newline="") as archivo_entrada:
        lector = csv.DictReader(archivo_entrada, delimiter=delimitador)
        columnas = lector.fieldnames
        
        # Detectamos nombres de columnas dinámicamente según el dataset
        col_lat = 'decimalLatitude' if 'decimalLatitude' in columnas else 'latitudeDecimal'
        col_long = 'decimalLongitude' if 'decimalLongitude' in columnas else 'longitudeDecimal'
        cols_fecha = [c for c in columnas if c and 'date' in c.lower() and c != 'verbatimEventDate']

        for registro in lector:
            total += 1
            eliminar = False
            motivo = ""

            # 1. Chequeo de Country Code (Si la columna existe)
            if 'countryCode' in columnas and not country_code_es_valido(registro):
                eliminar = True
                motivo = "Country Code Inválido"
            
            # 2. Chequeo de Coordenadas (Usando las validaciones completas del Ej 3)
            elif not latitud_completa(registro.get(col_lat, "")) or not longitud_completa(registro.get(col_long, "")):
                eliminar = True
                motivo = "Coordenadas Inválidas o Fuera de Cota"
                
            # 3. Chequeo de Fechas ISO
            else:
                for col in cols_fecha:
                    val_fecha = registro.get(col, "")
                    if val_fecha.strip():
                        es_valida, _ = verificar_fecha(val_fecha)
                        if not es_valida:
                            eliminar = True
                            motivo = "Fecha Inválida"
                            break

            # Contabilizamos
            if eliminar:
                eliminados += 1
                motivos_eliminacion[motivo] = motivos_eliminacion.get(motivo, 0) + 1
            else:
                registros_conservados.append(registro)
                
    # Guardamos el dataset procesado
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta_salida, "w", encoding="utf-8", newline="") as archivo_salida:
        escritor = csv.DictWriter(archivo_salida, fieldnames=columnas, delimiter=delimitador)
        escritor.writeheader()
        escritor.writerows(registros_conservados)
        
    # Imprimimos el reporte final (Ejercicio 6.F)
    porcentaje = (eliminados / total * 100) if total > 0 else 0
    
    print("=" * 60)
    print(f"  REPORTE DE SANITIZACIÓN: {ruta_entrada.name}")
    print("=" * 60)
    print(f"  Total de registros evaluados: {total}")
    print(f"  Registros eliminados:         {eliminados} ({porcentaje:.2f}%)")
    print(f"  Registros conservados:        {total - eliminados}")
    print("-" * 60)
    print("  Motivos de eliminación detallados:")
    if eliminados == 0:
        print("    > Ninguno. El dataset ya estaba limpio.")
    else:
        for m, cant in motivos_eliminacion.items():
            print(f"    > {m}: {cant} registros")
    print("=" * 60)
    print(f"Archivo limpio guardado en: {ruta_salida.parent}\n")

    registrar_operacion(
    dataset=ruta_entrada.name,
    tipo_operacion="DELETE",
    cantidad_registros=eliminados,
    estado="OK" if eliminados > 0 else "ERROR")

    return eliminados
