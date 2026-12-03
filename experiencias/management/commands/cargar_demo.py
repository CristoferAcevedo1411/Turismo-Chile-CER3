from datetime import time, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from experiencias.models import Categoria, Experiencia
from reservas.models import Reserva

CLAVE_DEMO = "turismo2026"

CATEGORIAS = [
    ("Aventura", "aventura", "Actividades con adrenalina al aire libre."),
    ("Naturaleza", "naturaleza", "Parques, lagos, glaciares y paisajes."),
    ("Cultura", "cultura", "Historia, patrimonio y tradiciones."),
    ("Gastronomía", "gastronomia", "Vinos, comida típica y sabores locales."),
    ("Astronomía", "astronomia", "Cielos limpios para observar estrellas."),
]

# (nombre, categorias, ubicacion, region, lat, lon, dias desde hoy, hora,
#  duracion, precio, capacidad, publicada, descripcion)
EXPERIENCIAS = [
    ("Tour astronómico en el desierto", ["astronomia", "naturaleza"],
     "San Pedro de Atacama", "Antofagasta", -22.908700, -68.199700, 2, time(21, 30),
     3, 35000, 12, True,
     "Observación de estrellas con telescopios y guía experto en uno de los cielos más limpios del mundo."),
    ("Kayak en el lago Villarrica", ["aventura", "naturaleza"],
     "Pucón", "Araucanía", -39.282000, -71.954500, 4, time(10, 0),
     2.5, 25000, 8, True,
     "Recorrido guiado en kayak con vista al volcán Villarrica. Incluye equipo y chaleco salvavidas."),
    ("Recorrido por los cerros de Valparaíso", ["cultura"],
     "Valparaíso", "Valparaíso", -33.047200, -71.612700, 6, time(11, 0),
     3, 15000, 15, True,
     "Caminata por ascensores, miradores y murales del barrio patrimonial."),
    ("Ruta del vino en Colchagua", ["gastronomia", "cultura"],
     "Santa Cruz", "O'Higgins", -34.638600, -71.365400, 9, time(12, 0),
     5, 55000, 10, True,
     "Visita a dos viñas con degustación de vinos y almuerzo campestre."),
    ("Rafting en el río Trancura", ["aventura"],
     "Pucón", "Araucanía", -39.270000, -71.750000, 12, time(15, 0),
     2, 30000, 6, True,
     "Descenso en balsa por rápidos clase III con guías certificados."),
    ("Termas Geométricas", ["naturaleza"],
     "Coñaripe", "Los Ríos", -39.499400, -71.869700, 20, time(10, 0),
     6, 40000, 20, True,
     "Día completo en las termas rodeadas de bosque nativo. Incluye traslado desde Pucón."),
    ("Trekking a la base de las Torres", ["aventura", "naturaleza"],
     "Torres del Paine", "Magallanes", -50.942300, -73.406800, 35, time(7, 0),
     9, 70000, 10, True,
     "Caminata exigente hasta el mirador de las Torres del Paine con guía bilingüe."),
    ("Cajón del Maipo en bicicleta", ["aventura"],
     "San José de Maipo", "Metropolitana", -33.638600, -70.354200, -3, time(9, 0),
     4, 20000, 10, True,
     "Ruta en bicicleta por el cajón con parada en el embalse El Yeso. (Actividad ya realizada)"),
    ("Moáis de Rano Raraku", ["cultura"],
     "Isla de Pascua", "Valparaíso", -27.121200, -109.288600, 7, time(9, 30),
     4, 45000, 12, False,
     "Borrador sin publicar: no debe aparecer en el sitio ni en la API."),
]


class Command(BaseCommand):
    help = "Carga categorías, experiencias, clientes y reservas de prueba."

    @transaction.atomic
    def handle(self, *args, **opciones):
        hoy = timezone.localdate()

        categorias = {}
        for nombre, slug, descripcion in CATEGORIAS:
            categorias[slug], _ = Categoria.objects.update_or_create(
                slug=slug, defaults={"nombre": nombre, "descripcion": descripcion}
            )

        experiencias = {}
        for (nombre, slugs, ubicacion, region, lat, lon, dias, hora, duracion,
             precio, capacidad, publicada, descripcion) in EXPERIENCIAS:
            experiencia, _ = Experiencia.objects.update_or_create(
                nombre=nombre,
                defaults={
                    "descripcion": descripcion,
                    "ubicacion": ubicacion,
                    "region": region,
                    "latitud": lat,
                    "longitud": lon,
                    "fecha": hoy + timedelta(days=dias),
                    "hora_inicio": hora,
                    "duracion_horas": duracion,
                    "precio_por_persona": precio,
                    "capacidad_maxima": capacidad,
                    "publicada": publicada,
                },
            )
            experiencia.categorias.set([categorias[s] for s in slugs])
            experiencias[nombre] = experiencia

        clientes = []
        for usuario in ["cliente1", "cliente2"]:
            cliente, creado = User.objects.get_or_create(username=usuario)
            if creado:
                cliente.set_password(CLAVE_DEMO)
                cliente.save()
            clientes.append(cliente)

        # se borran solo las reservas de los clientes demo para que el comando se pueda repetir
        Reserva.objects.filter(cliente__in=clientes).delete()
        reservas = [
            (clientes[0], "Kayak en el lago Villarrica", 2, Reserva.Estado.ACTIVA),
            (clientes[0], "Recorrido por los cerros de Valparaíso", 3, Reserva.Estado.CANCELADA),
            (clientes[0], "Rafting en el río Trancura", 4, Reserva.Estado.ACTIVA),
            # completa el rafting para mostrar una experiencia sin cupos
            (clientes[1], "Rafting en el río Trancura", 2, Reserva.Estado.ACTIVA),
            (clientes[1], "Tour astronómico en el desierto", 1, Reserva.Estado.ACTIVA),
        ]
        for cliente, nombre, cantidad, estado in reservas:
            Reserva.objects.create(
                cliente=cliente,
                experiencia=experiencias[nombre],
                cantidad_participantes=cantidad,
                estado=estado,
                cancelada_en=timezone.now() if estado == Reserva.Estado.CANCELADA else None,
            )

        self.stdout.write(self.style.SUCCESS(
            f"Datos demo cargados: {len(categorias)} categorías, {len(experiencias)} "
            f"experiencias y {len(reservas)} reservas."
        ))
        self.stdout.write(f"Clientes de prueba: cliente1 y cliente2 (contraseña: {CLAVE_DEMO})")
