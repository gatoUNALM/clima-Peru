import json
import re
from pathlib import Path
import pandas as pd


# CONFIGURACIÓN DE LAS RUTAS

RUTA_JSON = Path("data/raw/open_meteo_historico_20261206_014429.json")
CARPETA_SALIDA = Path("data/processed")


def cargar_y_tabular_datos(ruta_archivo: Path) -> pd.DataFrame:
    """
    Lee el archivo JSON y transforma las listas horarias de cada ciudad
    en una sola tabla (DataFrame) de pandas, agregando departamento,
    región y elevación.
    """
    with open(ruta_archivo, "r", encoding="utf-8") as archivo:
        datos_json = json.load(archivo)

    # Extraemos los dos diccionarios principales del JSON
    ciudades_datos = datos_json["datos"]
    ciudades_info = datos_json["metadatos"]["ciudades_info"]

    tablas_ciudades = []

    for nombre_ciudad, datos_ciudad in ciudades_datos.items():
        # Validamos que la ciudad tenga datos horarios válidos
        if "error" in datos_ciudad or "hourly" not in datos_ciudad:
            print(f"⚠️ Saltando {nombre_ciudad}: no tiene datos horarios.")
            continue

        hourly = datos_ciudad["hourly"]
        info_geo = ciudades_info.get(nombre_ciudad, {})

        # Construimos la tabla para esta ciudad
        df_ciudad = pd.DataFrame({
            "ciudad": nombre_ciudad,
            "departamento": info_geo.get("departamento"),
            "region": info_geo.get("region"),
            "elevation": datos_ciudad.get("elevation"),
            "fecha_hora": hourly["time"],
            "temperatura": hourly["temperature_2m"],
            "sensacion": hourly["apparent_temperature"],
            "humedad": hourly["relative_humidity_2m"],
            "precipitacion": hourly["precipitation"],
            "viento": hourly["wind_speed_10m"],
        })

        tablas_ciudades.append(df_ciudad)

    # Unimos las 14 tablas en un solo DataFrame
    df_completo = pd.concat(tablas_ciudades, ignore_index=True)
    return df_completo


def validar_formato_fecha(df: pd.DataFrame) -> pd.DataFrame:
    """Valida el formato de fecha y hora mediante una expresion regular."""

    patron = re.compile(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}"
    )

    fechas_validas = df["fecha_hora"].astype(str).str.fullmatch(
        patron
    )

    invalidas = (~fechas_validas).sum()

    print(f"Fechas con formato valido: {fechas_validas.sum()}")
    print(f"Fechas con formato invalido: {invalidas}")

    return df.loc[fechas_validas].copy()






