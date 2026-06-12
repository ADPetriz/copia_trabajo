import streamlit as st
import pandas as pd
import folium
import numpy as np
from pathlib import Path
from streamlit_folium import st_folium
from src.ejercicio3 import latitud_valida , longitud_valida

st.set_page_config(page_title="Detalle de Ocurrencia", layout="wide")

# es la unica forma que encontre para ocultar la sidebar
st.markdown(
    "<style>#sidebar-column {display: none;} [data-testid='stSidebar'] {display: none;}</style>", 
    unsafe_allow_html=True
)

def renderizar_multimedia(dataset_nombre, id_registro):
    """
    Cruza el ID del registro clickeado con los archivos de extensión multimedia
    del dataset correspondiente, filtrando espectrogramas en Xeno-canto.
    """
    base_dir = Path(__file__).resolve().parents[2] / "raw_datasets"
    dataset_nombre = str(dataset_nombre).upper()
    
    # Configurar rutas y separadores según el dataset
    if dataset_nombre == "INAT":
        ruta_media = base_dir / "INAT" / "media.csv"
        sep = ","
    elif dataset_nombre == "XENO":
        ruta_media = base_dir / "XENO" / "Multimedia.txt"
        sep = ","
    elif dataset_nombre == "IADIZA":
        ruta_media = base_dir / "IADIZA" / "multimedia.txt"
        sep = "\t"
    else:
        return
    
    if not ruta_media.exists():
        st.warning(f"No se encontró el archivo de extensión multimedia en: {ruta_media}")
        return
    
    try:
         # Cargar archivo multimedia
        df_media = pd.read_csv(ruta_media, sep=sep, low_memory=False)

        # Identificar la columna que actúa como clave foránea (ID)
        col_id = 'CoreId' if 'CoreId' in df_media.columns else ('id' if 'id' in df_media.columns else ('gbifID' if 'gbifID' in df_media.columns else None))
        col_url = 'identifier' if 'identifier' in df_media.columns else ('accessURI' if 'accessURI' in df_media.columns else None)

        if not col_id or not col_url:
            st.error("El archivo multimedia no tiene la estructura DwC estándar (falta coreid o identifier).")
            return
        
    # Cruzar datos por ID
        media_filtrada = df_media[df_media[col_id].astype(str).str.strip() == str(id_registro).strip()]
        
        if media_filtrada.empty:
            st.info("No hay archivos multimedia crudos asociados a este registro en la extensión DwC.")
            return
            
        st.markdown(f"#### 📷 Archivos adjuntos para el ID: `{id_registro}`")
        
        cols = st.columns(3) # Grilla para organizar las fotos
        idx_col = 0
        elementos_mostrados = 0
        
        for _, row in media_filtrada.iterrows():
            url = str(row[col_url]).strip()
            formato = str(row.get('format', row.get('type', ''))).lower()
            
            # REGLAS XENO-CANTO: Solo sonidos, filtrar espectrogramas
            if dataset_nombre == "XENO":
                # Verificamos que sea un audio (por tipo MIME o por extensión)
                if 'audio' in formato or url.lower().endswith(('.mp3', '.wav')):
                    st.audio(url)
                    elementos_mostrados += 1
                else:
                    continue # Descartamos espectrogramas
            
            # REGLAS RESTO DE DATASETS: Imágenes y Sonidos
            else:
                if 'image' in formato or url.lower().endswith(('.jpg', '.jpeg', '.png')):
                    with cols[idx_col % 3]:
                        st.image(url, use_container_width=True)
                    idx_col += 1
                    elementos_mostrados += 1
                elif 'audio' in formato or url.lower().endswith(('.mp3', '.wav')):
                    st.audio(url)
                    elementos_mostrados += 1
                    
        if elementos_mostrados == 0 and dataset_nombre == "XENO":
            st.info("Solo se encontraron espectrogramas u otros formatos no audibles (fueron filtrados).")
            
    except Exception as e:
        st.error(f"Error procesando el archivo multimedia: {e}")

# -----------------------------------------------------------------------------

registro = st.session_state.get("registro_seleccionado", st.session_state.get("datos_seleccionados"))
resultados = st.session_state.get("resultados_busqueda")
dataset_actual = st.session_state.get("dataset_seleccionado", "")

