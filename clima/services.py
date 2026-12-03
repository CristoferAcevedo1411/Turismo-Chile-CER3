"""Pronóstico del clima desde Open-Meteo (gratis y sin API key).

Se llama solo desde el servidor (las vistas), nunca desde JavaScript.
"""

import logging
from datetime import timedelta

import requests
from django.core.cache import cache
from django.utils import timezone

logger = logging.getLogger(__name__)

URL_PRONOSTICO = "https://api.open-meteo.com/v1/forecast"
DIAS_PRONOSTICO = 14
TIEMPO_ESPERA = 5  # segundos: si la API no responde, la pagina igual carga
DURACION_CACHE = 60 * 60  # una hora

# codigos WMO que devuelve Open-Meteo en "weather_code"
CONDICIONES = {
    0: "Despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Niebla",
    48: "Niebla con escarcha",
    51: "Llovizna ligera",
    53: "Llovizna",
    55: "Llovizna intensa",
    56: "Llovizna helada",
    57: "Llovizna helada intensa",
    61: "Lluvia ligera",
    63: "Lluvia",
    65: "Lluvia intensa",
    66: "Lluvia helada",
    67: "Lluvia helada intensa",
    71: "Nevada ligera",
    73: "Nevada",
    75: "Nevada intensa",
    77: "Granizo fino",
    80: "Chubascos ligeros",
    81: "Chubascos",
    82: "Chubascos intensos",
    85: "Chubascos de nieve",
    86: "Chubascos de nieve intensos",
    95: "Tormenta",
    96: "Tormenta con granizo",
    99: "Tormenta con granizo intenso",
}

def fecha_con_pronostico(fecha):
    hoy = timezone.localdate()
    return hoy <= fecha <= hoy + timedelta(days=DIAS_PRONOSTICO)

def pronostico_para(experiencia):
    """Devuelve None si la experiencia está fuera de los próximos 14 días,
    si la API falla o si no hay datos para esa fecha.

    Si hay datos: {"temp_min": 8.2, "temp_max": 19.5,
                   "condicion": "Parcialmente nublado", "codigo": 2}
    """
    if not fecha_con_pronostico(experiencia.fecha):
        return None

    clave = f"clima:{experiencia.latitud}:{experiencia.longitud}:{experiencia.fecha}"
    pronostico = cache.get(clave)
    if pronostico is None:
        pronostico = _consultar_api(experiencia.latitud, experiencia.longitud, experiencia.fecha)
        if pronostico is not None:
            cache.set(clave, pronostico, DURACION_CACHE)
    return pronostico


def _consultar_api(latitud, longitud, fecha):
    parametros = {
        "latitude": latitud,
        "longitude": longitud,
        "daily": "temperature_2m_max,temperature_2m_min,weather_code",
        "timezone": "America/Santiago",
        "start_date": fecha.isoformat(),
        "end_date": fecha.isoformat(),
    }
    try:
        respuesta = requests.get(URL_PRONOSTICO, params=parametros, timeout=TIEMPO_ESPERA)
        respuesta.raise_for_status()
        diario = respuesta.json()["daily"]
        temp_min = diario["temperature_2m_min"][0]
        temp_max = diario["temperature_2m_max"][0]
        codigo = diario["weather_code"][0]
    except (requests.RequestException, ValueError, KeyError, IndexError) as error:
        logger.warning("No se pudo obtener el clima: %s", error)
        return None

    if temp_min is None or temp_max is None or codigo is None:
        return None

    return {
        "temp_min": temp_min,
        "temp_max": temp_max,
        "condicion": CONDICIONES.get(codigo, "Sin información"),
        "codigo": codigo,
    }
