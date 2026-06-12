from pathlib import Path
import sys
import streamlit as st
import plotly.express as px
import pandas as pd
from components.sidebar import render_sidebar
from utils.ejercicio9 import get_dataframe

BASE_DIR = Path(__file__).resolve().parents[2]
SRC_DIR = BASE_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.append(str(SRC_DIR))

from ejercicio2 import get_porcentaje_nulos
from ejercicio3 import latitud_valida, longitud_valida, verificar_fecha

# Configuración inicial de la página
st.set_page_config(page_title="Visualización", page_icon="📊", layout="wide")
render_sidebar()

st.title("📊 Visualización de Datos")
st.write("Exploración gráfica de la distribución y características de los datos de biodiversidad.")
st.markdown("---")

# Obtener el dataset seleccionado
dataset_seleccionado = st.session_state.get("dataset_seleccionado", "Seleccionar...")

if dataset_seleccionado != "Seleccionar...":
    try:
        # Cargar los datos
        df = get_dataframe(dataset_seleccionado)
        
        st.subheader("🌎 Distribución Geográfica")
        
        # 1. Determinar la columna a utilizar según 'country'
        columna_geo = None
        titulo_grafico = ""
        etiqueta_eje = ""
        
        # Verificamos si existe la columna country y si tiene más de 1 valor único
        if 'country' in df.columns and df['country'].dropna().nunique() > 1:
            columna_geo = 'country'
            titulo_grafico = "Cantidad de registros por País"
            etiqueta_eje = "País"
        elif 'stateProvince' in df.columns and df['stateProvince'].dropna().nunique() > 0:
            columna_geo = 'stateProvince'
            titulo_grafico = "Cantidad de registros por Provincia/Estado"
            etiqueta_eje = "Provincia / Estado"
        elif 'locality' in df.columns:
            columna_geo = 'locality'
            titulo_grafico = "Cantidad de registros por Provincia/Estado"
            etiqueta_eje = "Provincia / Estado"
            
        if columna_geo:
            # --- LÓGICA DE EXTRACCIÓN, NORMALIZACIÓN Y MAPEO ---
            if columna_geo in ['stateProvince', 'locality']:
                # 1. Extraemos el último elemento después de la coma y borramos espacios extra
                serie_base = df[columna_geo].dropna().astype(str).str.split(',').str[-1].str.strip()
                
                # 2. Normalizamos el texto (minúsculas y sin acentos) para evitar errores de tipeo al comparar
                serie_norm = (
                    serie_base.str.lower()
                    .str.normalize('NFKD')
                    .str.encode('ascii', errors='ignore')
                    .str.decode('utf-8')
                    .str.strip()
                )
                
                # 3. Diccionario oficial: mapea el texto plano al nombre estandarizado (así colapsamos duplicados)
                provincias_map = {
                    'buenos aires': 'Buenos Aires',
                    'caba': 'CABA',
                    'ciudad autonoma de buenos aires': 'CABA',
                    'catamarca': 'Catamarca',
                    'chaco': 'Chaco',
                    'chubut': 'Chubut',
                    'cordoba': 'Córdoba',
                    'corrientes': 'Corrientes',
                    'entre rios': 'Entre Ríos',
                    'formosa': 'Formosa',
                    'jujuy': 'Jujuy',
                    'la pampa': 'La Pampa',
                    'la rioja': 'La Rioja',
                    'mendoza': 'Mendoza',
                    'misiones': 'Misiones',
                    'neuquen': 'Neuquén',
                    'rio negro': 'Río Negro',
                    'salta': 'Salta',
                    'san juan': 'San Juan',
                    'san luis': 'San Luis',
                    'santa cruz': 'Santa Cruz',
                    'santa fe': 'Santa Fe',
                    'santiago del estero': 'Santiago del Estero',
                    'tierra del fuego': 'Tierra del Fuego',
                    'tucuman': 'Tucumán'
                }
                
                # 4. Reemplazamos los valores. Lo que no coincida se vuelve NaN y pasa a ser "Otros"
                serie_geo = serie_norm.map(provincias_map).fillna("Otros")
                
                # Forzamos los títulos solicitados para ambos casos de provincias
                titulo_grafico = "Cantidad de registros por Provincia/Estado"
                etiqueta_eje = "Provincia / Estado"
            else:
                serie_geo = df[columna_geo].dropna()

            # 2. Slider para elegir la cantidad de elementos
            # Calcular la cantidad total de categorías únicas en esta columna
            total_categorias = int(serie_geo.nunique())
            
            if total_categorias > 0:
                # Configurar los límites del slider según el dataset
                # El máximo será el total de categorías reales encontradas
                max_slider = total_categorias
                
                # El mínimo será 1, o 5 si el dataset tiene suficientes datos
                min_slider = min(5, total_categorias)
                
                # El valor inicial por defecto (ej: 10, pero si hay menos, se ajusta al máximo)
                default_slider = min(10, total_categorias)
                
                # Control deslizante dinámico
                top_n = st.slider(
                    f"Seleccione cuántos elementos mostrar de {etiqueta_eje.lower()}(s):", 
                    min_value=min_slider, 
                    max_value=max_slider, 
                    value=default_slider,
                    step=1
                )
            
            # 3. Procesamiento de los datos para el gráfico
            # Limpiamos nulos, contamos las frecuencias y tomamos los Top N
            df_conteo = serie_geo.value_counts().head(top_n).reset_index()
            # Renombramos las columnas para que Plotly las interprete correctamente
            df_conteo.columns = [etiqueta_eje, 'Cantidad de Registros']
            
            # 4. Generación del gráfico con Plotly
            fig = px.bar(
                df_conteo, 
                x=etiqueta_eje, 
                y='Cantidad de Registros',
                title=f"{titulo_grafico} (Top {top_n})",
                color='Cantidad de Registros', # Agrega color según la cantidad para mejor visualización
                color_continuous_scale='Viridis', # Escala de colores
                text_auto=True # Muestra el número sobre cada barra
            )
            
            # Etiquetas y leyenda
            fig.update_layout(
                xaxis_title=etiqueta_eje,
                yaxis_title="Cantidad",
                coloraxis_colorbar_title="Registros",
                xaxis={'categoryorder':'total descending'} # Asegura que se ordenen de mayor a menor
            )
            
            # Renderizar el gráfico en Streamlit
            st.plotly_chart(fig, use_container_width=True)
            
        else:
            st.warning("El dataset actual no contiene columnas geográficas válidas (country, stateProvince o locality).")
            
    except Exception as e:
        st.error(f"Ocurrió un error al procesar los datos para la visualización: {e}")


    st.markdown("---")
    st.subheader("🗓️ Evolución Temporal por Año")

    if 'eventDate' in df.columns:
        # Extraer año
        df_temp = df[['eventDate']].copy()
        df_temp['eventDate_str'] = df_temp['eventDate'].astype(str).str.strip()
        df_temp['Año'] = df_temp['eventDate_str'].str.extract(r'^(\d{4})')
        
        # Identificar nulos
        es_invalido = df_temp['eventDate'].isna() | df_temp['Año'].isna()
        excluidos = int(es_invalido.sum())
        
        st.metric("Registros excluidos por fecha inválida:", excluidos)

        # Preparar datos para gráfico
        df_años = df_temp[~es_invalido]['Año'].value_counts().reset_index()
        df_años.columns = ['Año', 'Cantidad']
        df_años['Año'] = df_años['Año'].astype(int)
        df_años = df_años.sort_values(by='Año')

        fig_lineas = px.line(df_años, x='Año', y='Cantidad', markers=True, 
                             title="Registros por año")
        fig_lineas.update_xaxes(tickformat="d")
        st.plotly_chart(fig_lineas, use_container_width=True)
    else:
        st.warning("El dataset no contiene la columna 'eventDate'.")

    st.markdown("---")
    st.subheader("🧬 Distribución Taxonómica")

    # 1. Diccionario para mapear la opción amigable con la columna real del DataFrame
    opciones_taxonomia = {
        "Clase": "class",
        "Orden": "order",
        "Familia": "family"
    }

    # 2. Selector desplegable para el usuario
    nivel_seleccionado = st.selectbox(
        "Seleccione el nivel taxonómico a explorar:",
        options=list(opciones_taxonomia.keys())
    )

    # Obtenemos el nombre exacto de la columna de los datos
    columna_tax = opciones_taxonomia[nivel_seleccionado]

    # 3. Controlamos que la columna exista en el DataFrame actual
    if columna_tax in df.columns:
        # Limpiamos nulos y contamos frecuencias
        df_tax = df[columna_tax].dropna().value_counts().reset_index()
        df_tax.columns = [nivel_seleccionado, 'Cantidad']

        # 4. Agrupación para que no colapse visualmente si hay muchas categorías
        if len(df_tax) > 15:
            df_top = df_tax.head(15)
            cantidad_otros = df_tax.iloc[15:]['Cantidad'].sum()
            df_otros = pd.DataFrame({nivel_seleccionado: ['Otros'], 'Cantidad': [cantidad_otros]})
            df_tax_final = pd.concat([df_top, df_otros], ignore_index=True)
        else:
            df_tax_final = df_tax

        # 5. Generación del gráfico de torta
        fig_torta = px.pie(
            df_tax_final, 
            names=nivel_seleccionado, 
            values='Cantidad', 
            title=f"Distribución de registros por {nivel_seleccionado}",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        
        # Configuramos para que muestre el porcentaje y la etiqueta adentro de las porciones
        fig_torta.update_traces(textposition='inside', textinfo='percent+label')
        
        # Mostramos la leyenda lateral por si alguna etiqueta queda muy junta en la torta
        fig_torta.update_layout(showlegend=True)

        # Renderizar en la app de Streamlit
        st.plotly_chart(fig_torta, use_container_width=True)
    else:
        st.warning(f"El dataset seleccionado no contiene la columna taxonómica '{columna_tax}'.")

    st.markdown("---")
    st.subheader("📈 Completitud de los Datos")

    try:
        # 1. Reutilizamos la función del Ejercicio 2.F
        dict_nulos = get_porcentaje_nulos(dataset_seleccionado)
        
        if dict_nulos:
            # 2. Transformamos el diccionario en un DataFrame para Plotly
            df_completitud = pd.DataFrame(list(dict_nulos.items()), columns=['Columna', 'Porcentaje_Nulos'])
            
            # 3. Calculamos la completitud (porcentaje de datos NO nulos)
            df_completitud['Completitud (%)'] = 100 - df_completitud['Porcentaje_Nulos']
            
            # 4. Ordenamos de mayor a menor completitud
            # Usamos ascending=True porque Plotly grafica de abajo hacia arriba en barras horizontales
            df_completitud = df_completitud.sort_values(by='Completitud (%)', ascending=True)
            
            # 5. Ajuste dinámico de altura: si hay muchas columnas (ej. 50), el gráfico necesita más alto
            alto_dinamico = max(500, len(df_completitud) * 25)
            
            # 6. Generamos el gráfico de barras horizontales
            fig_completitud = px.bar(
                df_completitud,
                x='Completitud (%)',
                y='Columna',
                orientation='h', # 'h' indica que es horizontal
                title=f"Porcentaje de completitud por columna — {dataset_seleccionado}",
                color='Completitud (%)',
                color_continuous_scale='RdYlGn', # Escala de Rojo a Verde
                text_auto='.2f' # Muestra el porcentaje exacto con 2 decimales
            )
            
            # 7. Mejoramos el diseño del layout
            fig_completitud.update_layout(
                xaxis_title="Porcentaje de datos no nulos (%)",
                yaxis_title="Columnas",
                height=alto_dinamico,
                yaxis={'categoryorder': 'total ascending'} # Refuerza el orden visual
            )
            
            # 8. Renderizamos en Streamlit
            st.plotly_chart(fig_completitud, use_container_width=True)
            
        else:
            st.warning("No se pudo obtener la información de nulos para este dataset.")
            
    except Exception as e:
        st.error(f"Ocurrió un error al generar el gráfico de completitud: {e}")

else:
    st.info("👈 Por favor, seleccione un dataset en el panel lateral para visualizar los gráficos.")

st.markdown("---")
st.subheader("📋 Tabla Comparativa General")

# 1. Búsqueda dinámica y recursiva
ruta_procesados = BASE_DIR / "processed_datasets"
archivos_procesados = []

if ruta_procesados.exists():
    # rglob() busca en processed_datasets y en CUALQUIER subcarpeta que exista
    archivos_procesados.extend(ruta_procesados.rglob("*.csv"))
    archivos_procesados.extend(ruta_procesados.rglob("*.txt"))

datos_comparativos = []

# 2. Iteramos sobre los archivos encontrados dinámicamente
for ruta in archivos_procesados:
    try:
        # Leemos solo la primera línea del archivo para ver cómo está separado
        with open(ruta, 'r', encoding='utf-8') as f:
            primera_linea = f.readline()
            # Si el encabezado tiene una tabulación, es \t. Si no, asumimos coma.
            separador = '\t' if '\t' in primera_linea else ','

        # Leemos el archivo con el separador detectado
        df_ds = pd.read_csv(ruta, sep=separador, low_memory=False)
        
        total_registros = len(df_ds)
        if total_registros == 0:
            continue
        
        # El nombre del dataset será el nombre de la carpeta donde se encontró
        nombre_dataset = ruta.parent.name
        
        # --- Cálculo de Coordenadas Válidas ---
        pct_coords = 0.0
        if 'decimalLatitude' in df_ds.columns and 'decimalLongitude' in df_ds.columns:
            # 1. Rellenamos los NaN con string vacío y forzamos el tipo texto para evitar el error 'float'
            lat_limpia = df_ds['decimalLatitude'].fillna("").astype(str)
            lon_limpia = df_ds['decimalLongitude'].fillna("").astype(str)
            
            # 2. Aplicamos tus funciones de ejercicio3.py
            lat_valida = lat_limpia.apply(latitud_valida)
            lon_valida = lon_limpia.apply(longitud_valida)
            
            # 3. Como las funciones dejan pasar a los vacíos con True, 
            # acá sumamos la restricción de que sí o sí tengan texto para la estadística
            tienen_datos = (lat_limpia.str.strip() != "") & (lon_limpia.str.strip() != "")
            
            coords_validas = (lat_valida & lon_valida & tienen_datos).sum()
            pct_coords = (coords_validas / total_registros) * 100
        
        # --- Cálculo de Fechas Válidas ---
        pct_fecha = 0.0
        if 'eventDate' in df_ds.columns:
            # Mismo tratamiento: evitamos los NaN
            fechas_limpias = df_ds['eventDate'].fillna("").astype(str)
            
            # Aplicamos la función verificar_fecha solo si hay algo escrito, si está vacío es False
            fechas_validas = fechas_limpias.apply(
                lambda x: verificar_fecha(x)[0] if x.strip() != "" else False
            ).sum()
            
            pct_fecha = (fechas_validas / total_registros) * 100
        
        # --- Cálculo de Completitud General ---
        pct_completitud = 0.0
        
        # ruta.stem le pasa el nombre exacto a tu función
        dict_nulos = get_porcentaje_nulos(ruta.stem)
        
        if dict_nulos:
            promedio_nulos = sum(dict_nulos.values()) / len(dict_nulos)
            pct_completitud = 100 - promedio_nulos
        
        # Guardamos la métrica
        datos_comparativos.append({
            "Dataset": nombre_dataset,
            "Cantidad de Registros": total_registros,
            "Coordenadas Válidas (%)": round(pct_coords, 2),
            "Fecha Válida (%)": round(pct_fecha, 2),
            "Campos Completados (%)": round(pct_completitud, 2)
        })
        
    except Exception as e:
        st.error(f"Error procesando '{ruta.name}': {e}")

# 3. Renderizar la tabla comparativa
if len(datos_comparativos) > 1:
    df_comparativa = pd.DataFrame(datos_comparativos)
    
    st.dataframe(
        df_comparativa.style.format({
            "Coordenadas Válidas (%)": "{:.2f}%",
            "Fecha Válida (%)": "{:.2f}%",
            "Campos Completados (%)": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )
elif len(datos_comparativos) == 1:
    st.info("ℹ️ Se encontró solo 1 dataset procesado. Procesá al menos uno más para visualizar la comparativa.")
else:
    st.warning("No se encontraron datasets procesados para armar la tabla. Asegurate de que la carpeta 'processed_datasets' contenga archivos.")