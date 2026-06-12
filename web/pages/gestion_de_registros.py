import csv
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from components.sidebar import render_sidebar
from utils.ejercicio9 import get_dataframe


# Agregamos src al path para poder importar los módulos de la primera etapa.
BASE_DIR = Path(__file__).resolve().parents[2]
SRC_DIR = BASE_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.append(str(SRC_DIR))


from commons.rutas import obtener_rutas_y_separador, obtener_tipo_id
from ejercicio4 import validar_registro, completar_registro_para_insercion
from ejercicio5_actualizacion_de_registros_en_datasets import actualizar_multiples_campos
from ejercicio6 import eliminar_registro, eliminar_por_lista, eliminar_por_condicion
from ejercicio7 import registrar_operacion


st.set_page_config(page_title="Gestión de registros", page_icon="📝", layout="wide")
render_sidebar()

st.title("Gestión de registros")
st.write(
    "En esta sección se pueden insertar, modificar y eliminar registros "
    "del dataset seleccionado."
)


def obtener_campos_autogenerados(dataset):
    """Devuelve los campos que no se cargan manualmente porque se generan automáticamente."""
    dataset = dataset.lower()

    if dataset == "iadiza":
        return {"gbifid"}

    return {"id", "occurrenceid", "catalognumber"}


def obtener_campos_principales(columnas):
    """Devuelve los campos principales que se muestran en los formularios."""
    campos_principales = [
        "scientificName",
        "eventDate",
        "country",
        "countryCode",
        "stateProvince",
        "locality",
        "decimalLatitude",
        "decimalLongitude",
        "latitudeDecimal",
        "longitudeDecimal",
        "recordedBy",
        "institutionCode",
        "basisOfRecord",
    ]

    campos = []

    for campo in campos_principales:
        if campo in columnas:
            campos.append(campo)

    return campos


def obtener_campos_obligatorios(columnas):
    """Devuelve los campos obligatorios que aparecen en el formulario."""
    campos_obligatorios_posibles = [
        "scientificName",
        "eventDate",
        "country",
        "countryCode",
        "decimalLatitude",
        "decimalLongitude",
        "latitudeDecimal",
        "longitudeDecimal",
    ]

    campos_obligatorios = []

    for campo in campos_obligatorios_posibles:
        if campo in columnas:
            campos_obligatorios.append(campo)

    return campos_obligatorios


def obtener_nombre_campo(campo):
    """Devuelve un nombre más claro para mostrar en la interfaz."""
    nombres = {
        "gbifID": "Identificador del registro",
        "gbifid": "Identificador del registro",
        "id": "Identificador del registro",
        "occurrenceID": "Identificador del registro",
        "occurrenceid": "Identificador del registro",
        "catalogNumber": "Número de catálogo",
        "catalognumber": "Número de catálogo",
        "scientificName": "Nombre científico",
        "eventDate": "Fecha del evento",
        "country": "País",
        "countryCode": "Código del país",
        "stateProvince": "Provincia o estado",
        "locality": "Localidad",
        "decimalLatitude": "Latitud decimal",
        "decimalLongitude": "Longitud decimal",
        "latitudeDecimal": "Latitud decimal",
        "longitudeDecimal": "Longitud decimal",
        "recordedBy": "Registrado por",
        "institutionCode": "Código de institución",
        "basisOfRecord": "Tipo de registro",
    }

    return nombres.get(campo, campo)


def obtener_ayuda_campo(campo):
    """Devuelve un texto de ayuda para orientar al usuario al cargar datos."""
    ayudas = {
        "scientificName": "Ingresá el nombre científico de la especie. Ejemplo: Puma concolor.",
        "eventDate": "Ingresá la fecha en formato AAAA-MM-DD. Ejemplo: 2024-05-18.",
        "country": "Ingresá el nombre del país. Ejemplo: Argentina.",
        "countryCode": "Ingresá el código del país con dos letras. Ejemplo: AR.",
        "stateProvince": "Ingresá la provincia o estado. Ejemplo: Buenos Aires.",
        "locality": "Ingresá la localidad donde se realizó el registro. Ejemplo: La Plata.",
        "decimalLatitude": "Ingresá la latitud en formato decimal. Ejemplo: -34.6037.",
        "decimalLongitude": "Ingresá la longitud en formato decimal. Ejemplo: -58.3816.",
        "latitudeDecimal": "Ingresá la latitud en formato decimal. Ejemplo: -34.6037.",
        "longitudeDecimal": "Ingresá la longitud en formato decimal. Ejemplo: -58.3816.",
        "recordedBy": "Ingresá el nombre de la persona que realizó el registro.",
        "institutionCode": "Ingresá el código de la institución, si corresponde. Ejemplo: FCNyM.",
        "basisOfRecord": "Ingresá el tipo de registro. Ejemplo: HumanObservation.",
    }

    return ayudas.get(campo, "Ingresá el valor correspondiente para este campo.")


