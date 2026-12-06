"""Configuración compartida del proyecto clima-Peru.

Aquí se centralizan las URLs, variables y ciudades para que el módulo de
obtención, el de procesamiento y el de visualización usen los mismos valores.
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIR_DATOS_RAW = RAIZ / "data" / "raw"

# Open-Meteo: API gratuita y sin clave (API key) para uso no comercial.
URL_HISTORICO = "https://archive-api.open-meteo.com/v1/archive"
URL_PRONOSTICO = "https://api.open-meteo.com/v1/forecast"

# Variables horarias que responden a la pregunta del proyecto
# (¿en qué ciudades y horas conviene evitar actividades al aire libre?).
VARIABLES_HORARIAS = [
    "temperature_2m",        # °C
    "apparent_temperature",  # °C (sensación térmica)
    "relative_humidity_2m",  # %
    "precipitation",         # mm
    "wind_speed_10m",        # km/h
]

ZONA_HORARIA = "America/Lima"
TIMEOUT_SEG = 15      # tiempo máximo de espera por solicitud
REINTENTOS = 3        # reintentos ante fallas de red o errores 429/5xx
PAUSA_ENTRE_CIUDADES_SEG = 0.5  # cortesía con el servidor

# Ciudades representativas de las tres regiones (costa, sierra, selva).
CIUDADES = {
    "Lima":      {"departamento": "Lima",         "region": "Costa",  "lat": -12.0464, "lon": -77.0428},
    "Tumbes":    {"departamento": "Tumbes",       "region": "Costa",  "lat": -3.5669,  "lon": -80.4515},
    "Piura":     {"departamento": "Piura",        "region": "Costa",  "lat": -5.1945,  "lon": -80.6328},
    "Chiclayo":  {"departamento": "Lambayeque",   "region": "Costa",  "lat": -6.7714,  "lon": -79.8409},
    "Trujillo":  {"departamento": "La Libertad",  "region": "Costa",  "lat": -8.1116,  "lon": -79.0288},
    "Ica":       {"departamento": "Ica",          "region": "Costa",  "lat": -14.0678, "lon": -75.7286},
    "Arequipa":  {"departamento": "Arequipa",     "region": "Sierra", "lat": -16.4090, "lon": -71.5375},
    "Cusco":     {"departamento": "Cusco",        "region": "Sierra", "lat": -13.5319, "lon": -71.9675},
    "Puno":      {"departamento": "Puno",         "region": "Sierra", "lat": -15.8402, "lon": -70.0219},
    "Huancayo":  {"departamento": "Junín",        "region": "Sierra", "lat": -12.0651, "lon": -75.2049},
    "Cajamarca": {"departamento": "Cajamarca",    "region": "Sierra", "lat": -7.1638,  "lon": -78.5003},
    "Iquitos":   {"departamento": "Loreto",       "region": "Selva",  "lat": -3.7491,  "lon": -73.2538},
    "Pucallpa":  {"departamento": "Ucayali",      "region": "Selva",  "lat": -8.3791,  "lon": -74.5539},
    "Tarapoto":  {"departamento": "San Martín",   "region": "Selva",  "lat": -6.4889,  "lon": -76.3731},
}
