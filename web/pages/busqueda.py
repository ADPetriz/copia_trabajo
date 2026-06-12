import streamlit as st
import pandas as pd
from datetime import datetime
from components.sidebar import render_sidebar
from utils.ejercicio9 import get_dataframe

st.set_page_config(page_title="Búsqueda", page_icon="🔍", layout="wide")
render_sidebar()
st.title("🔍 Búsqueda de registros")

if st.session_state.dataset_seleccionado == "Seleccionar...":
    st.warning("Por favor, seleccione un dataset en la barra lateral para comenzar.")
else:
    df = get_dataframe(st.session_state.dataset_seleccionado)
    
    # MAPEO DE COLUMNAS (Para adaptarse a cualquier dataset)
    col_sci_name = 'scientificName' if 'scientificName' in df.columns else None
    col_obs = 'recordedBy' if 'recordedBy' in df.columns else None
    # Xeno-canto usa 'country' en vez de 'countryCode'
    col_country = 'countryCode' if 'countryCode' in df.columns else ('country' if 'country' in df.columns else None)
    col_prov = 'stateProvince' if 'stateProvince' in df.columns else None
    col_date = 'eventDate' if 'eventDate' in df.columns else None

    st.markdown("### 🛠️ Criterios de Búsqueda")

    st.markdown("**Búsqueda libre**")
    col_libre1, col_libre2 = st.columns(2)
    with col_libre1:
        columna_seleccionada = st.selectbox("Seleccionar columna:", options=df.columns)
    with col_libre2:
        valor_busqueda = st.text_input("Ingrese el texto a buscar:")

    st.divider()

    # Ejercicio 2.B - Filtros específicos
    st.markdown("**Filtros Específicos**")
    col1, col2 = st.columns(2)
    col3, col4 = st.columns(2)
    
    with col1:
        # Nombre Científico (Multiselect)
        sci_seleccionados = []
        if col_sci_name:
            # Obtenemos valores únicos, eliminamos nulos y ordenamos
            opciones_sci = sorted(df[col_sci_name].dropna().unique().astype(str))
            sci_seleccionados = st.multiselect("Nombre científico:", options=opciones_sci)
        else:
            st.info("Filtro 'Nombre científico' no disponible en este dataset.")

    with col2:
        # Observador (Texto libre)
        obs_texto = ""
        if col_obs:
            obs_texto = st.text_input("Observador (recordedBy):")
        else:
            st.info("Filtro 'Observador' no disponible en este dataset.")

    with col3:
        # País (Multiselect)
        pais_seleccionados = []
        if col_country:
            opciones_pais = sorted(df[col_country].dropna().unique().astype(str))
            pais_seleccionados = st.multiselect("País:", options=opciones_pais)
        else:
            st.info("Filtro 'País' no disponible en este dataset.")

    with col4:
        # Provincia (Multiselect)
        prov_seleccionados = []
        if col_prov:
            opciones_prov = sorted(df[col_prov].dropna().unique().astype(str))
            prov_seleccionados = st.multiselect("Provincia:", options=opciones_prov)
        else:
            st.info("Filtro 'Provincia' no disponible en este dataset.")

    # Rango de fechas
    rango_fechas = ()
    if col_date:
        # Convertimos a datetime para poder buscar min/max ignorando errores (fechas malas)
        df_dates = pd.to_datetime(df[col_date], errors='coerce', utc=True)
        if df_dates.notna().any(): # Si hay al menos una fecha válida
            min_date = df_dates.min().date()
            max_date = df_dates.max().date()
            rango_fechas = st.date_input(
                "Rango de búsqueda (eventDate):", 
                value=(), 
                min_value=min_date, 
                max_value=max_date,
                help="Seleccione fecha de inicio y fin."
            )
        else:
            st.warning("Filtro de fechas bloqueado: No hay datos de fecha válidos en este dataset.")
            st.date_input("Rango de búsqueda (eventDate):", disabled=True)

    # LÓGICA DE FILTRADO COMBINADO (Intersección)
    
    # Iniciamos una máscara donde TODAS las filas son True por defecto
    mask = pd.Series(True, index=df.index)

    # Aplicamos filtro de texto libre (2.A)
    if valor_busqueda:
        mask = mask & df[columna_seleccionada].astype(str).str.contains(valor_busqueda, case=False, na=False)

    # Aplicamos filtro Nombre Científico
    if sci_seleccionados:
        mask = mask & df[col_sci_name].isin(sci_seleccionados)

    # Aplicamos filtro Observador (subcadena y case-insensitive)
    if obs_texto:
        mask = mask & df[col_obs].astype(str).str.contains(obs_texto, case=False, na=False)

    # Aplicamos filtro País
    if pais_seleccionados:
        mask = mask & df[col_country].isin(pais_seleccionados)

    # Aplicamos filtro Provincia
    if prov_seleccionados:
        mask = mask & df[col_prov].isin(prov_seleccionados)

    # Aplicamos filtro Fechas
    if len(rango_fechas) == 2:
        start_date, end_date = rango_fechas
        # Filtramos comparando contra la serie convertida a fechas
        mask = mask & (df_dates.dt.date >= start_date) & (df_dates.dt.date <= end_date)

    # ---------------------------------------------------------
    # RESULTADOS
    # ---------------------------------------------------------
    resultados = df[mask]
    
    st.divider()
    st.markdown("### 📋 Resultados")

    if any([valor_busqueda, sci_seleccionados, obs_texto, pais_seleccionados, prov_seleccionados, rango_fechas]):
        
        if not resultados.empty:
            # ● INDICAR LA CANTIDAD DE REGISTROS ENCONTRADOS
            st.success(f"✅ Se encontraron {len(resultados)} registros en la búsqueda.")

            # Convertimos el subconjunto filtrado a formato CSV (en bytes) para la descarga
            csv_data = resultados.to_csv(index=False).encode('utf-8')
            
            # Armamos el nombre del archivo con el dataset y la fecha/hora actual
            fecha_descarga = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            nombre_archivo = f"reporte_busqueda_{st.session_state.dataset_seleccionado}_{fecha_descarga}.csv"
            
            # Renderizamos el botón de descarga nativo de Streamlit
            st.download_button(
                label="📥 Exportar resultados",
                data=csv_data,
                file_name=nombre_archivo,
                mime="text/csv",
            )

            # ● CONTROL DE RESET DE PÁGINA (Previene bugs de desborde de índice al cambiar filtros)
            filtro_actual_hash = f"{st.session_state.dataset_seleccionado}_{valor_busqueda}_{sci_seleccionados}_{obs_texto}_{pais_seleccionados}_{prov_seleccionados}_{rango_fechas}"
            if "ultimo_filtro" not in st.session_state or st.session_state.ultimo_filtro != filtro_actual_hash:
                st.session_state.pagina_actual = 0
                st.session_state.ultimo_filtro = filtro_actual_hash

            # ● MOSTRAR ÚNICAMENTE COLUMNAS RELEVANTES
            # Identificamos dinámicamente cuál es la columna identificadora del dataset actual
            columnas_totales = df.columns.tolist()
            id_col = 'gbifID' if 'gbifID' in columnas_totales else (
                    'id' if 'id' in columnas_totales else (
                    'occurrenceID' if 'occurrenceID' in columnas_totales else columnas_totales[0]))
            
            # Definimos el criterio de columnas relevantes para la vista de la tabla general
            columnas_relevantes = [id_col]
            columnas_biologicas = ['scientificName', 'eventDate', 'recordedBy', 'countryCode', 'country', 'stateProvince', 'basisOfRecord']
            
            for col in columnas_biologicas:
                if col in columnas_totales:
                    columnas_relevantes.append(col)
            
            # ● PAGINAR EL RESULTADO
            TAMANO_PAGINA = 50
            total_paginas = (len(resultados) - 1) // TAMANO_PAGINA + 1
            
            # Controles interactivos de navegación de páginas
            col_ant, col_info, col_sig = st.columns([1, 2, 1])
            with col_ant:
                if st.button("⬅️ Anterior") and st.session_state.pagina_actual > 0:
                    st.session_state.pagina_actual -= 1
                    st.rerun()
            with col_info:
                st.write(f"Página **{st.session_state.pagina_actual + 1}** de {total_paginas}")
            with col_sig:
                if st.button("Siguiente ➡️") and st.session_state.pagina_actual < total_paginas - 1:
                    st.session_state.pagina_actual += 1
                    st.rerun()
            
            # Calculamos los límites del slice para la página actual
            inicio = st.session_state.pagina_actual * TAMANO_PAGINA
            fin = inicio + TAMANO_PAGINA
            
            # Creamos el DataFrame recortado para la página y con las columnas seleccionadas
            df_pagina = resultados[columnas_relevantes].iloc[inicio:fin]
            
            # Renderizamos la tabla principal. 
            # NOTA: st.dataframe permite de forma nativa el ORDENAMIENTO POR COLUMNA haciendo clic en sus cabeceras.
            st.dataframe(df_pagina, use_container_width=True, hide_index=True)

            st.write("") # Pequeño margen visual
            if st.button("📄 Ver mapa y ficha de resultados"):
                # Pasamos el primer registro de la búsqueda como representante para el encabezado
                st.session_state.registro_seleccionado = resultados.iloc[0].to_dict()
                
                # Pasamos el dataset filtrado completo para que Folium dibuje todos los puntos
                st.session_state.resultados_busqueda = resultados.copy() 
                
                st.switch_page("pages/ficha_de_datos.py")
            
            # ● ACCEDER AL DETALLE DE UN REGISTRO
            st.markdown("---")
            st.markdown("### 🔍 Inspeccionar Detalle de un Registro")
            
            # Ofrecemos un selector con los IDs presentes exclusivamente en la página actual
            lista_ids_pagina = df_pagina[id_col].dropna().unique().tolist()
            
            id_seleccionado = st.selectbox(
                "Seleccioná un ID para ver la totalidad de sus datos estructurados:",
                options=["Ninguno seleccionado..."] + lista_ids_pagina
            )
            
            if id_seleccionado != "Ninguno seleccionado...":
                # Buscamos la fila original completa dentro del set de resultados (con TODAS sus columnas)
                registro_completo = resultados[resultados[id_col] == id_seleccionado].iloc[0]
                
                st.info(f"Mostrando la ficha de datos del registro: `{id_seleccionado}`")
                
                # Convertimos la serie en un DataFrame vertical tipo "Ficha técnica" para leerlo de forma cómoda
                df_detalle = pd.DataFrame(registro_completo).rename(columns={registro_completo.name: "Valor del Campo"})
                df_detalle.index.name = "Campo Darwin Core"
                
                st.dataframe(df_detalle, use_container_width=True)
            
            # ● RESUMEN ESTADÍSTICO DEL SUBCONJUNTO FILTRADO
            st.markdown("---")
            st.markdown("### 📊 Resumen Estadístico del Subconjunto Filtrado")
            
            # 1. Cantidad de especies únicas
            cant_especies = resultados[col_sci_name].dropna().nunique() if col_sci_name else 0
            
            # 2. Cantidad de observadores
            cant_observadores = resultados[col_obs].dropna().nunique() if col_obs else 0

            # 3. Países representados (Limpiamos nulos y pasamos a lista)
            if col_country:
                paises_lista = resultados[col_country].dropna().unique().tolist()
                paises_str = ", ".join(paises_lista) if paises_lista else "Ninguno"
            else:
                paises_str = "Información de país no disponible en este dataset"
                
            # 4. Provincias representadas
            if col_prov:
                prov_lista = resultados[col_prov].dropna().unique().tolist()
                # Si hay muchas provincias, evitamos que ocupe 3 pantallas de largo
                if len(prov_lista) > 20:
                    prov_str = f"{', '.join(prov_lista[:20])} ... (+ {len(prov_lista) - 20} más)"
                else:
                    prov_str = ", ".join(prov_lista) if prov_lista else "Ninguna"
            else:
                prov_str = "Información de provincia no disponible en este dataset"
            
            # Renderizamos usando columnas para que quede balanceado en pantalla
            col_res1, col_res2 = st.columns(2)
            
            with col_res1:
                st.metric(label="🧬 Especies Únicas", value=cant_especies)
                st.metric(label="👁️ Observadores Diferentes", value=cant_observadores)
                
            with col_res2:
                st.write("**🌎 Países Representados:**")
                st.info(paises_str)
                st.write("**🗺️ Provincias Representadas:**")
                st.info(prov_str)
        else:
            st.info("No se encontraron registros que coincidan con los criterios de búsqueda.")
    else:
        st.info("👈 Completá los criterios de búsqueda para visualizar los resultados.")