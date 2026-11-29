from django.shortcuts import render

from .models import Experiencia
# Create your views here.

def home(request):
    experiencias_proximas = (
        Experiencia.objects.publicadas()
        .proximas(dias=14)
        .con_cupos()
        .order_by("fecha", "nombre")
    )

    return render(
        request,
        "home.html",
        {"experiencias_proximas": experiencias_proximas},
    )