import csv
from datetime import datetime
from collections import Counter
from ejercicio2 import get_cantidad_registros, get_columnas_con_nulos
from commons.rutas import obtener_ruta, obtener_ruta_y_separador, obtener_tipo_id

# --------------------------------------------------------------------------
# Constantes
# --------------------------------------------------------------------------

# Usadas en 3.A — rango global válido de coordenadas geográficas
LAT_MIN_GLOBAL = -90
LAT_MAX_GLOBAL = 90
LONG_MIN_GLOBAL = -180
LONG_MAX_GLOBAL = 180

# Usadas en 3.H — cotas de América del Sur
LAT_MIN_SUR = -56
LAT_MAX_SUR = 13
LONG_MIN_SUR = -82
LONG_MAX_SUR = -34

# Usada en 3.F — umbral máximo permitido para coordinateUncertaintyInMeters
UMBRAL_INCERTIDUMBRE = 100

# Usada en 3.E — conjunto de códigos de país válidos ISO 3166-1 alpha-2
CODIGOS_VALIDOS = {
    'AD', 'AE', 'AF', 'AG', 'AI', 'AL', 'AM', 'AO', 'AQ', 'AR', 'AS', 'AT', 'AU', 'AW', 'AX', 'AZ',
    'BA', 'BB', 'BD', 'BE', 'BF', 'BG', 'BH', 'BI', 'BJ', 'BL', 'BM', 'BN', 'BO', 'BQ', 'BR', 'BS',
    'BT', 'BV', 'BW', 'BY', 'BZ', 'CA', 'CC', 'CD', 'CF', 'CG', 'CH', 'CI', 'CK', 'CL', 'CM', 'CN',
    'CO', 'CR', 'CU', 'CV', 'CW', 'CX', 'CY', 'CZ', 'DE', 'DJ', 'DK', 'DM', 'DO', 'DZ', 'EC', 'EE',
    'EG', 'EH', 'ER', 'ES', 'ET', 'FI', 'FJ', 'FK', 'FM', 'FO', 'FR', 'GA', 'GB', 'GD', 'GE', 'GF',
    'GG', 'GH', 'GI', 'GL', 'GM', 'GN', 'GP', 'GQ', 'GR', 'GS', 'GT', 'GU', 'GW', 'GY', 'HK', 'HM',
    'HN', 'HR', 'HT', 'HU', 'ID', 'IE', 'IL', 'IM', 'IN', 'IO', 'IQ', 'IR', 'IS', 'IT', 'JE', 'JM',
    'JO', 'JP', 'KE', 'KG', 'KH', 'KI', 'KM', 'KN', 'KP', 'KR', 'KW', 'KY', 'KZ', 'LA', 'LB', 'LC',
    'LI', 'LK', 'LR', 'LS', 'LT', 'LU', 'LV', 'LY', 'MA', 'MC', 'MD', 'ME', 'MF', 'MG', 'MH', 'MK',
    'ML', 'MM', 'MN', 'MO', 'MP', 'MQ', 'MR', 'MS', 'MT', 'MU', 'MV', 'MW', 'MX', 'MY', 'MZ', 'NA',
    'NC', 'NE', 'NF', 'NG', 'NI', 'NL', 'NO', 'NP', 'NR', 'NU', 'NZ', 'OM', 'PA', 'PE', 'PF', 'PG',
    'PH', 'PK', 'PL', 'PM', 'PN', 'PR', 'PS', 'PT', 'PW', 'PY', 'QA', 'RE', 'RO', 'RS', 'RU', 'RW',
    'SA', 'SB', 'SC', 'SD', 'SE', 'SG', 'SH', 'SI', 'SJ', 'SK', 'SL', 'SM', 'SN', 'SO', 'SR', 'SS',
    'ST', 'SV', 'SX', 'SY', 'SZ', 'TC', 'TD', 'TF', 'TG', 'TH', 'TJ', 'TK', 'TL', 'TM', 'TN', 'TO',
    'TR', 'TT', 'TV', 'TW', 'TZ', 'UA', 'UG', 'UM', 'US', 'UY', 'UZ', 'VA', 'VC', 'VE', 'VG', 'VI',
    'VN', 'VU', 'WF', 'WS', 'YE', 'YT', 'ZA', 'ZM', 'ZW', 'ZZ', 'XZ'
}

