"""Módulo de OBTENCIÓN de datos (Open-Meteo) para el proyecto clima-Peru.

Responsabilidad única: pedir datos a la API con ``requests``, validarlos,
manejar errores y guardarlos en ``data/raw/`` junto con sus metadatos
(fuente, fecha de consulta, parámetros, restricciones y licencia).
NO limpia ni transforma datos: eso corresponde al módulo de procesamiento.

Uso desde terminal (en la raíz del repositorio):
    python -m src.obtencion --modo historico
    python -m src.obtencion --modo pronostico --ciudades Lima Piura

Uso desde el notebook:
    from src.obtencion import ClienteOpenMeteo, guardar_json
"""
import argparse
import json
import logging
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import requests

from src import config

log = logging.getLogger(__name__)

# Metadatos de la fuente (requisito 3 del proyecto).
METADATOS_FUENTE = {
    "fuente": "Open-Meteo (https://open-meteo.com)",
    "documentacion": "https://open-meteo.com/en/docs",
    "licencia_datos": "CC BY 4.0 (citar a Open-Meteo.com)",
    "condiciones_uso": "Gratuita para uso NO comercial, sin API key. "
                       "Ver https://open-meteo.com/en/terms",
    "restricciones": "Límite de uso gratuito (aprox. 600 solicitudes/min, "
                     "5 000/hora y 10 000/día). El histórico (archive) tiene "
                     "un retraso de unos días respecto a la fecha actual.",
}


# ---------------------------------------------------------------- errores
class ErrorObtencion(Exception):
    """Clase base de los errores del módulo."""


class ErrorConexion(ErrorObtencion):
    """Sin conexión, tiempo de espera agotado o servidor inaccesible."""


class ErrorHTTP(ErrorObtencion):
    """La API respondió con un código HTTP distinto de 200."""


class ErrorParametros(ErrorObtencion):
    """Parámetros inválidos (coordenadas, fechas, variables)."""


class ErrorRespuestaVacia(ErrorObtencion):
    """La API respondió 200 pero sin datos útiles."""


class ErrorEstructura(ErrorObtencion):
    """La respuesta no tiene la estructura JSON esperada."""


# ---------------------------------------------------------------- cliente
class ClienteOpenMeteo:
    """Cliente mínimo para las APIs histórica y de pronóstico de Open-Meteo."""

    def __init__(self, variables=None, timeout=config.TIMEOUT_SEG,
                 reintentos=config.REINTENTOS, sesion=None):
        self.variables = list(variables or config.VARIABLES_HORARIAS)
        self.timeout = timeout
        self.reintentos = reintentos
        self.sesion = sesion or requests.Session()

    # ---- validaciones de parámetros
    @staticmethod
    def _validar_coordenadas(lat, lon):
        if not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)):
            raise ErrorParametros("Latitud y longitud deben ser numéricas.")
        if not -90 <= lat <= 90:
            raise ErrorParametros(f"Latitud fuera de rango (-90 a 90): {lat}")
        if not -180 <= lon <= 180:
            raise ErrorParametros(f"Longitud fuera de rango (-180 a 180): {lon}")

    @staticmethod
    def _validar_fechas(inicio, fin):
        try:
            f_ini = date.fromisoformat(str(inicio))
            f_fin = date.fromisoformat(str(fin))
        except ValueError:
            raise ErrorParametros("Las fechas deben tener formato AAAA-MM-DD.")
        if f_ini > f_fin:
            raise ErrorParametros("La fecha de inicio es posterior a la de fin.")
        if f_fin > date.today():
            raise ErrorParametros("La fecha de fin no puede ser futura "
                                  "(use el modo 'pronostico').")
        return f_ini, f_fin

    # ---- solicitud HTTP con reintentos
    def _solicitar(self, url, params):
        ultimo_error = None
        for intento in range(1, self.reintentos + 1):
            try:
                resp = self.sesion.get(url, params=params, timeout=self.timeout)
            except (requests.ConnectionError, requests.Timeout) as exc:
                ultimo_error = ErrorConexion(f"Fallo de conexión: {exc}")
                log.warning("Intento %d/%d falló: %s", intento, self.reintentos, exc)
                time.sleep(2 ** (intento - 1))
                continue

            if resp.status_code == 200:
                try:
                    return resp.json()
                except ValueError:
                    raise ErrorEstructura("La respuesta 200 no es un JSON válido.")

            # Código distinto de 200
            try:
                motivo = resp.json().get("reason", resp.text[:200])
            except ValueError:
                motivo = resp.text[:200]

            if resp.status_code == 400:
                raise ErrorParametros(f"HTTP 400, parámetros inválidos: {motivo}")
            if resp.status_code == 429 or resp.status_code >= 500:
                ultimo_error = ErrorHTTP(f"HTTP {resp.status_code}: {motivo}")
                log.warning("Intento %d/%d: HTTP %d", intento, self.reintentos,
                            resp.status_code)
                time.sleep(2 ** (intento - 1))
                continue
            raise ErrorHTTP(f"HTTP {resp.status_code}: {motivo}")

        raise ultimo_error

    # ---- validación de la respuesta
    def _validar_respuesta(self, datos):
        if not isinstance(datos, dict) or "hourly" not in datos:
            raise ErrorEstructura("La respuesta no contiene la clave 'hourly'.")
        horario = datos["hourly"]
        if not isinstance(horario, dict) or "time" not in horario:
            raise ErrorEstructura("La clave 'hourly' no contiene 'time'.")
        n = len(horario["time"])
        if n == 0:
            raise ErrorRespuestaVacia("La API devolvió 0 registros horarios.")
        for var in self.variables:
            if var not in horario:
                raise ErrorEstructura(f"Falta la variable '{var}' en la respuesta.")
            if len(horario[var]) != n:
                raise ErrorEstructura(f"'{var}' tiene longitud distinta a 'time'.")
        if all(v is None for var in self.variables for v in horario[var]):
            raise ErrorRespuestaVacia("Todos los valores vinieron nulos "
                                      "(¿fechas muy recientes para el histórico?).")
        return datos

    # ---- métodos públicos
    def obtener_historico(self, lat, lon, inicio, fin):
        """Datos horarios observados/reanalizados entre dos fechas (AAAA-MM-DD)."""
        self._validar_coordenadas(lat, lon)
        self._validar_fechas(inicio, fin)
        params = {
            "latitude": lat, "longitude": lon,
            "start_date": str(inicio), "end_date": str(fin),
            "hourly": ",".join(self.variables),
            "timezone": config.ZONA_HORARIA,
        }
        datos = self._solicitar(config.URL_HISTORICO, params)
        return self._validar_respuesta(datos), params

    def obtener_pronostico(self, lat, lon, dias_pasados=7, dias_futuros=3):
        """Datos horarios recientes + pronóstico de los próximos días."""
        self._validar_coordenadas(lat, lon)
        if not (0 <= dias_pasados <= 92 and 1 <= dias_futuros <= 16):
            raise ErrorParametros("dias_pasados debe estar entre 0 y 92 y "
                                  "dias_futuros entre 1 y 16.")
        params = {
            "latitude": lat, "longitude": lon,
            "past_days": dias_pasados, "forecast_days": dias_futuros,
            "hourly": ",".join(self.variables),
            "timezone": config.ZONA_HORARIA,
        }
        datos = self._solicitar(config.URL_PRONOSTICO, params)
        return self._validar_respuesta(datos), params

    def obtener_ciudades(self, ciudades, modo="historico", **kwargs):
        """Consulta varias ciudades. Una ciudad fallida NO detiene a las demás.

        Devuelve (datos_por_ciudad, errores_por_ciudad, parametros_por_ciudad).
        """
        datos, errores, parametros = {}, {}, {}
        for nombre in ciudades:
            info = config.CIUDADES.get(nombre)
            if info is None:
                errores[nombre] = "Ciudad no definida en config.CIUDADES"
                continue
            try:
                if modo == "historico":
                    resp, params = self.obtener_historico(
                        info["lat"], info["lon"], kwargs["inicio"], kwargs["fin"])
                elif modo == "pronostico":
                    resp, params = self.obtener_pronostico(
                        info["lat"], info["lon"],
                        kwargs.get("dias_pasados", 7), kwargs.get("dias_futuros", 3))
                else:
                    raise ErrorParametros(f"Modo desconocido: {modo}")
                datos[nombre] = resp
                parametros[nombre] = params
                log.info("OK %s (%d registros)", nombre, len(resp["hourly"]["time"]))
            except ErrorObtencion as exc:
                errores[nombre] = f"{type(exc).__name__}: {exc}"
                log.error("Error en %s: %s", nombre, exc)
            time.sleep(config.PAUSA_ENTRE_CIUDADES_SEG)
        return datos, errores, parametros


