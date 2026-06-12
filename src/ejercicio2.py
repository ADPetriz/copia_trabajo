import csv
from commons.rutas import *

def get_primer_registro (dataset):
    """
    Descripcion:
        Función que retorna el primer registro de un dataset.
    
    Argumentos:
        dataset: Nombre del dataset.

    Retorna:
        El primer registro de un dataset.
    """

    ruta, delimitador = obtener_ruta_y_separador(dataset)

    with open(ruta, "r", encoding="utf-8") as f:
        f.seek(0)
        return next(csv.DictReader(f, delimiter=delimitador))
    
def get_primeros_registros(dataset):
    """
    Ejercicio 2.A

    Descripcion:
        Función que retorna los 10 primeros registros del dataset.
    
    Argumentos:
        dataset: Nombre del dataset.

    Retorna:
        Una lista con los primeros 10 registros del dataset.
    """

    ruta, delimitador = obtener_ruta_y_separador(dataset)
    
    registros = [] # Inicializamos la lista donde guardaremos los datos
    
    with open(ruta, newline='', encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo, delimiter=delimitador)
        
        for i, fila in enumerate(lector):
            if i == 10:
                break
            
            # Agregamos la fila (que es un diccionario) a nuestra lista
            registros.append(fila)
            
    return registros # Retornamos la lista completa al finalizar

def get_columnas(dataset):
    """
    Ejercicio 2.B
    
    Descripcion:
       Función que retorna una lista completa de columnas del dataset.
    
    Argumentos:
        dataset: Nombre del dataset.

    Retorna:
        Una lista completa de columnas del dataset.
    """

    # Abrimos el archivo en modo lectura con la codificación y manejo de líneas especificado
    ruta, delimitador = obtener_ruta_y_separador(dataset)
    delimitador = obtener_separador(dataset)
    encoding = "utf-8"
    with open(ruta, mode="r", encoding=encoding, newline="") as archivo:
        # Creamos un objeto lector para interpretar el archivo según el delimitador
        lector = csv.reader(archivo, delimiter=delimitador)
        # Extraemos la primera fila (encabezado) usando la función next()
        encabezado = next(lector)
        return encabezado


def get_indices_columnas(dataset):
    """
    Ejercicio 2.C

    Descripcion:
        Función que retorna la posición (índice) de cada columna dentro del dataset.
    
    Argumentos:
        dataset: Nombre del dataset.

    Retorna:
        Un diccionario donde la clave es el nombre de la columna
        y el valor es su posición (índice) dentro del archivo.
    """
    columnas = get_columnas(dataset)
    
    # Creamos el diccionario en una sola línea usando enumerate
    return {columna: indice for indice, columna in enumerate(columnas)}

def get_cantidad_registros(dataset):
    """
    Ejercicio 2.D

    Descripcion:
        Función que retorna la cantidad total de registros del dataset.
    
    Argumentos:
        dataset: Nombre del dataset.

    Retorna:
        La cantidad de registros que tiene el dataset.
    """
    
    ruta, delimitador = obtener_ruta_y_separador(dataset)

    with open(ruta, mode='r', encoding='utf-8') as archivo:
        lector = csv.DictReader(archivo, delimiter=delimitador)
        return sum(1 for fila in lector)

def get_columnas_con_nulos(dataset):
    """
    Ejercicio 2.E

    Descripcion:
        Función que retorna las columnas que poseen al menos un dato con registro nulo.
    
    Argumentos:
        dataset: Nombre del dataset.

    Retorna:
        Una lista de strings con los nombres de las columnas que contienen nulos, ordenada alfabéticamente.        
    """

    columnas_con_nulos = set()
    ruta, delimitador = obtener_ruta_y_separador(dataset)

    with open(ruta, mode='r', encoding='utf-8') as archivo:
        lector = csv.DictReader(archivo, delimiter=delimitador)
        for fila in lector:
            for columna, valor in fila.items():
                # Verificamos si el valor es None, vacío o solo espacios
                if not valor or valor.strip() == "":
                    columnas_con_nulos.add(columna)
    return sorted(list(columnas_con_nulos))
    
def get_porcentaje_nulos(dataset):
    """
    Ejercicio 2.F

    Descripcion:
        Función que retorna para cada columna el porcentaje de registros nulos.
    
    Argumentos:
        dataset: Nombre del dataset.

    Retorna:
        Un diccionario donde muestra el % de registros nulos para cada columna.
    """

    ruta, delimitador = obtener_ruta_y_separador(dataset)

    with open(ruta, newline='', encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo, delimiter=delimitador)
        cantidad_filas = 0
        cant_nulos = {}
        for fila in lector :
            cantidad_filas += 1
            for columna, valor in fila.items():
                if columna not in cant_nulos :
                    cant_nulos[columna] = 0
                if valor is None or valor.strip() == '' :
                    cant_nulos[columna] += 1
        porcentaje = {}
        for columna, valor in cant_nulos.items() :
            porcentaje[columna] = round((valor / cantidad_filas) * 100, 2)

        return porcentaje

