from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from experiencias.models import Experiencia

from .forms import ReservaForm
from .models import Reserva


@login_required
@require_http_methods(["GET", "POST"])
def crear(request, pk):
    experiencia = get_object_or_404(Experiencia.objects.publicadas(), pk=pk)

    if not experiencia.es_reservable:
        messages.error(request, "Esta experiencia ya no se puede reservar.")
        return redirect(experiencia)

    if request.method == "POST":
        with transaction.atomic():
            # se bloquea la fila de la experiencia y se vuelven a contar los cupos,
            # asi dos personas reservando al mismo tiempo no sobrepasan la capacidad
            experiencia = Experiencia.objects.select_for_update().get(pk=experiencia.pk)
            formulario = ReservaForm(request.POST, experiencia=experiencia)
            if formulario.is_valid():
                reserva = formulario.save(commit=False)
                reserva.cliente = request.user
                reserva.experiencia = experiencia
                reserva.save()
                messages.success(
                    request,
                    f"Reserva creada: {reserva.cantidad_participantes} participante(s) "
                    f"para {experiencia.nombre}.",
                )
                return redirect("reservas:mis_reservas")
    else:
        formulario = ReservaForm(experiencia=experiencia)

    return render(
        request,
        "reservas/crear.html",
        {"experiencia": experiencia, "formulario": formulario},
    )


@login_required
def mis_reservas(request):
    reservas = request.user.reservas.select_related("experiencia")
    return render(request, "reservas/mis_reservas.html", {"reservas": reservas})


@login_required
@require_http_methods(["GET", "POST"])
def cancelar(request, pk):
    # filtrar por cliente hace que una reserva ajena responda 404
    reserva = get_object_or_404(
        Reserva.objects.select_related("experiencia"), pk=pk, cliente=request.user
    )

    if not reserva.puede_cancelarse:
        messages.error(request, "Esta reserva ya no se puede cancelar.")
        return redirect("reservas:mis_reservas")

    if request.method == "POST":
        reserva.cancelar()
        messages.success(request, f"Reserva de {reserva.experiencia.nombre} cancelada.")
        return redirect("reservas:mis_reservas")

    return render(request, "reservas/confirmar_cancelar.html", {"reserva": reserva})
