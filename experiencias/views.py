from django.shortcuts import get_object_or_404, render
from .models import Experiencia
from django.db.models import F, Q
from .forms import FiltroExperienciasForm
from clima.services import DIAS_PRONOSTICO, fecha_con_pronostico, pronostico_para
# Create your views here.

def home(request):
    experiencias_proximas = (
        Experiencia.objects.publicadas()
        .proximas(dias=DIAS_PRONOSTICO)
        .con_cupos()
        .order_by("fecha", "nombre")
    )

    tarjetas = []
    for experiencia in experiencias_proximas:
        pronostico = pronostico_para(experiencia)
        tarjetas.append((experiencia, pronostico))

    return render(
        request,
        "home.html",
        {"experiencias_proximas": tarjetas},
    )

    return render(
        request,
        "home.html",
        {"experiencias_proximas": experiencias_proximas},
    )

def catalogo(request):
    formulario = FiltroExperienciasForm(request.GET)
    experiencias = Experiencia.objects.publicadas().con_cupos()

    if formulario.is_valid():
        filtros = formulario.cleaned_data

        if filtros["q"]:
            experiencias = experiencias.filter(
                Q(nombre__icontains=filtros["q"])
                | Q(descripcion__icontains=filtros["q"])
            )

        if filtros["categoria"]:
            experiencias = experiencias.filter(categorias=filtros["categoria"])

        if filtros["ubicacion"]:
            experiencias = experiencias.filter(
                Q(ubicacion__icontains=filtros["ubicacion"])
                | Q(region__icontains=filtros["ubicacion"])
            )

        if filtros["fecha"]:
            experiencias = experiencias.filter(fecha=filtros["fecha"])

        if filtros["solo_con_cupos"]:
            experiencias = experiencias.vigentes().filter(
                cupos_ocupados_db__lt=F("capacidad_maxima")
            )
    else:
        experiencias = experiencias.none()

    return render(
        request,
        "experiencias/catalogo.html",
        {
            "formulario": formulario,
            "experiencias": experiencias.order_by("fecha", "nombre"),
        },
    )


def detalle(request, pk):
    experiencia = get_object_or_404(
        Experiencia.objects.publicadas().con_cupos(),
        pk=pk,
    )

    contexto = {
        "experiencia": experiencia,
        "mostrar_clima": fecha_con_pronostico(experiencia.fecha),
        "pronostico": pronostico_para(experiencia),
    }

    return render(request, "experiencias/detalle.html", contexto)