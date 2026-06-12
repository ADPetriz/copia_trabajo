import pandas as pd
from src.commons import rutas


def get_dataframe(dataset: str) -> pd.DataFrame:
    '''
    Ejercicio 1.B

    Descripcion:
       Función que retorna un dataframe desde el dataset sanitizado.

    Argumentos:
        dataset: Nombre del dataset.

    Retorna:
        Un dataframe
    '''
    ruta = rutas.obtener_ruta_salida(dataset)
    separador = rutas.obtener_separador(dataset)
    dataframe = pd.read_csv(ruta,sep=separador,encoding='utf-8')
    return dataframe