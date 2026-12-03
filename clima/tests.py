from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import Mock, patch

import requests
from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone

from .services import pronostico_para


def experiencia_en(dias):
    return SimpleNamespace(
        latitud=-39.27, longitud=-71.97, fecha=timezone.localdate() + timedelta(days=dias)
    )


def respuesta_api(temp_min=8.2, temp_max=19.5, codigo=2):
    respuesta = Mock()
    respuesta.json.return_value = {
        "daily": {
            "temperature_2m_min": [temp_min],
            "temperature_2m_max": [temp_max],
            "weather_code": [codigo],
        }
    }
    return respuesta


class PronosticoTests(TestCase):
    def setUp(self):
        cache.clear()

    @patch("clima.services.requests.get")
    def test_devuelve_pronostico(self, get):
        get.return_value = respuesta_api()
        self.assertEqual(
            pronostico_para(experiencia_en(3)),
            {"temp_min": 8.2, "temp_max": 19.5, "condicion": "Parcialmente nublado", "codigo": 2},
        )

    @patch("clima.services.requests.get")
    def test_fuera_de_14_dias_no_llama_a_la_api(self, get):
        self.assertIsNone(pronostico_para(experiencia_en(15)))
        self.assertIsNone(pronostico_para(experiencia_en(-1)))
        get.assert_not_called()

    @patch("clima.services.requests.get")
    def test_si_la_api_falla_devuelve_none(self, get):
        get.side_effect = requests.Timeout()
        self.assertIsNone(pronostico_para(experiencia_en(2)))

    @patch("clima.services.requests.get")
    def test_sin_datos_devuelve_none(self, get):
        get.return_value = respuesta_api(temp_min=None)
        self.assertIsNone(pronostico_para(experiencia_en(2)))

    @patch("clima.services.requests.get")
    def test_usa_cache(self, get):
        get.return_value = respuesta_api()
        experiencia = experiencia_en(4)
        pronostico_para(experiencia)
        pronostico_para(experiencia)
        self.assertEqual(get.call_count, 1)
