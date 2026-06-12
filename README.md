# 🌿 Trabajo Integrador 2026 - Seminario de Lenguajes (Opción Python)

## 👥 Integrantes del Equipo
*   Agustina Almaraz    - Legajo: 17803/05
*   Aitor Petriz Otaño  - Legajo: 18764/0
*   Alan Ivan Catalano  - Legajo: 17905/1
*   Julia Capodarco     - Legajo: 18813/1
*   Pedro Vignau        - Legajo: 18420/7

## 📝 Descripción del Proyecto
Este proyecto consiste en el desarrollo de una aplicación integral para el análisis, procesamiento y visualización de datos de biodiversidad bajo el estándar internacional **Darwin Core (DwC)**. 

El desarrollo se divide en dos grandes etapas:
* **Primera Etapa:** Orientada al entendimiento, validación y sanitización de conjuntos de datos crudos provenientes de distintas fuentes reales (*IADIZA*, *Xeno-canto*, *iNaturalist*). Involucra manipulación de archivos y limpieza de registros usando Python puro (Ejercicios 1 al 7).
* **Segunda Etapa:** Diseño e implementación de una aplicación interactiva utilizando la librería **Streamlit**. En esta fase se integran los datos previamente procesados para ofrecer a los usuarios una interfaz amigable que incluye búsqueda avanzada, visualizaciones gráficas de distribución geográfica y completitud, gestión de registros (CRUD), y vistas de detalle que incluyen **mapas interactivos y contenido multimedia** (fotos y audios de las especies observadas).

Las consignas oficiales que dictan el desarrollo de este sistema se encuentran en los archivos **Python2026-TIParte1_5.pdf** y **TI2026Parte2.pdf**.

> ⚠️ **Nota sobre los datos:** Los datasets incluidos o procesados en este proyecto pertenecen a sus respectivos proveedores (*IADIZA, iNaturalist, Xeno-canto*) y están sujetos a sus propias licencias de uso de datos abiertos (ej. CC BY, CC BY-NC). La licencia MIT de este repositorio aplica estrictamente al código fuente y la lógica de la aplicación desarrollada.

---

## 📂 Estructura del Repositorio
Para mantener el orden y separar la lógica de procesamiento de la interfaz gráfica, se utiliza la siguiente jerarquía de directorios:

* `documentation/`: Documentación detallada de cada dataset en formato Markdown.
* `raw_datasets/`: Archivos originales crudos sin procesar. **Importante:** deben organizarse exactamente en las subcarpetas `IADIZA/`, `INAT/` y `XENO/`.
* `processed_datasets/`: Archivos limpios y listos para usar, resultantes de los procesos de sanitización.
* `src/`: Módulos de Python (`.py`) con la lógica central de validación, actualización y eliminación de datos. Contiene: 
  * `ejercicio2.py`
  * `ejercicio3.py`
  * `ejercicio4.py`
  * `ejercicio5_actualizacion_de_registros_en_datasets.py`
  * `ejercicio6.py`
  * `ejercicio7.py`
  * `ejercicio8.py`
  * `notebooks/`: Entornos Jupyter para la ejecución secuencial y prueba de las funciones de limpieza.
  * `commons/`: Componentes reutilizables (contiene `rutas.py`) 
* `logs/`: Registro histórico de operaciones y eventos (auditoría).
* `web/`: Carpeta raíz de la aplicación Streamlit. Contiene:
  * `inicio.py`: Archivo principal de entrada a la aplicación.
  * `components/`: Componentes reutilizables de UI (contiene `sidebar.py`).
  * `pages/`: Vistas de la aplicación. Contiene `busqueda.py`, `datasets.py`, `estado_del_sistema.py`, `ficha_de_datos.py`, `gestion_de_registros.py` y `visualizacion.py`.
  * `utils/`: Archivos de utilidad e integración para la web (contiene `ejercicio8.py` y `ejercicio9.py`).
---

## 🛠️ Análisis de Ejercicios

### 📑 Parte 1: Procesamiento y Sanitización de Datos
* **Ejercicio 1 - Documentación:** Análisis conceptual previo a la programación para entender la estructura de los archivos `occurrence.txt`, `meta.xml` y `eml.xml`.
* **Ejercicio 2 - Lectura y Exploración:** Acceso y exploración de datos.
* **Ejercicio 3 - Validación de Calidad:** Implementación de funciones para detectar errores e inconsistencias en los registros reales.
* **Ejercicio 4 - Inserción:** Desarrollo de lógica para la creación de nuevos datos compatibles con el estándar DwC.
* **Ejercicio 5 - Actualización:** Modificación de registros existentes mediante filtros de búsqueda específicos.
* **Ejercicio 6 - Eliminación y Sanitización:** Herramientas para la limpieza de outliers y registros inválidos.
* **Ejercicio 7 - Logging:** Sistema de auditoría para rastrear cambios en los datasets en el archivo `logs/operations.log`.

