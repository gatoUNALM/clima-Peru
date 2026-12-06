# Registro de fuentes de datos

> Responsable: obtención de datos. Actualizar la fecha de consulta cada vez que se vuelva a descargar.

## Fuente principal: Open-Meteo
| Campo | Detalle |
|---|---|
| Plataforma | Open-Meteo (https://open-meteo.com) |
| API histórica | `https://archive-api.open-meteo.com/v1/archive` |
| API de pronóstico | `https://api.open-meteo.com/v1/forecast` |
| Documentación | https://open-meteo.com/en/docs |
| Autenticación | Ninguna (sin API key) |
| Formato | JSON |
| Licencia de los datos | CC BY 4.0 (se debe citar a Open-Meteo.com) |
| Condiciones de uso | Gratuita para uso **no comercial** (este proyecto es académico). Ver https://open-meteo.com/en/terms |
| Restricciones | Límites de uso gratuito (aprox. 600 solicitudes/min, 5 000/hora, 10 000/día); el histórico tiene retraso de unos días |
| Fecha(s) de consulta | _(completar; también queda en `metadatos.fecha_consulta` de cada JSON)_ |

## Parámetros usados
- `latitude`, `longitude`: coordenadas de 14 ciudades (ver `src/config.py`).
- `start_date`, `end_date` (histórico) o `past_days`, `forecast_days` (pronóstico).
- `hourly`: `temperature_2m`, `apparent_temperature`, `relative_humidity_2m`, `precipitation`, `wind_speed_10m`.
- `timezone`: `America/Lima`.

## Justificación de la fuente
Entrega datos horarios para cualquier coordenada, sin registro y en JSON, lo que permite
comparar ciudades de costa, sierra y selva y responder **en qué ciudades y a qué horas**
conviene evitar actividades al aire libre.

## Manejo de errores implementado (`src/obtencion.py`)
| Situación | Excepción | Tratamiento |
|---|---|---|
| Sin internet / timeout | `ErrorConexion` | Reintentos con espera creciente |
| HTTP distinto de 200 | `ErrorHTTP` | 429 y 5xx se reintentan; otros se informan |
| Parámetros inválidos (HTTP 400, coordenadas o fechas fuera de rango) | `ErrorParametros` | Se valida antes de llamar y se informa el motivo |
| Respuesta vacía o todo nulo | `ErrorRespuestaVacia` | La ciudad se omite y se registra |
| JSON sin la estructura esperada | `ErrorEstructura` | La ciudad se omite y se registra |

Una ciudad con error no detiene la consulta de las demás; los errores quedan en
`metadatos.ciudades_con_error` del JSON guardado.

## Entrega al módulo de procesamiento
Archivo `data/raw/open_meteo_<modo>_<AAAAMMDD_HHMMSS>.json` con la forma:
```
{"metadatos": {...}, "datos": {"Lima": {"hourly": {"time": [...], "temperature_2m": [...], ...}}, ...}}
```