def obtener_placeholder_campo(campo):
    """Devuelve un ejemplo de carga para mostrar dentro del campo."""
    placeholders = {
        "scientificName": "Ejemplo: Puma concolor",
        "eventDate": "Ejemplo: 2024-05-18",
        "country": "Ejemplo: Argentina",
        "countryCode": "Ejemplo: AR",
        "stateProvince": "Ejemplo: Buenos Aires",
        "locality": "Ejemplo: La Plata",
        "decimalLatitude": "Ejemplo: -34.6037",
        "decimalLongitude": "Ejemplo: -58.3816",
        "latitudeDecimal": "Ejemplo: -34.6037",
        "longitudeDecimal": "Ejemplo: -58.3816",
        "recordedBy": "Ejemplo: Ana Pérez",
        "institutionCode": "Ejemplo: FCNyM",
        "basisOfRecord": "Ejemplo: HumanObservation",
    }

    return placeholders.get(campo, "")


def mostrar_explicacion_campos():
    """Muestra una explicación clara de los campos principales del formulario."""
    with st.expander("Ver explicación de los campos"):
        st.markdown("""
        **Campos principales**

        - **Nombre científico:** nombre científico de la especie.  
          Ejemplo: `Puma concolor`

        - **Fecha del evento:** fecha en la que se realizó el registro.  
          Formato: `AAAA-MM-DD`  
          Ejemplo: `2024-05-18`

        - **País:** país donde se realizó el registro.  
          Ejemplo: `Argentina`

        - **Código del país:** código de dos letras correspondiente al país.  
          Ejemplo: `AR`

        - **Provincia o estado:** provincia, estado o región del registro.  
          Ejemplo: `Buenos Aires`

        - **Localidad:** lugar específico donde se realizó el registro.  
          Ejemplo: `La Plata`

        - **Latitud decimal:** coordenada de latitud en formato decimal.  
          Ejemplo: `-34.6037`

        - **Longitud decimal:** coordenada de longitud en formato decimal.  
          Ejemplo: `-58.3816`

        - **Registrado por:** persona que realizó el registro.

        - **Código de institución:** institución asociada al registro, si corresponde.

        - **Tipo de registro:** tipo de observación o evidencia registrada.  
          Ejemplo: `HumanObservation`
        """)


def guardar_registro(dataset, registro, columnas):
    """Guarda un nuevo registro en el archivo correspondiente dentro de processed_datasets."""
    ruta_entrada, ruta_salida, separador = obtener_rutas_y_separador(dataset)

    archivo_existe = ruta_salida.exists()
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)

    modo_apertura = "a" if archivo_existe else "w"

    with open(ruta_salida, mode=modo_apertura, newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas, delimiter=separador)

        if not archivo_existe:
            escritor.writeheader()

        escritor.writerow(registro)


def mostrar_errores_campos(campos):
    """Muestra errores si hay campos obligatorios del formulario vacíos."""
    errores = []

    for campo, valor in campos.items():
        if valor.strip() == "":
            nombre_campo = obtener_nombre_campo(campo)
            errores.append(f"El campo {nombre_campo} es obligatorio y no puede quedar vacío.")

    for error in errores:
        st.error(error)

    return len(errores) == 0


def obtener_ruta_trabajo(dataset):
    """
    Devuelve la ruta del archivo que se va a consultar.
    Si existe el archivo procesado, usa ese. Si no existe, usa el original.
    """
    ruta_entrada, ruta_salida, separador = obtener_rutas_y_separador(dataset)

    if ruta_salida.exists():
        return ruta_salida, separador

    return ruta_entrada, separador


