from django import forms

from .models import Categoria


class FiltroExperienciasForm(forms.Form):
    q = forms.CharField(
        label="Buscar por nombre o descripción",
        required=False,
    )
    categoria = forms.ModelChoiceField(
        label="Categoría",
        queryset=Categoria.objects.all(),
        to_field_name="slug",
        empty_label="Todas las categorías",
        required=False,
    )
    ubicacion = forms.CharField(
        label="Ciudad o región",
        required=False,
    )
    fecha = forms.DateField(
        label="Fecha de la actividad",
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
        input_formats=["%Y-%m-%d"],
        required=False,
    )
    solo_con_cupos = forms.BooleanField(
        label="Solo experiencias con cupos",
        required=False,
    )