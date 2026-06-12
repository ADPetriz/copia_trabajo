import sys
import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime

# Rutas base del proyecto
# parents[0] = web/pages/
# parents[1] = web/
# parents[2] = raíz del proyecto (code/)
BASE_DIR = Path(__file__).resolve().parents[2]
SRC_DIR = BASE_DIR / "src"
WEB_DIR = BASE_DIR / "web"

if str(SRC_DIR) not in sys.path:
    sys.path.append(str(SRC_DIR))
if str(WEB_DIR) not in sys.path:
    sys.path.append(str(WEB_DIR))

from components.sidebar import render_sidebar

st.set_page_config(page_title="Datasets", page_icon="📂", layout="wide")
render_sidebar()
st.title("📂 Exploración de Datasets")

# Carpetas del proyecto
RAW_DIR = BASE_DIR / "raw_datasets"
DOCUMENTATION_DIR = BASE_DIR / "documentation"

# Archivos principales de cada dataset y su separador
DATASETS_PRINCIPALES = {
    "IADIZA": {"archivo": "occurrence.txt", "separador": "\t"},
    "INAT":   {"archivo": "observations.csv", "separador": ","},
    "XENO":   {"archivo": "Occurrence.txt", "separador": ","},
}

# =============================================================================
# EJERCICIO 5.A — Tabla con todos los datasets disponibles
# =============================================================================

st.subheader("Datasets disponibles")

datasets_encontrados = []

for nombre_dataset, config in DATASETS_PRINCIPALES.items():
    ruta_archivo = RAW_DIR / nombre_dataset / config["archivo"]
    if ruta_archivo.exists():
        tamanio_mb = ruta_archivo.stat().st_size / (1024 * 1024)
        fecha_modificacion = datetime.fromtimestamp(
            ruta_archivo.stat().st_mtime
        ).strftime("%d/%m/%Y %H:%M:%S")
        datasets_encontrados.append({
            "Nombre": config["archivo"],
            "Dataset": nombre_dataset,
            "Tamaño (MB)": round(tamanio_mb, 3),
            "Última modificación": fecha_modificacion,
            "_ruta": str(ruta_archivo),
            "_separador": config["separador"],
        })

if datasets_encontrados:
    df_tabla = pd.DataFrame(datasets_encontrados).drop(columns=["_ruta", "_separador"])
    st.dataframe(df_tabla, use_container_width=True, hide_index=True)
else:
    st.warning("No se encontraron datasets.")

# =============================================================================
# EJERCICIO 5.B — Detalle de un dataset seleccionado
# =============================================================================

st.divider()
st.subheader("Detalle de un dataset")

if datasets_encontrados:
    opciones = [d["Dataset"] for d in datasets_encontrados]
    seleccion = st.selectbox("Seleccioná un dataset para ver su información detallada:", opciones)

    if seleccion:
        idx = opciones.index(seleccion)
        dataset_info = datasets_encontrados[idx]
        ruta_archivo = Path(dataset_info["_ruta"])
        separador = dataset_info["_separador"]

        try:
            df = pd.read_csv(ruta_archivo, sep=separador, encoding="utf-8", low_memory=False)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Cantidad de registros", f"{len(df):,}")
            with col2:
                st.metric("Cantidad de columnas", len(df.columns))

            st.markdown("#### Columnas del dataset")
            st.dataframe(
                pd.DataFrame({"Columna": df.columns.tolist()}),
                use_container_width=True,
                hide_index=True,
            )

            st.markdown("#### Porcentaje de valores nulos por columna")
            nulos = df.isnull().mean() * 100
            nulos_df = pd.DataFrame({
                "Columna": nulos.index,
                "% Nulos": nulos.values.round(2),
            }).sort_values("% Nulos", ascending=False)
            st.dataframe(nulos_df, use_container_width=True, hide_index=True)

        except Exception as e:
            st.error(f"Error al cargar el dataset: {e}")
else:
    st.info("No hay datasets disponibles para mostrar.")

# =============================================================================
# EJERCICIO 5.C — Tabla comparativa de todos los datasets
# =============================================================================

st.divider()
st.subheader("Tabla comparativa de datasets")

if datasets_encontrados:
    comparativa = []

    for d in datasets_encontrados:
        ruta_archivo = Path(d["_ruta"])
        separador = d["_separador"]

        try:
            df = pd.read_csv(ruta_archivo, sep=separador, encoding="utf-8", low_memory=False)
            total = len(df)

            # Coordenadas válidas
            if "decimalLatitude" in df.columns and "decimalLongitude" in df.columns:
                col_lat, col_lon = "decimalLatitude", "decimalLongitude"
            elif "latitudeDecimal" in df.columns and "longitudeDecimal" in df.columns:
                col_lat, col_lon = "latitudeDecimal", "longitudeDecimal"
            else:
                col_lat, col_lon = None, None

            if col_lat and col_lon:
                coords_validas = df[
                    df[col_lat].notna() & df[col_lon].notna()
                ].shape[0]
                pct_coords = round(coords_validas / total * 100, 2) if total > 0 else 0
            else:
                pct_coords = "N/A"

            # Fechas válidas
            if "eventDate" in df.columns:
                fechas_validas = df["eventDate"].notna().sum()
                pct_fechas = round(fechas_validas / total * 100, 2) if total > 0 else 0
            else:
                pct_fechas = "N/A"

            # Completitud promedio
            pct_completitud = round((1 - df.isnull().mean().mean()) * 100, 2)

            comparativa.append({
                "Dataset": d["Dataset"],
                "Registros": f"{total:,}",
                "% Coordenadas válidas": pct_coords,
                "% Fechas válidas": pct_fechas,
                "% Completitud promedio": pct_completitud,
            })

        except Exception as e:
            comparativa.append({
                "Dataset": d["Dataset"],
                "Registros": "Error",
                "% Coordenadas válidas": "Error",
                "% Fechas válidas": "Error",
                "% Completitud promedio": "Error",
            })

    st.dataframe(
        pd.DataFrame(comparativa),
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("No hay datasets disponibles para comparar.")

# =============================================================================
# EJERCICIO 5.D — Visualización de documentación Markdown
# =============================================================================

st.divider()
st.subheader("Documentación de datasets")

if DOCUMENTATION_DIR.exists():
    archivos_md = sorted(DOCUMENTATION_DIR.glob("*.md"))

    if archivos_md:
        opciones_md = [f.name for f in archivos_md]
        doc_seleccionada = st.selectbox("Seleccioná un documento para visualizar:", opciones_md)

        if doc_seleccionada:
            ruta_md = DOCUMENTATION_DIR / doc_seleccionada
            try:
                contenido = ruta_md.read_text(encoding="utf-8")
                st.markdown(contenido)
            except Exception as e:
                st.error(f"Error al leer el documento: {e}")
    else:
        st.info("No se encontraron archivos de documentación.")
else:
    st.info("La carpeta documentation/ no existe.")
