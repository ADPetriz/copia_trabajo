import streamlit as st
from datetime import datetime
import pandas as pd
from pandas.errors import EmptyDataError
from utils.ejercicio9 import get_dataframe
def render_sidebar():
    """
    Renderiza los elementos comunes y personalizados de la barra lateral.
    Streamlit ya incluye el menú de páginas automáticamente aquí arriba.
    """
    # Dejamos un espacio abajo del menú de páginas automático
    st.sidebar.markdown("---")
    datasets_disponibles = ['Seleccionar...' ,
                           'IADIZA' , 
                           'XENO' , 
                           'INAT']
    if "dataset_seleccionado" not in st.session_state:
        st.session_state.dataset_seleccionado = "Seleccionar..."
    if "total_registros" not in st.session_state:
        st.session_state.total_registros = 0
    if "fecha_seleccion" not in st.session_state:
        st.session_state.fecha_seleccion = None

    def al_cambiar_dataset():
        seleccion = st.session_state.selector_key
        st.session_state.dataset_seleccionado = seleccion
        
        if seleccion != "Seleccionar...":
            try:
                # Usamos tu función para levantar el DataFrame
                df = get_dataframe(seleccion)
                
                # [Ejercicio 1.C] Extraemos la cantidad de registros usando Pandas
                st.session_state.total_registros = df.shape[0]
                st.session_state.fecha_seleccion = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            except EmptyDataError:
                st.sidebar.warning("⚠️ El dataset seleccionado está vacío.")
                st.session_state.total_registros = 0
                st.session_state.fecha_seleccion = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            except Exception as e:
                st.sidebar.error("No se encontró el dataset seleccionado.")
                st.session_state.total_registros = 0
                st.session_state.fecha_seleccion = None
        else:
            st.session_state.total_registros = 0
            st.session_state.fecha_seleccion = None
    indice_actual = datasets_disponibles.index(st.session_state.dataset_seleccionado)

    st.sidebar.selectbox(
        "Elija el dataset con el que desea trabajar:",
        options=datasets_disponibles,
        index=indice_actual,
        key="selector_key",
        on_change=al_cambiar_dataset
    )
    st.sidebar.markdown("---")
    st.sidebar.subheader("Información del Dataset")
    
    if st.session_state.dataset_seleccionado != "Seleccionar...":
        # Mostrar los indicadores requeridos
        st.sidebar.markdown(f"**Nombre:** {st.session_state.dataset_seleccionado}")
        st.sidebar.markdown(f"**Registros:** {st.session_state.total_registros:,} filas")
        st.sidebar.markdown(f"**Seleccionado el:** {st.session_state.fecha_seleccion}")
    else:
        st.sidebar.warning("⚠️ No se ha seleccionado ningún dataset aún.")
        
    st.sidebar.markdown("---")

    st.markdown(
        """
        <style>
        [data-testid="stSidebarNav"] ul li:has(a[href*="ficha_de_datos"]) {
            display: none !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    