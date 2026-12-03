from rest_framework import serializers

from experiencias.models import Categoria, Experiencia


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["nombre", "slug"]


class ExperienciaSerializer(serializers.ModelSerializer):
    categorias = CategoriaSerializer(many=True, read_only=True)
    cupos_disponibles = serializers.IntegerField(read_only=True)

    class Meta:
        model = Experiencia
        fields = [
            "id",
            "nombre",
            "descripcion",
            "categorias",
            "ubicacion",
            "region",
            "latitud",
            "longitud",
            "imagen",
            "fecha",
            "hora_inicio",
            "duracion_horas",
            "precio_por_persona",
            "capacidad_maxima",
            "cupos_disponibles",
        ]
        read_only_fields = fields