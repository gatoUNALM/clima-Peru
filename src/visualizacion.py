
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# Rutas del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
RESULTADOS_DIR = BASE_DIR / "resultados"


def cargar_datos():
    """Carga los archivos generados en el procesamiento."""

    df_clima = pd.read_csv(
        DATA_DIR / "clima_peru_procesado.csv"
    )

    df_ciudad_hora = pd.read_csv(
        DATA_DIR / "promedio_ciudad_hora.csv"
    )

    df_region = pd.read_csv(
        DATA_DIR / "promedio_region.csv"
    )

    return df_clima, df_ciudad_hora, df_region


def validar_datos(df_clima, df_ciudad_hora, df_region):
    """Comprueba que los datos no estén vacíos."""

    if df_clima.empty or df_ciudad_hora.empty or df_region.empty:
        raise ValueError("Uno de los archivos CSV está vacío.")

    print("Datos cargados correctamente.")
    print(f"Registros climaticos: {len(df_clima)}")
    print(f"Registros por ciudad y hora: {len(df_ciudad_hora)}")
    print(f"Regiones: {len(df_region)}")
    print(f"Ciudades: {df_clima['ciudad'].nunique()}")


if __name__ == "__main__":

    df_clima, df_ciudad_hora, df_region = cargar_datos()

    validar_datos(df_clima, df_ciudad_hora, df_region)
