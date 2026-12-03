from django import forms

from .models import Reserva


class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        # el cliente, la experiencia y el costo los pone la vista, no el usuario
        fields = ["cantidad_participantes"]
        labels = {"cantidad_participantes": "Cantidad de participantes"}

    def __init__(self, *args, experiencia, **kwargs):
        super().__init__(*args, **kwargs)
        self.experiencia = experiencia
        campo = self.fields["cantidad_participantes"]
        campo.min_value = 1
        campo.widget.attrs.update(
            {"min": 1, "max": max(experiencia.cupos_disponibles, 1)}
        )

    def clean_cantidad_participantes(self):
        cantidad = self.cleaned_data["cantidad_participantes"]
        disponibles = self.experiencia.cupos_disponibles
        if cantidad > disponibles:
            raise forms.ValidationError(
                f"Solo quedan {disponibles} cupo(s) disponibles para esta experiencia."
            )
        return cantidad
