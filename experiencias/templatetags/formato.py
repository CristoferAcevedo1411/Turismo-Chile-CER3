from django import template

register = template.Library()


@register.filter
def clp(valor):
    # 35000 -> "35.000" (en Chile los miles se separan con punto)
    return f"{valor:,}".replace(",", ".")