def get_cantidad_distintos(dataset, columna):
    """
    Ejercicio 2.G

    Descripcion:
        Función que retorna la cantidad de valores distintos
        presentes en dicha columna.
    
    Argumentos:
        dataset: Nombre del dataset.
        columna: Nombre de la columna sobre la cual se realizará el conteo de valores únicos.
    Retorna:
        Un valor entero (int) que representa la cantidad de valores únicos
        encontrados, o None si la columna no existe.
    """

    ruta, delimitador = obtener_ruta_y_separador(dataset)
    encoding = "utf-8"

    with open(ruta, encoding=encoding) as f:
        reader = csv.DictReader(f, delimiter=delimitador)
        # Verifico si la columna existe
        if columna not in reader.fieldnames:
            print(f"La columna '{columna}' no existe en el dataset.")
            return None
        valores = set()
        # Recorro línea por línea y agrego el valor de la columna al set (automáticamente se eliminan duplicados)
        for row in reader:
            valor = row[columna].strip()
            if valor != '':
                valores.add(valor)
    return len(valores)

def get_frecuencia_valores(dataset: str, columna):
    """
    Ejercicio 2.H

    Descripcion:
        Función que retorna la frecuencia de aparición de cada valor.
    
    Argumentos:
        dataset: Nombre del dataset.
        columna: Nombre de la columna sobre la cual se realizará el conteo de valores únicos.
    Retorna:
        Un diccionario indicando la frecuencia de aparición de cada valor en una columna dada.
    """
    import csv

    frecuencia = {}

    ruta, delimitador = obtener_ruta_y_separador(dataset)
    encoding = "utf-8"

    with open(ruta, encoding=encoding, newline='') as f:#Abre el archivo sin cargarlo todo en memoria. El with cierra el archivo automáticamente al terminar.
        reader = csv.DictReader(f, delimiter=delimitador)#DictReader lee cada fila como un diccionario, donde las claves son los nombres de las columnas. Así podés acceder al valor de una columna por su nombre directamente.

        if columna not in reader.fieldnames:#devuelve npne si la columna ingresada no existe
            print(f"La columna '{columna}' no existe en el dataset.")
            return None

        for row in reader:#Recorre cada fila, toma el valor de la columna pedida, y lo cuenta en el diccionario. Si el valor ya estaba, suma 1; si es nuevo, lo inicializa en 1.
            valor = row[columna]
            if valor in frecuencia:
                frecuencia[valor] += 1
            else:
                frecuencia[valor] = 1

    return frecuencia

def get_menor_mayor(dataset: str, tipo: str, columna: str):
    """
    Ejercicio 2.I

    Descripcion:
        Función que retorna el mayor y menor registro de la columna.
    
    Argumentos:
        dataset: Nombre del dataset.
        tipo: Categoría del dato a analizar ('numeric', 'text' o 'coordinate').
        columna: Nombre de la columna sobre la cual se realizará el conteo de valores únicos.
    Retorna:
        Un diccionario con las claves 'menor' y 'mayor'. Si el tipo es 'numeric',
        incluye también la clave 'promedio' con el valor medio redondeado.
    """

    ruta, delimiter = obtener_ruta_y_separador(dataset)

    tipos_validos = ('numeric', 'text', 'coordinate')
    tipo = tipo.lower()
    if tipo not in tipos_validos:
            print(f"Error: El tipo '{tipo}' no es valido.")
            return None
    with open(ruta, newline='', encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo, delimiter=delimiter)

        if columna not in lector.fieldnames:
                print(f"Error: La columna '{columna}' no existe.")
                return None
        
        menor = None
        mayor = None
        suma = 0
        cant = 0

        for fila in lector :
            dato = fila[columna]

            if dato is None or dato.strip() == '':
                continue

            if tipo in ('numeric', 'coordinate') :
                try:
                    valor = float(dato)
                except ValueError:
                    continue

                if tipo == 'coordinate':
                    if not (-180 <= valor <= 180):
                        continue
                
                suma += valor
                cant += 1
                    
            else:
                if dato.replace('.', '', 1).isdigit():
                    continue
                valor = len(dato)
                
            if menor is None or valor < menor:
                menor = valor
            if mayor is None or valor > mayor:
                mayor = valor
        
        resultado = {'menor' : menor , 'mayor' : mayor}
        if tipo == 'numeric':
            resultado['promedio'] = round(suma / cant, 2) if cant > 0 else None
        
        return resultado
    
def get_columnas_vacias(dataset: str):
    """
    Ejercicio 2.J

    Descripcion:
        Función que dentifica columnas cuyo contenido es completamente nulo en todos los registros.
    
    Argumentos:
        dataset: Nombre del dataset.
    Retorna:
        Un conjunto (set) con los nombres de las columnas 
        que tienen todos los registros vacíos.
    """

    ruta, delimitador = obtener_ruta_y_separador(dataset)
    
    with open(ruta, newline='', encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo, delimiter=delimitador)
        columnas_vacias = set(lector.fieldnames)
        
        #Use un set porque me permite intentar descartar sin tener que comprobar que exista dentro
        
        for fila in lector :            
            if not columnas_vacias : #Si el set esta vacia signfica que todas las columas tienen aunque sea un dato, y no es necesario seguir iterando
                break
            for columna in list(columnas_vacias) :
                '''Solo voy a trabajar sobre las columnas que todavia no descarte'''
                valor = fila[columna]
                if valor and valor.strip() :
                    #con 'if valor' verifico que no sea None o ''
                    #mientras que valor.strip() elimina los espacios como '  'asi no pasa un dato que no sea un espacio 
                    columnas_vacias.discard(columna)
        
        return columnas_vacias