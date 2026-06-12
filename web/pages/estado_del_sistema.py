from pathlib import Path

import pandas as pd
import streamlit as st
from components.sidebar import render_sidebar


st.set_page_config(page_title="Estado del Sistema", page_icon="📈", layout="wide")

render_sidebar()

st.title("📈 Estado del Sistema")
st.subheader("Visualización de logs de modificaciones")


# =========================================================================
# EJERCICIO 4.E - FILTROS Y MÉTRICAS DEL LOG
# =========================================================================

BASE_DIR = Path(__file__).resolve().parents[2]
RUTA_LOG = BASE_DIR / "logs" / "operations.log"


def leer_log():
    """Lee el archivo de logs y lo convierte en un DataFrame."""
    registros = []

    if not RUTA_LOG.exists():
        return pd.DataFrame()

    with open(RUTA_LOG, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            partes = linea.strip().split("|")

            if len(partes) >= 4:
                fecha = partes[0].strip()
                dataset = partes[1].strip()
                operacion = partes[2].strip()
                cantidad = partes[3].strip().split()[0]
                estado = "OK"

                if len(partes) >= 5:
                    estado = partes[4].strip()

                registros.append({
                    "fecha": fecha,
                    "dataset": dataset,
                    "operacion": operacion,
                    "registros afectados": cantidad,
                    "estado": estado
                })

    return pd.DataFrame(registros)


def colorear_estado(valor):
    if valor == "OK":
        return "color: green; font-weight: bold"
    elif valor == "ERROR":
        return "color: red; font-weight: bold"
    return ""


df_log = leer_log()

if df_log.empty:
    st.warning("No hay registros disponibles en el log.")

else:
    df_log["fecha"] = pd.to_datetime(df_log["fecha"], errors="coerce")

    st.markdown("### Filtros")

    operaciones = ["Todas", "INSERT", "UPDATE", "DELETE", "ERROR"]

    operacion_seleccionada = st.selectbox(
        "Filtrar por tipo de operación",
        operaciones
    )

    fecha_minima = df_log["fecha"].min().date()
    fecha_maxima = df_log["fecha"].max().date()

    rango_fechas = st.date_input(
        "Filtrar por rango de fechas",
        value=(fecha_minima, fecha_maxima),
        min_value=fecha_minima,
        max_value=fecha_maxima
    )

    df_filtrado = df_log.copy()

    if operacion_seleccionada != "Todas":
        if operacion_seleccionada == "ERROR":
            df_filtrado = df_filtrado[df_filtrado["estado"] == "ERROR"]
        else:
            df_filtrado = df_filtrado[df_filtrado["operacion"] == operacion_seleccionada]

    if len(rango_fechas) == 2:
        fecha_desde = pd.to_datetime(rango_fechas[0])
        fecha_hasta = pd.to_datetime(rango_fechas[1])

        df_filtrado = df_filtrado[
            (df_filtrado["fecha"] >= fecha_desde)
            & (df_filtrado["fecha"] <= fecha_hasta)
        ]

    st.markdown("### Métricas resumidas")

    total_insert = len(df_log[df_log["operacion"] == "INSERT"])
    total_update = len(df_log[df_log["operacion"] == "UPDATE"])
    total_delete = len(df_log[df_log["operacion"] == "DELETE"])
    total_error = len(df_log[df_log["estado"] == "ERROR"])

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Inserciones", total_insert)
    col2.metric("Actualizaciones", total_update)
    col3.metric("Eliminaciones", total_delete)
    col4.metric("Errores", total_error)

    st.markdown("### Logs filtrados")

    st.write(f"Cantidad de registros encontrados: **{len(df_filtrado)}**")

    df_estilado = df_filtrado.style.map(
    colorear_estado,
    subset=["estado"]
    )

    st.dataframe(
        df_estilado,
        use_container_width=True
    )