# --------------------------------------------------------------------------
# Funciones auxiliares (helpers)
# --------------------------------------------------------------------------

def latitud_valida(lat: str) -> bool:
    """
    Usada en: 3.A, 3.I (a través de latitud_completa)
    Retorna True si la latitud es numérica y está dentro del rango global [-90, 90].
    """
    if not lat or lat.strip() == "":
        return True
    try:
        lat = float(lat)
        return LAT_MIN_GLOBAL <= lat <= LAT_MAX_GLOBAL
    except (TypeError, ValueError):
        return False

def longitud_valida(lon: str) -> bool:
    """
    Usada en: 3.A, 3.I (a través de longitud_completa)
    Retorna True si la longitud es numérica y está dentro del rango global [-180, 180].
    """
    if not lon or lon.strip() == "":
        return True
    try:
        lon = float(lon)
        return LONG_MIN_GLOBAL <= lon <= LONG_MAX_GLOBAL
    except (TypeError, ValueError):
        return False

def latitud_cotas(lat: str) -> bool:
    """
    Usada en: 3.H, 3.I (a través de latitud_completa)
    Retorna True si la latitud está dentro de las cotas de América del Sur.
    """
    if not lat or lat.strip() == "":
        return True
    try:
        lat = float(lat)
        return LAT_MIN_SUR <= lat <= LAT_MAX_SUR
    except (TypeError, ValueError):
        return False

def longitud_cotas(lon: str) -> bool:
    """
    Usada en: 3.H, 3.I (a través de longitud_completa)
    Retorna True si la longitud está dentro de las cotas de América del Sur.
    """
    if not lon or lon.strip() == "":
        return True
    try:
        lon = float(lon)
        return LONG_MIN_SUR <= lon <= LONG_MAX_SUR
    except (TypeError, ValueError):
        return False

def latitud_completa(lat: str) -> bool:
    """
    Usada en: 3.I
    Retorna True si la latitud pasa tanto la validación global como la de cotas.
    """
    return latitud_valida(lat) and latitud_cotas(lat)

def longitud_completa(lon: str) -> bool:
    """
    Usada en: 3.I
    Retorna True si la longitud pasa tanto la validación global como la de cotas.
    """
    return longitud_valida(lon) and longitud_cotas(lon)

def verificar_fecha(valor: str, anio_actual: int = datetime.now().year) -> tuple[bool, str | None]:
    """
    Usada en: 3.C
    Valida si un string es una fecha válida.
    Intenta primero formato ISO, luego año de 4 dígitos solo.
    Retorna (True, None) si es válida, o (False, motivo) si no lo es.
    """
    valor = valor.strip()
    try:
        fecha_limpia = valor.replace('Z', '+00:00')
        fecha_obj = datetime.fromisoformat(fecha_limpia)
        if fecha_obj.year > anio_actual:
            return False, "Año futuro"
        return True, None
    except ValueError:
        if valor.isdigit() and len(valor) == 4:
            if int(valor) > anio_actual:
                return False, "Año futuro"
            return True, None
        return False, "Formato no ISO (usa barras o es ilegible)"

def country_code_es_valido(fila: dict) -> bool:
    """
    Usada en: 3.E
    Retorna True si el countryCode está vacío o pertenece a los códigos ISO válidos.
    Retorna False si tiene un valor no permitido.
    """
    codigo = str(fila.get('countryCode', '')).strip().upper()
    if codigo == '':
        return True
    return codigo in CODIGOS_VALIDOS

