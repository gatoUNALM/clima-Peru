"""Pruebas sin internet: simulan respuestas de la API para verificar errores."""
import pytest
import requests

from src.obtencion import (ClienteOpenMeteo, ErrorConexion, ErrorEstructura,
                           ErrorHTTP, ErrorParametros, ErrorRespuestaVacia)


class RespuestaFalsa:
    def __init__(self, status=200, cuerpo=None):
        self.status_code, self._cuerpo, self.text = status, cuerpo, str(cuerpo)

    def json(self):
        if self._cuerpo is None:
            raise ValueError("no json")
        return self._cuerpo


class SesionFalsa:
    def __init__(self, respuesta=None, excepcion=None):
        self.respuesta, self.excepcion = respuesta, excepcion

    def get(self, *a, **k):
        if self.excepcion:
            raise self.excepcion
        return self.respuesta


def cliente(sesion):
    return ClienteOpenMeteo(variables=["temperature_2m"], reintentos=1, sesion=sesion)


def test_respuesta_correcta():
    cuerpo = {"hourly": {"time": ["2026-01-01T00:00"], "temperature_2m": [25.1]}}
    datos, _ = cliente(SesionFalsa(RespuestaFalsa(200, cuerpo))).obtener_pronostico(-12, -77)
    assert datos["hourly"]["temperature_2m"] == [25.1]


def test_error_conexion():
    with pytest.raises(ErrorConexion):
        cliente(SesionFalsa(excepcion=requests.ConnectionError("sin red"))).obtener_pronostico(-12, -77)


def test_http_distinto_de_200():
    with pytest.raises(ErrorHTTP):
        cliente(SesionFalsa(RespuestaFalsa(404, {"reason": "no existe"}))).obtener_pronostico(-12, -77)


def test_http_400_parametros():
    with pytest.raises(ErrorParametros):
        cliente(SesionFalsa(RespuestaFalsa(400, {"reason": "mal"}))).obtener_pronostico(-12, -77)


def test_coordenadas_invalidas():
    with pytest.raises(ErrorParametros):
        cliente(SesionFalsa()).obtener_pronostico(-120, -77)


def test_fechas_invalidas():
    with pytest.raises(ErrorParametros):
        cliente(SesionFalsa()).obtener_historico(-12, -77, "2026-02-01", "2026-01-01")


def test_respuesta_vacia():
    cuerpo = {"hourly": {"time": [], "temperature_2m": []}}
    with pytest.raises(ErrorRespuestaVacia):
        cliente(SesionFalsa(RespuestaFalsa(200, cuerpo))).obtener_pronostico(-12, -77)


def test_estructura_inesperada():
    with pytest.raises(ErrorEstructura):
        cliente(SesionFalsa(RespuestaFalsa(200, {"otra": 1}))).obtener_pronostico(-12, -77)
