from django.urls import path

from . import views

app_name = "api"

urlpatterns = [
    path("experiencias/", views.ListaExperiencias.as_view(), name="lista"),
    path("experiencias/<int:pk>/", views.DetalleExperiencia.as_view(), name="detalle"),
]