# --------------------------------------------------------------------------
# Ejercicio 3.A
# --------------------------------------------------------------------------
def verificar_rango_coordenadas(dataset: str):
    """
    Ejercicio 3.A

    Descripción:
    - Detecta registros donde la latitud o longitud están fuera de rango o son datos inválidos.

    Argumentos:
    - dataset: Nombre del dataset.

    Retorna:
    - tuple[int, list]:
        - Cantidad de registros inválidos
        - Listado de registros incorrectos
    """
    invalidos = 0
    registros_invalidos = []
    ruta, delimitador = obtener_ruta_y_separador(dataset)
    with open(ruta, newline='', encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo, delimiter=delimitador)

        if 'decimalLatitude' in lector.fieldnames:
            columna_lat = 'decimalLatitude'
            columna_long = 'decimalLongitude'
        else:
            columna_lat = 'latitudeDecimal'
            columna_long = 'longitudeDecimal'

        for indice, fila in enumerate(lector, start=2):
            lat = fila.get(columna_lat)
            long = fila.get(columna_long)
            if not latitud_valida(lat) or not longitud_valida(long):
                invalidos += 1
                registros_invalidos.append({
                    'linea': indice,
                    'lat': lat,
                    'long': long,
                    'error': 'Fuera de rango global o no numérico'
                })

    return invalidos, registros_invalidos

# --------------------------------------------------------------------------
# Ejercicio 3.B
# --------------------------------------------------------------------------
def verificar_coordenadas_incompletas(dataset: str):
    """
    Ejercicio 3.B

    Descripcion:
    - Detecta registros donde exista latitud pero no longitud o viceversa.

    Argumentos:
    - dataset: Nombre del dataset.

    Retorna:
    - tuple[int, list]:
        - Cantidad de registros inválidos
        - Listado de registros incorrectos
    """
    invalidos = 0
    registros_invalidos = []
    ruta, delimitador = obtener_ruta_y_separador(dataset)
    with open(ruta, newline='', encoding='utf-8') as archivo:
        lector = csv.DictReader(archivo, delimiter=delimitador)

        if 'decimalLatitude' in lector.fieldnames:
            columna_lat = 'decimalLatitude'
            columna_long = 'decimalLongitude'
        else:
            columna_lat = 'latitudeDecimal'
            columna_long = 'longitudeDecimal'

        for indice, fila in enumerate(lector, start=2):
            lat = str(fila.get(columna_lat)).strip().lower()
            lon = str(fila.get(columna_long)).strip().lower()

            valores_invalidos = ['', 'nan', 'none']
            tiene_lat = lat not in valores_invalidos
            tiene_lon = lon not in valores_invalidos

            if tiene_lat and not tiene_lon:
                invalidos += 1
                registros_invalidos.append({'linea': indice, 'error': 'Latitud presente pero longitud faltante.'})
            elif tiene_lon and not tiene_lat:
                invalidos += 1
                registros_invalidos.append({'linea': indice, 'error': 'Longitud presente pero latitud faltante.'})

    return invalidos, registros_invalidos

# --------------------------------------------------------------------------
# Ejercicio 3.C
# --------------------------------------------------------------------------
def validar_fechas(dataset: str):
    """
    Ejercicio 3.C

    Descripcion:
    - Recorre el dataset e identifica columnas de fecha.
    - Utiliza 'verificar_fecha' para validar cada celda.

    Argumentos:
    - dataset: Nombre del dataset.

    Retorna:
    - list[dict[str, int | str]]:
        Lista de errores encontrados. Cada diccionario contiene:
        - 'fila': número de fila en el archivo
        - 'columna': nombre de la columna analizada
        - 'valor': valor original inválido
        - 'motivo': descripción del error
    - None si el archivo no se encuentra.
    """
    errores = []
    ruta, delimitador = obtener_ruta_y_separador(dataset)
    try:
        with open(ruta, mode='r', encoding='utf-8') as archivo:
            lector = csv.DictReader(archivo, delimiter=delimitador)

            cols_fecha = [col for col in lector.fieldnames if col and
                          any(p in col.lower() for p in ['date', 'modified', 'year'])]

            for nro_fila, fila in enumerate(lector, start=2):
                for col in cols_fecha:
                    valor = fila[col]

                    if not valor or not valor.strip() or col == 'verbatimEventDate':
                        continue

                    es_valida, motivo = verificar_fecha(valor)

                    if not es_valida:
                        errores.append({
                            "fila": nro_fila,
                            "columna": col,
                            "valor": valor,
                            "motivo": motivo
                        })

        return errores
    except FileNotFoundError:
        return None

