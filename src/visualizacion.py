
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




def grafico_riesgo_ciudades(df_clima):
    """Compara el porcentaje de horas de riesgo por ciudad."""

    riesgo = (
        df_clima.groupby("ciudad")["es_hora_riesgo"]
        .mean() * 100
    )

    riesgo = riesgo.sort_values()

    fig, ax = plt.subplots(figsize=(10, 7))

    barras = ax.barh(
        riesgo.index,
        riesgo.values,
        color="steelblue"
    )

    ax.bar_label(barras, fmt="%.1f%%", padding=3)

    ax.set_title("Porcentaje de horas de riesgo por ciudad")
    ax.set_xlabel("Horas de riesgo (%)")
    ax.set_ylabel("Ciudad")
    ax.set_xlim(0, 100)

    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)

    plt.tight_layout()

    RESULTADOS_DIR.mkdir(exist_ok=True)

    fig.savefig(
        RESULTADOS_DIR / "riesgo_ciudades.png",
        dpi=150
    )

    plt.show()
    plt.close(fig)


if __name__ == "__main__":

    df_clima, df_ciudad_hora, df_region = cargar_datos()

    validar_datos(df_clima, df_ciudad_hora, df_region)



def grafico_mapa_calor(df_ciudad_hora):
    """Muestra el porcentaje de riesgo por ciudad y hora."""

    tabla = df_ciudad_hora.pivot(
        index="ciudad",
        columns="hora",
        values="pct_horas_riesgo"
    )

    fig, ax = plt.subplots(figsize=(15, 8))

    mapa = ax.imshow(
        tabla.values,
        cmap="RdYlGn_r",
        aspect="auto",
        vmin=0,
        vmax=100
    )

    ax.set_xticks(range(len(tabla.columns)))
    ax.set_xticklabels(
        [f"{h:02d}:00" for h in tabla.columns],
        rotation=45
    )

    ax.set_yticks(range(len(tabla.index)))
    ax.set_yticklabels(tabla.index)

    ax.set_title("Riesgo climatico por ciudad y hora")
    ax.set_xlabel("Hora del dia")
    ax.set_ylabel("Ciudad")

    barra = fig.colorbar(mapa, ax=ax)
    barra.set_label("Horas de riesgo (%)")

    plt.tight_layout()

    RESULTADOS_DIR.mkdir(exist_ok=True)

    fig.savefig(
        RESULTADOS_DIR / "mapa_calor.png",
        dpi=150
    )

    plt.show()
    plt.close(fig)



def grafico_riesgo_regiones(df_region):
    """Compara el porcentaje de horas de riesgo por region."""

    datos = df_region.sort_values(
        "pct_horas_riesgo",
        ascending=False
    )

    fig, ax = plt.subplots(figsize=(8, 6))

    colores = {
        "Costa": "orange",
        "Sierra": "sienna",
        "Selva": "forestgreen"
    }

    barras = ax.bar(
        datos["region"],
        datos["pct_horas_riesgo"],
        color=datos["region"].map(colores)
    )

    ax.bar_label(barras, fmt="%.1f%%", padding=5)

    ax.set_title("Porcentaje de horas de riesgo por region")
    ax.set_xlabel("Region natural")
    ax.set_ylabel("Horas de riesgo (%)")
    ax.set_ylim(0, 100)

    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)

    plt.tight_layout()

    RESULTADOS_DIR.mkdir(exist_ok=True)

    fig.savefig(
        RESULTADOS_DIR / "riesgo_regiones.png",
        dpi=150
    )

    plt.show()
    plt.close(fig)



def grafico_factores_riesgo(df_clima):
    """Compara los factores de riesgo por region."""

    factores = [
        "riesgo_calor",
        "riesgo_frio",
        "riesgo_lluvia",
        "riesgo_viento"
    ]

    tabla = df_clima.groupby("region")[factores].mean() * 100

    tabla = tabla.rename(columns={
        "riesgo_calor": "Calor",
        "riesgo_frio": "Frio",
        "riesgo_lluvia": "Lluvia",
        "riesgo_viento": "Viento"
    })

    ax = tabla.plot(
        kind="bar",
        figsize=(10, 6),
        color=["tomato", "skyblue", "royalblue", "gray"],
        width=0.8
    )

    ax.set_title("Factores de riesgo climatico por region")
    ax.set_xlabel("Region natural")
    ax.set_ylabel("Horas con el factor de riesgo (%)")
    ax.set_ylim(0, 100)

    ax.tick_params(axis="x", rotation=0)
    ax.legend(title="Factor de riesgo")

    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)

    plt.tight_layout()

    RESULTADOS_DIR.mkdir(exist_ok=True)

    fig = ax.get_figure()

    fig.savefig(
        RESULTADOS_DIR / "factores_riesgo.png",
        dpi=150
    )

    plt.show()
    plt.close(fig)





if __name__ == "__main__":

    df_clima, df_ciudad_hora, df_region = cargar_datos()

    validar_datos(df_clima, df_ciudad_hora, df_region)

    grafico_riesgo_ciudades(df_clima)

    grafico_mapa_calor(df_ciudad_hora)

    grafico_riesgo_regiones(df_region)

    grafico_factores_riesgo(df_clima)


