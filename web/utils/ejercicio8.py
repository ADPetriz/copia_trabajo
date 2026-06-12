import streamlit as st
from pathlib import Path
def leer_archivo() :
    ruta = Path(__file__).resolve().parents[2] / "logs" / "operations.log"
    try:
        datos = []

        with open(ruta, encoding="utf-8") as archivo:
            for linea in archivo:
                partes = linea.strip().split(" | ")

                if len(partes) >= 4:
                    fecha = partes[0]
                    dataset = partes[1]
                    operacion = partes[2]

                    # Me quedo solo con el numero y elimino el resto
                    cantidad = partes[3].replace(" registros", "")

                    estado = partes[4] if len(partes) == 5 else "OK"

                    datos.append({
                        "Fecha": fecha,
                        "Dataset": dataset,
                        "Operación": operacion,
                        "Cantidad de registros": cantidad,
                        "Estado": estado})

        if datos:
            st.subheader("Operaciones realizadas")
            st.table(datos)
        else:
            st.info("No hay operaciones registradas en el log")

    except Exception as e:
        st.error(f"Error al leer el archivo: {e}")