# --------------------------------------------------------------------------
# Ejercicio 3.D
# --------------------------------------------------------------------------
def detectar_duplicados(dataset: str):
    """
    Ejercicio 3.D

    Descripcion:
    - Detecta registros duplicados basándose en la columna identificadora del dataset.

    Argumentos:
    - dataset: Nombre del dataset.

    Retorna:
    - tuple[int, dict[str, int]]:
        - Cantidad de IDs duplicados (distintos)
        - Diccionario con ID como clave y cantidad de repeticiones como valor
    - tuple[None, None] si el archivo no se encuentra.
    """
    ruta, delimitador = obtener_ruta_y_separador(dataset)
    col_id = obtener_tipo_id(dataset)
    lista_ids = []
    try:
        with open(ruta, mode='r', encoding='utf-8') as archivo:
            lector = csv.DictReader(archivo, delimiter=delimitador)
            for fila in lector:
                identificador = fila.get(col_id)
                if identificador:
                    lista_ids.append(identificador.strip())

        conteo = Counter(lista_ids)
        duplicados = {id_val: cant for id_val, cant in conteo.items() if cant > 1}

        return len(duplicados), duplicados
    except FileNotFoundError:
        return None, None

# --------------------------------------------------------------------------
# Ejercicio 3.E
# --------------------------------------------------------------------------
def verificar_country_code(dataset: str):
    """
    Ejercicio 3.E

    Descripcion:
    - Detecta valores no permitidos en la columna countryCode.
    - Utiliza 'country_code_es_valido'.

    Argumentos:
    - dataset: Nombre del dataset.

    Retorna:
    - tuple[int, list]:
        - Cantidad de registros inválidos
        - Listado de registros incorrectos
    """
    invalidos = 0
    registros_invalidos = []
    ruta, delimitador = obtener_ruta_y_separador(dataset)
    with open(ruta, newline='', encoding='utf-8') as archivo:
        lector = csv.DictReader(archivo, delimiter=delimitador)
        if 'countryCode' not in lector.fieldnames:
            print("El dataset no contiene la columna 'countryCode', no se valida.")
            return 0, []
        for indice, fila in enumerate(lector, start=1):
            if not country_code_es_valido(fila):
                codigo = str(fila.get('countryCode', '')).strip().upper()
                invalidos += 1
                registros_invalidos.append({'linea': indice, 'valor': codigo, 'error': 'countryCode no permitido.'})

    return invalidos, registros_invalidos

# --------------------------------------------------------------------------
# Ejercicio 3.F
# --------------------------------------------------------------------------
def incertidumbre_coordenadas(dataset: str):
    """
    Ejercicio 3.F

    Descripcion:
    - Verifica el campo coordinateUncertaintyInMeters.
    - Detecta valores vacíos, no numéricos, negativos o mayores al UMBRAL_INCERTIDUMBRE.

    Argumentos:
    - dataset: Nombre del dataset.

    Retorna:
    - list[dict[str, int | float | str]]:
        Lista de registros con errores. Cada diccionario contiene:
        - 'indice': posición del registro en el archivo
        - 'registro': valor original o convertido
        - 'error': descripción del problema
    """
    ruta, delimitador = obtener_ruta_y_separador(dataset)
    lista = []
    with open(ruta, newline='', encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo, delimiter=delimitador)
        if 'coordinateUncertaintyInMeters' not in lector.fieldnames:
            print(f"El dataset '{dataset}' no posee la columna coordinateUncertaintyInMeters.")
            return lista

        for indice, fila in enumerate(lector, start=1):
            valor_raw = fila['coordinateUncertaintyInMeters']

            if valor_raw is None or str(valor_raw).strip() == '':
                lista.append({'indice': indice, 'registro': valor_raw, 'error': 'El registro está vacío'})
                continue

            try:
                valor = float(valor_raw)
                if valor < 0:
                    lista.append({'indice': indice, 'registro': valor, 'error': 'El registro es negativo'})
                elif valor > UMBRAL_INCERTIDUMBRE:
                    lista.append({'indice': indice, 'registro': valor, 'error': 'El registro es demasiado grande'})
            except (TypeError, ValueError):
                lista.append({'indice': indice, 'registro': valor_raw, 'error': 'El registro no es numérico'})

    return lista

