from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.renderers import JSONRenderer

from experiencias.models import Experiencia
from .serializers import ExperienciaSerializer


class ExperienciaPublicaMixin:
    serializer_class = ExperienciaSerializer
    authentication_classes = []
    permission_classes = [AllowAny]
    renderer_classes = [JSONRenderer]
    http_method_names = ["get"]

    def get_queryset(self):
        return (
            Experiencia.objects.publicadas()
            .con_cupos()
            .prefetch_related("categorias")
        )


class ListaExperiencias(ExperienciaPublicaMixin, generics.ListAPIView):
    def get_queryset(self):
        experiencias = super().get_queryset()
        categoria = self.request.query_params.get("categoria")

        if categoria:
            experiencias = experiencias.filter(categorias__slug=categoria)

        return experiencias


class DetalleExperiencia(ExperienciaPublicaMixin, generics.RetrieveAPIView):
    pass