### 🖥️ Parte 2: Interfaz Gráfica con Streamlit
* **Inicio (`inicio.py`):** Presentación de la app y explicación introductoria al estándar Darwin Core.
* **Datasets (`datasets.py`):** Tabla comparativa de calidad y nivel de completitud entre las distintas fuentes. Visor integrado de la documentación Markdown.
* **Visualización (`visualizacion.py`):** Gráficos dinámicos (Plotly) que muestran la distribución geográfica (normalizando provincias), agrupaciones taxonómicas en gráficos de torta y barras de completitud por columna.
* **Búsqueda (`busqueda.py`):** Buscador libre y estructurado que cruza filtros por columnas. Muestra métricas rápidas (especies únicas, observadores, provincias representadas).
* **Ficha de Datos (`ficha_de_datos.py`):** Ficha técnica de un registro particular. Incluye un **mapa interactivo (Folium)** con la ubicación de la ocurrencia. Si se clickea el marcador en el mapa, se despliega la **información taxonómica de la especie observada, fecha, lugar y contenido multimedia** (reproductor de cantos de aves o imágenes) relacionado a dicha ocurrencia.
* **Gestión de Registros (`gestion_de_registros.py`):** Interfaz de administración (CRUD) que permite insertar, modificar o eliminar registros dinámicamente impactando en los archivos de `processed_datasets/`.
* **Estado del Sistema (`estado_del_sistema.py`):** Tablero de auditoría que parsea y permite filtrar por fecha u operación el log histórico del sistema.

---

## 🚀 Instalación y Ejecución
Para asegurar el correcto funcionamiento en Windows, Linux o Mac, siga estos pasos:

### 1. Descarga de los datasets

Los datasets originales deben descargarse manualmente y ubicarse en raw_datasets/ siguiendo la estructura mencionada, ya que no se incluyen en el repositorio por su tamaño. Enlace de descarga: [https://archivos.linti.unlp.edu.ar/index.php/s/rPG30E5wUwy6Xbo](https://archivos.linti.unlp.edu.ar/index.php/s/rPG30E5wUwy6Xbo).

> ⚠️ **CRÍTICO:** Los archivos crudos descargados deben ubicarse dentro de la carpeta `raw_datasets/` y **las subcarpetas deben llamarse estrictamente `IADIZA/`, `INAT/` y `XENO/`** (todo en mayúsculas) para que el sistema encuentre las rutas correctamente.

### 2. Preparar el entorno virtual
Desde la terminal en la raíz del proyecto:
```bash
python3 -m venv .venv
```

### 3. Activar el entorno virtual

*   **Linux/Mac:** `source .venv/bin/activate`

*   **Windows:** `. .venv\Scripts\Activate`

### 4. Instalar dependencias
```bash
pip install -r requirements.txt
```
### 5. ⚠️ Paso Previo Obligatorio: Sanitización en Jupyter Lab

Antes de abrir la interfaz gráfica interactiva, es fundamental ejecutar los procesos de limpieza de datos. Si no se realiza la sanitización (específicamente la que ocurre en el módulo ejercicio6.py o su respectivo notebook), no se creará ningún dataset en la carpeta processed_datasets/. Como consecuencia, la aplicación de Streamlit no funcionará ya que no tendrá archivos base para cargar la información.

#### 1 - Inicie el entorno Jupyter desde su terminal:
```bash
jupyter lab
```

#### 2 - Se abrirá una interfaz en su navegador web. En el panel explorador de archivos de la izquierda, navegue hacia la carpeta notebooks/.

#### 3 - Abra los archivos .ipynb disponibles en orden.

#### 4 - Para ejecutar un notebook, lea las instrucciones de las celdas de texto (Markdown) y ejecute las celdas de código presionando Shift + Enter (esto correrá el código de la celda y avanzará a la siguiente).

#### 5 - Asegúrese de correr completamente el proceso de Sanitización. Al finalizar, verifique que dentro de su carpeta processed_datasets/ existan los archivos finales (ej. observations_actualizado.csv o occurrence_actualizado.txt).

### 6. Ejecutar la Aplicación Web (Streamlit)

Una vez que los datasets estén procesados y guardados en su respectiva carpeta, puede levantar la interfaz gráfica. Desde su terminal con el entorno virtual activado, ejecute:

```bash
python -m streamlit run web/inicio.py
```

### 🧭 Cómo navegar en la interfaz

#### 1 - Al ejecutar el comando, se abrirá automáticamente una pestaña en su navegador (usualmente en localhost:8501).

#### 2 - Utilice el menú lateral (sidebar) ubicado a la izquierda de la pantalla para moverse entre las distintas secciones de la aplicación (Inicio, Búsqueda, Visualización, etc.).

#### 3 - Selección de Dataset: En la parte superior de ese mismo menú lateral, encontrará un desplegable. Es obligatorio seleccionar un dataset (IADIZA, INAT o XENO) para que las páginas de gráficos y búsqueda carguen la información correspondiente.

#### 4 - En cada sección, siga las instrucciones en pantalla para aplicar filtros, ver detalles o generar gráficos interactivos.
