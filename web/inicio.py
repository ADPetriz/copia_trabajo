import streamlit as st
from components.sidebar import render_sidebar
#Configuracion basica
st.set_page_config(
    page_title="Trabajo integrador",
    page_icon="🧭",
    layout="wide"
)

render_sidebar()


#Nombre de la pestaña
st.title('Página principal')

st.markdown(
    'La aplicación tiene como propósito facilitar la exploración y análisis de datos relacionados con la biodiversidad, '
    'permitiendo visualizar, filtrar y comprender información relevante sobre distintas especies y sus registros. '
    'Su objetivo es ayudar a organizar grandes volúmenes de datos de manera clara y accesible para apoyar la toma de decisiones.'
)

st.write('\t')

st.write(
    'El análisis de datos de biodiversidad es importante porque permite identificar patrones en la distribución de las especies, '
    'detectar cambios en los ecosistemas y contribuir a la conservación del medio ambiente. A través de estos datos es posible '
    'anticipar riesgos, proteger especies en peligro y promover estrategias más efectivas para el cuidado de la naturaleza.'
)

st.markdown("""
### ¿Qué es?
El estándar Darwin Core es un conjunto de normas utilizadas para organizar y describir datos sobre biodiversidad. 
Define campos como nombre científico, ubicación geográfica, fecha de observación, entre otros.

### ¿Para qué se utiliza?
Se utiliza para:
- Estandarizar datos biológicos.
- Facilitar el intercambio de información entre investigadores e instituciones.
- Integrar datos en plataformas como GBIF.
- Mejorar el análisis y estudio de la biodiversidad.

En resumen: permite que distintos sistemas trabajen con datos de especies de manera uniforme.
""")
    
st.markdown("""
### 🧭 ¿Cómo navegar entre páginas?
Para moverte dentro de la aplicación, utilizá el menú lateral (sidebar) ubicado a la izquierda.  
Ahí vas a encontrar las distintas secciones disponibles.  
Simplemente hacé clic en la página que quieras visualizar y el contenido se actualizará automáticamente.

### 📊 ¿Qué tipo de información se puede consultar?
Por el momento se puede acceder a los logs generados en la pestaña de 'Estado del sistema', en un futuro se agregaran nuevas funciones.
""")
