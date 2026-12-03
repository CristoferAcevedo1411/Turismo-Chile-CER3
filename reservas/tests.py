from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from experiencias.models import Experiencia

from .models import Reserva


def crear_experiencia(**datos):
    valores = {
        "nombre": "Kayak en el lago",
        "descripcion": "Paseo guiado",
        "ubicacion": "Pucón",
        "region": "Araucanía",
        "latitud": -39.27,
        "longitud": -71.97,
        "fecha": timezone.localdate() + timedelta(days=5),
        "duracion_horas": 3,
        "precio_por_persona": 20000,
        "capacidad_maxima": 4,
        "publicada": True,
    }
    valores.update(datos)
    return Experiencia.objects.create(**valores)


class ReservaTests(TestCase):
    def setUp(self):
        self.cliente = User.objects.create_user("ana", password="clave-segura-123")
        self.otro = User.objects.create_user("beto", password="clave-segura-123")
        self.experiencia = crear_experiencia()
        self.client.force_login(self.cliente)

    def reservar(self, cantidad, experiencia=None):
        experiencia = experiencia or self.experiencia
        return self.client.post(
            reverse("reservas:crear", args=[experiencia.pk]),
            {"cantidad_participantes": cantidad},
        )

    def test_reserva_calcula_costo_total(self):
        respuesta = self.reservar(3)
        self.assertRedirects(respuesta, reverse("reservas:mis_reservas"))
        reserva = Reserva.objects.get()
        self.assertEqual(reserva.costo_total, 60000)
        self.assertEqual(reserva.cliente, self.cliente)

    def test_no_permite_superar_capacidad(self):
        self.reservar(3)
        respuesta = self.reservar(2)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Solo quedan 1 cupo(s)")
        self.assertEqual(Reserva.objects.count(), 1)

    def test_no_permite_cero_participantes(self):
        self.reservar(0)
        self.assertFalse(Reserva.objects.exists())

    def test_no_permite_reservar_experiencia_pasada(self):
        pasada = crear_experiencia(fecha=timezone.localdate() - timedelta(days=1))
        self.reservar(1, pasada)
        self.assertFalse(Reserva.objects.exists())

    def test_experiencia_no_publicada_da_404(self):
        oculta = crear_experiencia(publicada=False)
        self.assertEqual(self.reservar(1, oculta).status_code, 404)

    def test_requiere_iniciar_sesion(self):
        self.client.logout()
        respuesta = self.client.get(reverse("reservas:mis_reservas"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn("login", respuesta.url)

    def test_mis_reservas_muestra_solo_las_propias(self):
        Reserva.objects.create(
            cliente=self.otro, experiencia=self.experiencia, cantidad_participantes=1
        )
        respuesta = self.client.get(reverse("reservas:mis_reservas"))
        self.assertEqual(len(respuesta.context["reservas"]), 0)

    def test_cancelar_libera_cupos(self):
        self.reservar(4)
        reserva = Reserva.objects.get()
        self.assertEqual(self.experiencia.cupos_disponibles, 0)

        self.client.post(reverse("reservas:cancelar", args=[reserva.pk]))
        reserva.refresh_from_db()
        self.assertEqual(reserva.estado, Reserva.Estado.CANCELADA)
        self.assertIsNotNone(reserva.cancelada_en)
        self.assertEqual(self.experiencia.cupos_disponibles, 4)

    def test_no_puede_cancelar_reserva_ajena(self):
        ajena = Reserva.objects.create(
            cliente=self.otro, experiencia=self.experiencia, cantidad_participantes=1
        )
        respuesta = self.client.post(reverse("reservas:cancelar", args=[ajena.pk]))
        self.assertEqual(respuesta.status_code, 404)
        ajena.refresh_from_db()
        self.assertEqual(ajena.estado, Reserva.Estado.ACTIVA)

    def test_cancelar_no_cambia_costo_si_cambio_el_precio(self):
        self.reservar(2)
        reserva = Reserva.objects.get()
        Experiencia.objects.filter(pk=self.experiencia.pk).update(precio_por_persona=99999)
        reserva.refresh_from_db()
        reserva.cancelar()
        reserva.refresh_from_db()
        self.assertEqual(reserva.costo_total, 40000)