# ---------------------------------------------------------------- guardado
def guardar_json(datos, errores, parametros, modo, directorio=config.DIR_DATOS_RAW):
    """Guarda la respuesta cruda y sus metadatos en un único JSON."""
    if not datos:
        raise ErrorRespuestaVacia("No se obtuvo ninguna ciudad; no se guarda archivo.")
    directorio = Path(directorio)
    directorio.mkdir(parents=True, exist_ok=True)
    ahora = datetime.now()
    contenido = {
        "metadatos": {
            **METADATOS_FUENTE,
            "modo": modo,
            "fecha_consulta": ahora.isoformat(timespec="seconds"),
            "variables": list(config.VARIABLES_HORARIAS),
            "zona_horaria": config.ZONA_HORARIA,
            "parametros_por_ciudad": parametros,
            "ciudades_ok": list(datos),
            "ciudades_con_error": errores,
            "ciudades_info": {c: config.CIUDADES[c] for c in datos},
        },
        "datos": datos,
    }
    ruta = directorio / f"open_meteo_{modo}_{ahora:%Y%m%d_%H%M%S}.json"
    ruta.write_text(json.dumps(contenido, ensure_ascii=False, indent=2),
                    encoding="utf-8")
    return ruta


# ---------------------------------------------------------------- terminal
def _argumentos():
    hoy = date.today()
    p = argparse.ArgumentParser(description="Obtención de datos de Open-Meteo")
    p.add_argument("--modo", choices=["historico", "pronostico"], default="historico")
    p.add_argument("--inicio", default=str(hoy - timedelta(days=96)),
                   help="AAAA-MM-DD (solo histórico)")
    p.add_argument("--fin", default=str(hoy - timedelta(days=6)),
                   help="AAAA-MM-DD (solo histórico)")
    p.add_argument("--ciudades", nargs="+", default=list(config.CIUDADES))
    return p.parse_args()


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = _argumentos()
    cliente = ClienteOpenMeteo()
    datos, errores, params = cliente.obtener_ciudades(
        args.ciudades, modo=args.modo, inicio=args.inicio, fin=args.fin)
    ruta = guardar_json(datos, errores, params, args.modo)
    print(f"Archivo guardado: {ruta}")
    if errores:
        print("Ciudades con error:", json.dumps(errores, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