# --------------------------------------------------------------------------
# Ejercicio 3.G
# --------------------------------------------------------------------------
def detectar_taxonomia_incompleta(dataset: str):
    """
    Ejercicio 3.G (auxiliar)

    Descripcion:
    - Detecta registros con información taxonómica incompleta.
    - Considera incompleto un registro con al menos un campo vacío de:
      scientificName, kingdom, phylum, class, order, family, genus, species.

    Argumentos:
    - dataset: Nombre del dataset.

    Retorna:
    - int: Cantidad de registros con al menos un campo taxonómico vacío.
    """
    campos_taxonomicos = [
        'scientificName', 'kingdom', 'phylum',
        'class', 'order', 'family', 'genus', 'species'
    ]
    incompletos = 0
    ruta, delimitador = obtener_ruta_y_separador(dataset)
    try:
        with open(ruta, mode='r', encoding='utf-8') as archivo:
            lector = csv.DictReader(archivo, delimiter=delimitador)
            campos_presentes = [c for c in campos_taxonomicos if c in lector.fieldnames]
            for fila in lector:
                for campo in campos_presentes:
                    valor = fila.get(campo, '')
                    if not valor or valor.strip() == '':
                        incompletos += 1
                        break
    except FileNotFoundError:
        pass

    return incompletos


def generar_resumen_calidad(dataset: str):
    """
    Ejercicio 3.G

    Descripcion:
    - Genera un resumen de calidad del dataset combinando todas las validaciones.

    Argumentos:
    - dataset: Nombre del dataset.

    Retorna:
    - dict con los resultados del resumen de calidad.
    """
    ruta = obtener_ruta(dataset)

    total_registros = get_cantidad_registros(dataset) or 0
    coords_invalidas = verificar_rango_coordenadas(dataset)

    errores_fechas = validar_fechas(dataset) or []
    fechas_invalidas = len(errores_fechas)

    cant_duplicados, ids_duplicados = detectar_duplicados(dataset)
    cant_duplicados = cant_duplicados or 0
    ids_duplicados = ids_duplicados or {}

    taxonomia_incompleta = detectar_taxonomia_incompleta(dataset)
    columnas_nulas = get_columnas_con_nulos(dataset) or []

    resumen = {
        'dataset': ruta.name,
        'total_registros': total_registros,
        'coordenadas_invalidas': coords_invalidas,
        'fechas_invalidas': fechas_invalidas,
        'duplicados': cant_duplicados,
        'ids_duplicados': ids_duplicados,
        'taxonomia_incompleta': taxonomia_incompleta,
        'columnas_con_nulos': columnas_nulas,
    }

    return resumen


