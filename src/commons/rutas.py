from pathlib import Path

def obtener_ruta_iadiza() -> Path:
    """
    Obtiene la ruta del dataset de IADIZA.
    Returns:
        La ruta del dataset.
    """
    base_path = Path(__file__).resolve().parents[2]
    ruta = base_path / "raw_datasets" / "IADIZA" / "occurrence.txt"
    return ruta

def obtener_ruta_inat() -> Path:
    """
    Obtiene la ruta del dataset de iNaturalis.
    Returns:
        La ruta del dataset.
    """
    base_path = Path(__file__).resolve().parents[2]
    ruta = base_path / "raw_datasets" / "INAT" / "observations.csv"
    return ruta

def obtener_ruta_xeno() -> Path:
    """
    Obtiene la ruta del dataset Xeno-Canto.
    Returns:
        La ruta del dataset.
    """
    base_path = Path(__file__).resolve().parents[2]
    ruta = base_path / "raw_datasets" / "XENO" / "Occurrence.txt"
    return ruta

def obtener_ruta(dataset: str) -> Path:
    """
    Obtiene la ruta de entrada del dataset según el nombre.
    """
    dataset = dataset.lower()
    if dataset == "inat":
        return obtener_ruta_inat()
    elif dataset == "xeno":
        return obtener_ruta_xeno()
    else:
        return obtener_ruta_iadiza()

def obtener_ruta_salida_iadiza() -> Path:
    """
    Obtiene la ruta de salida para el dataset de IADIZA.
    Returns:
        La ruta de salida.
    """
    base_path = Path(__file__).resolve().parents[2]
    ruta_salida = base_path / "processed_datasets" / "IADIZA" / "occurrence_actualizado.txt"
    return ruta_salida

def obtener_ruta_salida_inat() -> Path:
    """
    Obtiene la ruta de salida para el dataset de iNaturalis.
    Returns:
        La ruta de salida.
    """
    base_path = Path(__file__).resolve().parents[2]
    ruta_salida = base_path / "processed_datasets" / "INAT" / "observations_actualizado.csv"
    return ruta_salida

def obtener_ruta_salida_xeno() -> Path:
    """
    Obtiene la ruta de salida para el dataset de Xeno-Canto.
    Returns:
        La ruta de salida.
    """
    base_path = Path(__file__).resolve().parents[2]
    ruta_salida = base_path / "processed_datasets" / "XENO" / "Occurrence_actualizado.txt"
    return ruta_salida

def obtener_ruta_salida(dataset: str) -> Path:
    """
    Obtiene la ruta de salida según el nombre del dataset.
    """
    dataset = dataset.lower()
    if dataset == "inat":
        return obtener_ruta_salida_inat()
    elif dataset == "xeno":
        return obtener_ruta_salida_xeno()
    else:
        return obtener_ruta_salida_iadiza()

def obtener_rutas_iadiza() -> tuple[Path, Path]:
    """
    Obtiene las rutas de entrada y salida para el dataset de IADIZA.
    Returns:
        Una tupla con la ruta de entrada y la ruta de salida.
    """
    ruta_entrada = obtener_ruta_iadiza()
    ruta_salida = obtener_ruta_salida_iadiza()
    return ruta_entrada, ruta_salida

def obtener_rutas_inat() -> tuple[Path, Path]:
    """
    Obtiene las rutas de entrada y salida para el dataset de iNaturalis.
    Returns:
        Una tupla con la ruta de entrada y la ruta de salida.
    """
    ruta_entrada = obtener_ruta_inat()
    ruta_salida = obtener_ruta_salida_inat()
    return ruta_entrada, ruta_salida

def obtener_rutas_xeno() -> tuple[Path, Path]:
    """
    Obtiene las rutas de entrada y salida para el dataset de Xeno-Canto.
    Returns:
        Una tupla con la ruta de entrada y la ruta de salida.
    """
    ruta_entrada = obtener_ruta_xeno()
    ruta_salida = obtener_ruta_salida_xeno()
    return ruta_entrada, ruta_salida

def obtener_rutas(dataset: str) -> tuple[Path, Path]:
    """
    Obtiene las rutas de entrada y salida según el nombre del dataset.
    """
    dataset = dataset.lower()
    if dataset == "inat":
        return obtener_rutas_inat()
    elif dataset == "xeno":
        return obtener_rutas_xeno()
    else:
        return obtener_rutas_iadiza()
    

def obtener_separador(dataset: str) -> str:
    """
    Obtiene el separador del dataset según el nombre.
    """
    dataset = dataset.lower()
    if dataset == "iadiza":
        return "\t"
    else:
        return ","

def obtener_ruta_y_separador(dataset: str) -> tuple[Path, str]:
    """
    Obtiene la ruta y el separador del dataset según el nombre.
    """
    dataset = dataset.lower()
    if dataset == "inat":
        ruta = obtener_ruta_inat()
        separador = ","
    elif dataset == "xeno":
        ruta = obtener_ruta_xeno()
        separador = ","
    else:
        ruta = obtener_ruta_iadiza()
        separador = "\t"

    return ruta, separador

def obtener_ruta_salida_y_separador(dataset: str) -> tuple[Path, str]:
    """
    Obtiene la ruta de salida y el separador del dataset.
    """
    dataset = dataset.lower()
    if dataset == "inat":
        ruta = obtener_ruta_salida_inat()
        separador = ","
    if dataset == "xeno":
        ruta = obtener_ruta_salida_xeno()
        separador = ","
    else:
        ruta = obtener_ruta_salida_iadiza()
        separador = "\t"
    
    return ruta, separador
    
def obtener_rutas_y_separador(dataset: str) -> tuple[Path, Path, str]:
    """
    Obtiene las rutas de entrada y salida, y el separador del dataset.
    """
    dataset = dataset.lower()
    if dataset == "inat":
        ruta_entrada, ruta_salida = obtener_rutas_inat()
        separador = ","
    elif dataset == "xeno":
        ruta_entrada, ruta_salida = obtener_rutas_xeno()
        separador = ","
    else:
        ruta_entrada, ruta_salida = obtener_rutas_iadiza()
        separador = "\t"
    return ruta_entrada, ruta_salida, separador

def obtener_tipo_id(dataset: str) -> str:
    """
    Obtiene el tipo de identificador del dataset según el nombre.
    """
    dataset = dataset.lower()
    if dataset == "inat":
        return "id"
    elif dataset == "xeno":
        return "id"
    else:
        return "gbifID"