def buscar_registro_por_id(dataset, valor_id):
    """
    Busca un registro por su identificador.
    Si lo encuentra, retorna la fila como diccionario. Si no, retorna None.
    """
    ruta, separador = obtener_ruta_trabajo(dataset)
    campo_id = obtener_tipo_id(dataset)

    with open(ruta, mode="r", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo, delimiter=separador)

        for fila in lector:
            if str(fila.get(campo_id, "")).strip() == valor_id.strip():
                return fila

    return None


dataset = st.session_state.get("dataset_seleccionado", "Seleccionar...")

if dataset == "Seleccionar...":
    st.warning("Primero seleccioná un dataset desde el menú lateral.")

else:
    # =========================================================================
    # EJERCICIO 4.A - ALTA DE REGISTROS
    # =========================================================================

    st.subheader(f"Alta de registro en {dataset}")

    try:
        df = get_dataframe(dataset)

        columnas = list(df.columns)
        campos_autogenerados = obtener_campos_autogenerados(dataset)

        columnas_sin_id = []

        for columna in columnas:
            if columna.lower() not in campos_autogenerados:
                columnas_sin_id.append(columna)

        campos_formulario = obtener_campos_principales(columnas_sin_id)
        campos_obligatorios = obtener_campos_obligatorios(campos_formulario)

        if len(campos_formulario) == 0:
            st.error("No se encontraron campos principales para armar el formulario.")

        else:
            st.markdown("### Nuevo registro")

            st.info(
                "Completá los datos principales del registro. "
                "Los campos marcados con * son obligatorios."
            )

            mostrar_explicacion_campos()

            st.markdown("""
            **Ejemplos de carga:**

            - `Nombre científico`: `Puma concolor`
            - `Fecha del evento`: `2024-05-18`
            - `País`: `Argentina`
            - `Código del país`: `AR`
            - `Latitud decimal`: `-34.6037`
            - `Longitud decimal`: `-58.3816`
            """)

            with st.form("formulario_alta_registro"):
                datos_ingresados = {}

                for campo in campos_formulario:
                    etiqueta = obtener_nombre_campo(campo)

                    if campo in campos_obligatorios:
                        etiqueta = f"{etiqueta} *"

                    datos_ingresados[campo] = st.text_input(
                        etiqueta,
                        placeholder=obtener_placeholder_campo(campo),
                        help=obtener_ayuda_campo(campo)
                    )

                boton_confirmar = st.form_submit_button("Agregar registro")

            if boton_confirmar:
                nuevo_registro = {}

                for columna in columnas_sin_id:
                    if columna in datos_ingresados:
                        nuevo_registro[columna] = datos_ingresados[columna].strip()
                    else:
                        nuevo_registro[columna] = ""

                datos_obligatorios = {}

                for campo in campos_obligatorios:
                    datos_obligatorios[campo] = datos_ingresados[campo]

                campos_completos = mostrar_errores_campos(datos_obligatorios)

                if not campos_completos:
                    registrar_operacion(dataset, "INSERT", 1, "ERROR")

                elif not validar_registro(nuevo_registro, columnas_sin_id):
                    st.error("El registro ingresado no es válido.")
                    st.warning(
                        "Revisá que la fecha, las coordenadas y el código de país "
                        "tengan el formato indicado en los ejemplos."
                    )

                    registrar_operacion(dataset, "INSERT", 1, "ERROR")

                else:
                    registro_completo = completar_registro_para_insercion(
                        nuevo_registro,
                        dataset
                    )

                    guardar_registro(dataset, registro_completo, columnas)

                    registrar_operacion(dataset, "INSERT", 1)

                    st.success("Registro agregado correctamente.")
                    st.dataframe([registro_completo])

    except Exception as error:
        st.error(f"Ocurrió un error: {error}")

    # =========================================================================
    # EJERCICIO 4.B - BÚSQUEDA DE REGISTRO POR IDENTIFICADOR
    # =========================================================================

    st.divider()

    st.subheader("Buscar registro para modificar")

    campo_id = obtener_tipo_id(dataset)

    st.write(
        "Ingresá el identificador del registro que querés modificar."
    )

    with st.form("formulario_busqueda_registro"):
        valor_id = st.text_input(
            "Identificador del registro",
            placeholder="Ejemplo: 123456789",
            help=(
                "Este valor corresponde al identificador único del registro "
                "en el dataset seleccionado."
            )
        )
        boton_buscar = st.form_submit_button("Buscar registro")

    if boton_buscar:
        if valor_id.strip() == "":
            st.error("Debe ingresar un identificador para buscar.")

        else:
            try:
                registro_encontrado = buscar_registro_por_id(dataset, valor_id)

                if registro_encontrado is None:
                    st.error("No se encontró ningún registro con ese identificador.")
                    st.session_state.registro_encontrado = None

                else:
                    st.success("Registro encontrado correctamente.")
                    st.session_state.registro_encontrado = registro_encontrado

            except Exception as error:
                st.error(f"Ocurrió un error al buscar el registro: {error}")

    # =========================================================================
    # EJERCICIO 4.C - MODIFICACIÓN DEL REGISTRO ENCONTRADO
    # =========================================================================

    if "registro_encontrado" in st.session_state and st.session_state.registro_encontrado:
        st.markdown("### Registro encontrado")

        st.info(
            "Editá únicamente los campos que quieras modificar. "
            "Los campos marcados con * son obligatorios."
        )

        mostrar_explicacion_campos()

        registro = st.session_state.registro_encontrado
        campos_editables = obtener_campos_principales(list(registro.keys()))
        campos_obligatorios_edicion = obtener_campos_obligatorios(campos_editables)

        with st.form("formulario_registro_encontrado"):
            datos_editados = {}

            for campo in campos_editables:
                etiqueta = obtener_nombre_campo(campo)

                if campo in campos_obligatorios_edicion:
                    etiqueta = f"{etiqueta} *"

                datos_editados[campo] = st.text_input(
                    etiqueta,
                    value=str(registro.get(campo, "")),
                    placeholder=obtener_placeholder_campo(campo),
                    help=obtener_ayuda_campo(campo)
                )

            boton_modificar = st.form_submit_button("Guardar cambios")

        if boton_modificar:
            datos_obligatorios_edicion = {}

            for campo in campos_obligatorios_edicion:
                datos_obligatorios_edicion[campo] = datos_editados[campo]

            campos_completos = mostrar_errores_campos(datos_obligatorios_edicion)

            if not campos_completos:
                registrar_operacion(dataset, "UPDATE", 1, "ERROR")

            else:
                cambios_realizados = {}

                for campo in campos_editables:
                    valor_original = str(registro.get(campo, "")).strip()
                    valor_nuevo = str(datos_editados[campo]).strip()

                    if valor_original != valor_nuevo:
                        cambios_realizados[campo] = valor_nuevo

                if len(cambios_realizados) == 0:
                    st.warning("No se realizaron cambios en el registro.")

                else:
                    try:
                        identificador_actualizacion = registro.get(
                            "occurrenceID",
                            registro.get(campo_id)
                        )

                        actualizado = actualizar_multiples_campos(
                            dataset,
                            identificador_actualizacion,
                            cambios_realizados
                        )

                        if actualizado:
                            registrar_operacion(dataset, "UPDATE", 1)

                            st.success("Registro actualizado correctamente.")

                            st.markdown("### Resumen de campos modificados")

                            for campo, valor in cambios_realizados.items():
                                valor_anterior = registro.get(campo, "")

                                nombre_campo = obtener_nombre_campo(campo)

                                st.write(
                                    f"• {nombre_campo}: "
                                    f"'{valor_anterior}' → '{valor}'"
                                )

                            st.session_state.registro_encontrado = buscar_registro_por_id(
                                dataset,
                                registro[campo_id]
                            )

                        else:
                            st.error("No se pudo actualizar el registro.")
                            registrar_operacion(dataset, "UPDATE", 1, "ERROR")

                    except Exception as error:
                        registrar_operacion(dataset, "UPDATE", 1, "ERROR")
                        st.error(f"Ocurrió un error al actualizar: {error}")

    # =========================================================================
    # EJERCICIO 4.D - ELIMINACIÓN DE REGISTROS
    # =========================================================================

    st.divider()
    st.subheader("Eliminar registros")

    st.warning(
        "Antes de eliminar registros se mostrará una vista previa "
        "y se pedirá confirmación explícita."
    )

    try:
        df_eliminar = get_dataframe(dataset)
        columnas_dataset = list(df_eliminar.columns)
        campo_id_eliminar = obtener_tipo_id(dataset)

        modalidad = st.selectbox(
            "Seleccioná una modalidad de eliminación",
            [
                "Por identificador único",
                "Por valor de una columna",
                "Por condición sobre una columna"
            ]
        )

        registros_a_eliminar = None

        if modalidad == "Por identificador único":
            valor_id_eliminar = st.text_input(
                "Identificador del registro a eliminar",
                placeholder="Ejemplo: 123456789",
                help=(
                    "Se buscará un registro cuyo identificador coincida "
                    "exactamente con este valor."
                )
            )

            if valor_id_eliminar.strip() != "":
                registros_a_eliminar = df_eliminar[
                    df_eliminar[campo_id_eliminar].astype(str).str.strip()
                    == valor_id_eliminar.strip()
                ]

        elif modalidad == "Por valor de una columna":
            columna_valor = st.selectbox(
                "Seleccioná la columna",
                columnas_dataset,
                key="columna_eliminar_valor"
            )

            valores_ingresados = st.text_input(
                "Valores a buscar",
                placeholder="Ejemplo: Argentina, Chile, Uruguay",
                help="Ingresá uno o varios valores separados por coma."
            )

            if valores_ingresados.strip() != "":
                lista_valores = []

                for valor in valores_ingresados.split(","):
                    lista_valores.append(valor.strip())

                registros_a_eliminar = df_eliminar[
                    df_eliminar[columna_valor].astype(str).isin(lista_valores)
                ]

        else:
            columna_condicion = st.selectbox(
                "Seleccioná la columna",
                columnas_dataset,
                key="columna_eliminar_condicion"
            )

            operador = st.selectbox(
                "Seleccioná el operador",
                ["==", "!=", ">", ">=", "<", "<="]
            )

            valor_condicion = st.text_input(
                "Valor de referencia",
                help="Para usar >, >=, < o <= el valor debe ser numérico."
            )

            if valor_condicion.strip() != "":
                serie = df_eliminar[columna_condicion].astype(str)

                try:
                    if operador == "==":
                        registros_a_eliminar = df_eliminar[serie == valor_condicion]

                    elif operador == "!=":
                        registros_a_eliminar = df_eliminar[serie != valor_condicion]

                    else:
                        columna_numerica = pd.to_numeric(
                            df_eliminar[columna_condicion],
                            errors="coerce"
                        )

                        valor_numerico = float(valor_condicion)

                        if operador == ">":
                            registros_a_eliminar = df_eliminar[
                                columna_numerica > valor_numerico
                            ]

                        elif operador == ">=":
                            registros_a_eliminar = df_eliminar[
                                columna_numerica >= valor_numerico
                            ]

                        elif operador == "<":
                            registros_a_eliminar = df_eliminar[
                                columna_numerica < valor_numerico
                            ]

                        elif operador == "<=":
                            registros_a_eliminar = df_eliminar[
                                columna_numerica <= valor_numerico
                            ]

                except ValueError:
                    st.error(
                        "Para usar operadores >, >=, < o <= el valor de referencia "
                        "debe ser numérico."
                    )

        if registros_a_eliminar is not None:
            cantidad = len(registros_a_eliminar)

            if cantidad == 0:
                st.info("No se encontraron registros que cumplan con el criterio indicado.")

            else:
                st.markdown("### Vista previa de registros a eliminar")
                st.write(f"Cantidad de registros afectados: **{cantidad}**")
                st.dataframe(registros_a_eliminar)

                confirmar_eliminacion = st.checkbox(
                    "Confirmo que deseo eliminar los registros mostrados"
                )

                if st.button("Eliminar registros"):
                    if not confirmar_eliminacion:
                        st.error("Para eliminar, primero debés confirmar la operación.")

                    else:
                        try:
                            if modalidad == "Por identificador único":
                                eliminado = eliminar_registro(
                                    dataset,
                                    valor_id_eliminar,
                                    campo_id_eliminar
                                )

                            elif modalidad == "Por valor de una columna":
                                eliminado = eliminar_por_lista(
                                    dataset,
                                    columna_valor,
                                    lista_valores
                                )

                            else:
                                eliminado = eliminar_por_condicion(
                                    dataset,
                                    columna_condicion,
                                    operador,
                                    valor_condicion
                                )

                            if eliminado:
                                st.success("Registros eliminados correctamente.")
                            else:
                                st.error("No se pudieron eliminar los registros.")

                        except Exception as error:
                            st.error(f"Ocurrió un error al eliminar: {error}")

    except Exception as error:
        st.error(f"Ocurrió un error al preparar la eliminación: {error}")