if registro is not None:


    st.title(f"📄 Ficha Detallada: {registro.get('gbifID', registro.get('id', 'Sin ID'))}")
    st.markdown("---")
    

    if resultados is not None:
        st.markdown("### 🗺️ Ubicación Geográfica y Multimedia")
        st.write("💡 *Hacé clic en cualquier marcador del mapa para cargar sus fotos o sonidos.*")
        
        # Identificamos las columnas de coordenadas en el DataFrame
        col_lat = 'decimalLatitude' if 'decimalLatitude' in resultados.columns else ('latitudeDecimal' if 'latitudeDecimal' in resultados.columns else None)
        col_lng = 'decimalLongitude' if 'decimalLongitude' in resultados.columns else ('longitudeDecimal' if 'longitudeDecimal' in resultados.columns else None)
        
        # Mapeo dinámico de variables para el criterio de color
        col_sci_name = 'scientificName' if 'scientificName' in resultados.columns else None
        col_obs = 'recordedBy' if 'recordedBy' in resultados.columns else None
        col_country = 'countryCode' if 'countryCode' in resultados.columns else ('country' if 'country' in resultados.columns else None)

        if col_lat and col_lng:
            
            # 1. Convertimos a string y limpiamos espacios para tus funciones (manejando nulos)
            lats_str = resultados[col_lat].fillna("").astype(str).str.strip()
            lngs_str = resultados[col_lng].fillna("").astype(str).str.strip()
            
            # 2. Creamos la máscara con tus funciones. Si están vacías (lat != ""), las saltamos para el mapa
            mask_validas = [
                latitud_valida(lat) and longitud_valida(lng) and lat != "" and lng != ""
                for lat, lng in zip(lats_str, lngs_str)
            ]
            
            df_mapa = resultados[mask_validas].copy()
            df_mapa[col_lat] = pd.to_numeric(df_mapa[col_lat])
            df_mapa[col_lng] = pd.to_numeric(df_mapa[col_lng])
            
            # Informar cantidad de registros excluidos
            registros_excluidos = len(resultados) - len(df_mapa)
            if registros_excluidos > 0:
                st.warning(f"⚠️ Se excluyeron **{registros_excluidos}** registros del mapa por contener coordenadas inválidas o nulas.")
            else:
                st.success("✅ Todos los registros de la búsqueda cuentan con coordenadas válidas.")
                
            if not df_mapa.empty:
                # Selector de criterio de color solicitado por el usuario
                criterios_color = {}
                if col_sci_name: criterios_color["🧬 Especie (scientificName)"] = col_sci_name
                if col_country: criterios_color["🌎 País"] = col_country
                if col_obs: criterios_color["👁️ Observador / Institución (recordedBy)"] = col_obs
                
                if criterios_color:
                    criterio_seleccionado = st.selectbox(
                        "Seleccioná el criterio para colorear los puntos del mapa:",
                        options=list(criterios_color.keys())
                    )
                    columna_color = criterios_color[criterio_seleccionado]
                    df_mapa[columna_color] = df_mapa[columna_color].fillna("No especificado").astype(str)
                else:
                    columna_color = None

                # Generación del mapa centrado en el promedio de las coordenadas válidas
                centro_lat = df_mapa[col_lat].mean()
                centro_lng = df_mapa[col_lng].mean()
                
                m = folium.Map(location=[centro_lat, centro_lng], zoom_start=3, control_scale=True)
                
                # Paleta de colores nativos de Folium
                colores_folium = [
                    'blue', 'red', 'green', 'purple', 'orange', 'darkred', 
                    'lightred', 'darkblue', 'darkgreen', 'cadetblue', 
                    'darkpurple', 'pink', 'lightblue', 'lightgreen', 'gray'
                ]
                
                if columna_color:
                    categorias_unicas = df_mapa[columna_color].unique()
                    color_mapping = {
                        cat: colores_folium[i % len(colores_folium)] 
                        for i, cat in enumerate(categorias_unicas)
                    }

                # Identificador universal del dataset actual
                col_id_df = 'gbifID' if 'gbifID' in df_mapa.columns else ('id' if 'id' in df_mapa.columns else 'occurrenceID')
                
                # Renderizar los marcadores circulares
                for _, fila in df_mapa.iterrows():
                    lat = fila[col_lat]
                    lng = fila[col_lng]
                    color_punto = color_mapping[fila[columna_color]] if columna_color else 'blue'
                    
                    texto_popup = f"""
                    <div style="font-family: sans-serif; font-size: 12px;">
                         <strong>ID:</strong> {fila.get(col_id_df, 'N/A')}<br>
                        <strong>Criterio:</strong> {fila[columna_color] if columna_color else 'N/A'}<br>
                        <strong>Click para ver multimedia</strong>
                    </div>
                    """
                    
                    folium.CircleMarker(
                        location=[lat, lng],
                        radius=6,
                        popup=folium.Popup(texto_popup, max_width=300),
                        color=color_punto,
                        fill=True,
                        fill_color=color_punto,
                        fill_opacity=0.7
                    ).add_to(m)
                
                # Renderizamos el mapa CAPTURANDO los clics del usuario
                st_data = st_folium(m, use_container_width=True, height=500, returned_objects=["last_object_clicked"])

                # Si el usuario hizo clic en un marcador, buscamos el ID y renderizamos su multimedia
                if st_data and st_data.get("last_object_clicked"):
                    lat_click = st_data["last_object_clicked"]["lat"]
                    lng_click = st_data["last_object_clicked"]["lng"]

                    # Buscamos la fila exacta usando una tolerancia por el redondeo de los mapas
                    match = df_mapa[
                        np.isclose(df_mapa[col_lat], lat_click, atol=1e-5) & 
                        np.isclose(df_mapa[col_lng], lng_click, atol=1e-5)
                    ]
                    
                    if not match.empty:
                        registro_clickeado = match.iloc[0]
                        id_click = registro_clickeado.get(col_id_df)
                        
                        st.markdown("---")
                        # Llamamos a nuestra función de cruce de datos
                        renderizar_multimedia(dataset_actual, id_click)
            else:
                st.info("No quedan registros con coordenadas válidas para mostrar en el mapa.")
        else:
            st.error("❌ El dataset actual no cuenta con las columnas estándar 'decimalLatitude' y 'decimalLongitude'.")

    # Botón único de retorno (limpio al final)
    st.markdown("---")
    if st.button("⬅️ Volver a Búsqueda"):
        st.switch_page("pages/busqueda.py")

else:
    st.warning("⚠️ No se han seleccionado ocurrencias ni registros.")
    if st.button("Ir a Búsqueda"):
        st.switch_page("pages/busqueda.py")