def agregar_columnas_tiempo(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convierte 'fecha_hora' a tipo datetime y extrae fecha, hora y dia_semana.
    """
    df = df.copy()

    df["fecha_hora"] = pd.to_datetime(df["fecha_hora"])
    df["fecha"] = df["fecha_hora"].dt.date
    df["hora"] = df["fecha_hora"].dt.hour

    nombres_dias = {
        0: "Lunes",
        1: "Martes",
        2: "Miércoles",
        3: "Jueves",
        4: "Viernes",
        5: "Sábado",
        6: "Domingo",
    }
    df["dia_semana"] = df["fecha_hora"].dt.day_of_week.map(nombres_dias)

    return df


def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Revisa valores nulos y registros duplicados, y los limpia si existen.
    """
    print("\n--- 1. REVISIÓN DE NULOS Y DUPLICADOS ---")

    nulos_por_columna = df.isnull().sum()
    total_nulos = nulos_por_columna.sum()

    if total_nulos > 0:
        print("Se encontraron valores nulos:")
        print(nulos_por_columna[nulos_por_columna > 0])
        df = df.dropna(subset=["temperatura", "sensacion", "humedad", "precipitacion", "viento"])
    else:
        print("✔ Valores nulos: 0 (datos completos).")

    duplicados = df.duplicated(subset=["ciudad", "fecha_hora"]).sum()
    if duplicados > 0:
        print(f"Se encontraron {duplicados} registros duplicados. Eliminando...")
        df = df.drop_duplicates(subset=["ciudad", "fecha_hora"], keep="first")
    else:
        print("✔ Registros duplicados: 0.")

    return df


def evaluar_umbrales_riesgo(df: pd.DataFrame) -> pd.DataFrame:
    """
    Marca cada hora según los umbrales de riesgo definidos por el equipo:
    - Calor: sensación >= 32 °C
    - Frío: sensación <= 5 °C
    - Lluvia: precipitación >= 2.5 mm/h
    - Viento: viento >= 40 km/h
    """
    df = df.copy()

    df["riesgo_calor"] = df["sensacion"] >= 32.0
    df["riesgo_frio"] = df["sensacion"] <= 5.0
    df["riesgo_lluvia"] = df["precipitacion"] >= 2.5
    df["riesgo_viento"] = df["viento"] >= 40.0

    df["es_hora_riesgo"] = (
        df["riesgo_calor"]
        | df["riesgo_frio"]
        | df["riesgo_lluvia"]
        | df["riesgo_viento"]
    )

    def obtener_motivo(fila):
        motivos = []
        if fila["riesgo_calor"]:
            motivos.append("Calor")
        if fila["riesgo_frio"]:
            motivos.append("Frío")
        if fila["riesgo_lluvia"]:
            motivos.append("Lluvia")
        if fila["riesgo_viento"]:
            motivos.append("Viento")
        return ", ".join(motivos) if motivos else "Sin riesgo"

    df["motivo_riesgo"] = df.apply(obtener_motivo, axis=1)
    return df


def calcular_promedios(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Calcula:
    1. Promedio de sensación térmica (y riesgo) por ciudad y hora del día.
    2. Promedio de sensación térmica (y riesgo) por región.
    """
    prom_ciudad_hora = (
        df.groupby(["region", "departamento", "ciudad", "hora"], as_index=False)
        .agg(
            sensacion_promedio=("sensacion", "mean"),
            temperatura_promedio=("temperatura", "mean"),
            precipitacion_promedio=("precipitacion", "mean"),
            viento_promedio=("viento", "mean"),
            pct_horas_riesgo=("es_hora_riesgo", lambda col: round(col.mean() * 100, 1)),
        )
        .round(2)
    )

    prom_region = (
        df.groupby(["region"], as_index=False)
        .agg(
            sensacion_promedio=("sensacion", "mean"),
            temperatura_promedio=("temperatura", "mean"),
            pct_horas_riesgo=("es_hora_riesgo", lambda col: round(col.mean() * 100, 1)),
        )
        .round(2)
    )

    return prom_ciudad_hora, prom_region


def main():
    print("Iniciando el procesamiento de datos climáticos...")

    # 1. Leer JSON y convertir a tabla
    df = cargar_y_tabular_datos(RUTA_JSON)
    print(f"✔ Datos cargados: {len(df):,} registros en total.")

    df = validar_formato_fecha(df)
    
    # 2. Crear columnas fecha, hora y dia_semana
    df = agregar_columnas_tiempo(df)

    # 3. Revisar nulos y duplicados
    df = limpiar_datos(df)

    # 4. Aplicar umbrales de riesgo
    df = evaluar_umbrales_riesgo(df)

    # 5. Calcular promedios por ciudad/hora y por región
    prom_ciudad_hora, prom_region = calcular_promedios(df)

    # 6. Guardar las tablas procesadas en data/processed/
    CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)

    archivo_principal = CARPETA_SALIDA / "clima_peru_procesado.csv"
    archivo_ciudad_hora = CARPETA_SALIDA / "promedio_ciudad_hora.csv"
    archivo_region = CARPETA_SALIDA / "promedio_region.csv"

    df.to_csv(archivo_principal, index=False, encoding="utf-8-sig")
    prom_ciudad_hora.to_csv(archivo_ciudad_hora, index=False, encoding="utf-8-sig")
    prom_region.to_csv(archivo_region, index=False, encoding="utf-8-sig")

    print("\n--- 2. RESUMEN DE RESULTADOS ---")
    print("Promedio de sensación térmica y % de horas de riesgo por región:")
    print(prom_region.to_string(index=False))

    print("\n--- 3. ARCHIVOS GENERADOS ---")
    print(f"✔ {archivo_principal}")
    print(f"✔ {archivo_ciudad_hora}")
    print(f"✔ {archivo_region}")


if __name__ == "__main__":
    main()