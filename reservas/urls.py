from django.urls import path

from . import views

app_name = "reservas"

urlpatterns = [
    path("", views.mis_reservas, name="mis_reservas"),
    path("nueva/<int:pk>/", views.crear, name="crear"),
    path("<int:pk>/cancelar/", views.cancelar, name="cancelar"),
]