def imprimir_reporte(resumen):
    """
    Ejercicio 3.G

    Descripcion:
    - Imprime el resumen de calidad en formato de texto legible.

    Argumentos:
    - resumen: Diccionario generado por generar_resumen_calidad().
    """
    total = resumen['total_registros']

    def extraer_cant(dato):
        if isinstance(dato, (tuple, list)):
            return dato[0]
        return dato

    def porcentaje(valor):
        if total == 0:
            return "0.00%"
        return f"{(valor / total * 100):.2f}%"

    cant_coord = extraer_cant(resumen['coordenadas_invalidas'])
    cant_fechas = extraer_cant(resumen['fechas_invalidas'])
    cant_dupl   = extraer_cant(resumen['duplicados'])
    cant_taxo   = extraer_cant(resumen['taxonomia_incompleta'])

    print("=" * 55)
    print(f"  REPORTE DE CALIDAD: {resumen['dataset']}")
    print("=" * 55)
    print(f"  Total de registros            : {total}")
    print(f"  Coordenadas inválidas         : {cant_coord} ({porcentaje(cant_coord)})")
    print(f"  Fechas inválidas              : {cant_fechas} ({porcentaje(cant_fechas)})")
    print(f"  Registros duplicados          : {cant_dupl} ({porcentaje(cant_dupl)})")
    print(f"  Taxonomía incompleta          : {cant_taxo} ({porcentaje(cant_taxo)})")
    print(f"  Columnas con al menos un nulo : {len(resumen['columnas_con_nulos'])}")

    if resumen['ids_duplicados']:
        print(f"\n  IDs duplicados encontrados:")
        items = list(resumen['ids_duplicados'].items())
        for id_dup, cantidad in items[:10]:
            print(f"    - {id_dup} (aparece {cantidad} veces)")
        if len(items) > 10:
            print(f"    ... y {len(items) - 10} más.")

    if resumen['columnas_con_nulos']:
        print(f"\n  Columnas con nulos:")
        for col in resumen['columnas_con_nulos']:
            print(f"    - {col}")

    print("=" * 55)

# --------------------------------------------------------------------------
# Ejercicio 3.H
# --------------------------------------------------------------------------
def validar_cotas_dataset(dataset: str):
    """
    Ejercicio 3.H

    Descripción:
    - Verifica que las coordenadas de cada registro estén dentro de las cotas de América del Sur.
    - Utiliza 'latitud_cotas' y 'longitud_cotas'.

    Argumentos:
    - dataset: Nombre del dataset.

    Retorna:
    - list[dict[str, int | str]]:
        Lista de registros con coordenadas fuera de cotas. Cada diccionario contiene:
        - 'indice': número de fila en el archivo
        - 'lat': valor de latitud
        - 'long': valor de longitud
        - 'error': descripción del problema
    """
    lista = []
    ruta, delimitador = obtener_ruta_y_separador(dataset)
    with open(ruta, newline='', encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo, delimiter=delimitador)

        if 'decimalLatitude' in lector.fieldnames:
            columna_lat = 'decimalLatitude'
            columna_long = 'decimalLongitude'
        else:
            columna_lat = 'latitudeDecimal'
            columna_long = 'longitudeDecimal'

        for indice, fila in enumerate(lector, start=2):
            if not latitud_cotas(fila.get(columna_lat)) or not longitud_cotas(fila.get(columna_long)):
                lista.append({
                    'indice': indice,
                    'lat': fila.get(columna_lat),
                    'long': fila.get(columna_long),
                    'error': 'Fuera de cotas o inválido'
                })

    return lista

# --------------------------------------------------------------------------
# Ejercicio 3.I
# --------------------------------------------------------------------------
def verificar_coordenadas_completa(dataset: str):
    """
    Ejercicio 3.I

    Descripción:
    - Agrupa todas las validaciones de coordenadas: rango global y cotas de América del Sur.
    - Utiliza 'latitud_completa' y 'longitud_completa'.

    Argumentos:
    - dataset: Nombre del dataset.

    Retorna:
    - tuple[int, list]:
        - Cantidad de registros inválidos
        - Listado de registros incorrectos
    """
    invalidos = 0
    registros_invalidos = []
    ruta, delimitador = obtener_ruta_y_separador(dataset)
    with open(ruta, newline='', encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo, delimiter=delimitador)

        if 'decimalLatitude' in lector.fieldnames:
            columna_lat = 'decimalLatitude'
            columna_long = 'decimalLongitude'
        else:
            columna_lat = 'latitudeDecimal'
            columna_long = 'longitudeDecimal'

        for indice, fila in enumerate(lector, start=2):
            lat = fila.get(columna_lat)
            long = fila.get(columna_long)
            if not latitud_completa(lat) or not longitud_completa(long):
                invalidos += 1
                registros_invalidos.append({'linea': indice})

    return invalidos, registros_invalidos
