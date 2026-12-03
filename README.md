# Turismo-Chile-CER3

Proyecto del Certamen 3 de Taller de Lenguaje de Programación.

## Integrantes

- Cristofer Acevedo
- Pablo Villegas

## Descripción

Turismo Chile es una plataforma web para una agencia de turismo. Los visitantes pueden buscar experiencias por categoría, ubicación y fecha, consultar sus cupos y revisar el pronóstico meteorológico de las actividades próximas.

Los clientes pueden iniciar sesión, reservar para uno o más participantes y cancelar sus propias reservas. La agencia administra las experiencias, categorías y usuarios mediante Django Admin. El proyecto también ofrece una API pública que permite a otras plataformas consultar la oferta turística en formato JSON.

## Instalación y ejecución

Se necesita Git y Python con pip. Los siguientes comandos se ejecutan en PowerShell.

### 1. Clonar el repositorio e instalar las dependencias

```powershell
git clone https://github.com/CristoferAcevedo1411/Turismo-Chile-CER3.git
cd Turismo-Chile-CER3
py -m pip install -r requirements.txt
```

Si el repositorio ya está clonado, abre su carpeta y continúa desde allí.

### 2. Configurar Django y preparar la base de datos

```powershell
$env:DJANGO_SECRET_KEY = py -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
py manage.py migrate
py manage.py check
```

La variable `DJANGO_SECRET_KEY` dura mientras esté abierta esa terminal. Al abrir una terminal nueva, vuelve a ejecutar la primera línea antes de usar `manage.py`.

### 3. Cargar los datos de demostración

```powershell
py manage.py cargar_demo
```

Este comando prepara cinco categorías, nueve experiencias, dos clientes y cinco reservas. Ocho experiencias están publicadas y una queda como borrador. Las fechas se calculan a partir del día de la carga.

Al repetir el comando, se actualizan las experiencias de demostración y se reemplazan las reservas de `cliente1` y `cliente2`.

| Usuario de demostración | Contraseña inicial |
|---|---|
| `cliente1` | `turismo2026` |
| `cliente2` | `turismo2026` |

### 4. Crear el administrador e iniciar el servidor

Para crear la cuenta de administración por primera vez:

```powershell
py manage.py createsuperuser
```

Para iniciar el sitio:

```powershell
py manage.py runserver
```

- Portada: http://127.0.0.1:8000/
- Catálogo: http://127.0.0.1:8000/experiencias/
- Administración: http://127.0.0.1:8000/admin/

Para detener el servidor, presiona `Ctrl + C`.

## API pública de experiencias

La API utiliza Django REST Framework. Permite consultar experiencias publicadas sin iniciar sesión y devuelve respuestas en formato JSON. El único método admitido es `GET`.

| Método | Endpoint | Descripción |
|---|---|---|
| `GET` | `/api/experiencias/` | Lista todas las experiencias publicadas. |
| `GET` | `/api/experiencias/?categoria=astronomia` | Filtra las experiencias por el `slug` de la categoría. |
| `GET` | `/api/experiencias/<id>/` | Muestra el detalle de una experiencia publicada según su ID. |

### Parámetros

- `categoria` es opcional. Se envía en la URL y corresponde al `slug` de la categoría, por ejemplo `astronomia`, `naturaleza` o `aventura`. Si no hay coincidencias, la respuesta es una lista vacía `[]`.
- `id` es el identificador numérico de la experiencia. Se obtiene desde el listado y se incluye en la ruta de detalle.

### Ejemplo de consulta

Con el servidor iniciado, abre una segunda terminal y ejecuta:

```powershell
curl.exe -i "http://127.0.0.1:8000/api/experiencias/?categoria=astronomia"
```

Ejemplo de respuesta para el tour astronómico de los datos de demostración. El ID y la fecha pueden variar según la base de datos y el día de carga.

```json
[
  {
    "id": 1,
    "nombre": "Tour astronómico en el desierto",
    "descripcion": "Observación de estrellas con telescopios y guía experto en uno de los cielos más limpios del mundo.",
    "categorias": [
      {"nombre": "Astronomía", "slug": "astronomia"},
      {"nombre": "Naturaleza", "slug": "naturaleza"}
    ],
    "ubicacion": "San Pedro de Atacama",
    "region": "Antofagasta",
    "latitud": "-22.908700",
    "longitud": "-68.199700",
    "imagen": null,
    "fecha": "2026-12-05",
    "hora_inicio": "21:30:00",
    "duracion_horas": "3.0",
    "precio_por_persona": 35000,
    "capacidad_maxima": 12,
    "cupos_disponibles": 11
  }
]
```

El listado devuelve una lista de objetos. Al consultar el detalle por ID, la API devuelve directamente el objeto de esa experiencia. Los precios se expresan en pesos chilenos.

### Códigos de respuesta

| Código | Cuándo se obtiene |
|---|---|
| `200 OK` | La consulta del listado o detalle fue exitosa. También se usa cuando un filtro válido devuelve una lista vacía. |
| `404 Not Found` | El ID consultado no existe o corresponde a una experiencia sin publicar. |
| `405 Method Not Allowed` | Se envía `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD` u `OPTIONS` al listado o al detalle. |

La API muestra el total de cupos disponibles. Los datos personales de los clientes y sus reservas individuales son privados.

## Demostración del flujo de reservas

1. Carga los datos con `py manage.py cargar_demo` e inicia el servidor.
2. Entra al sitio como `cliente1` y abre **Kayak en el lago Villarrica**. Inicialmente tiene seis cupos disponibles.
3. Reserva para una persona. El total de la reserva será de $25.000 y quedarán cinco cupos.
4. Abre **Mis reservas** y cancela la reserva que acabas de crear. La experiencia volverá a mostrar seis cupos.
5. Consulta **Rafting en el río Trancura** para ver una actividad que ya tiene todos sus cupos ocupados.

## Pronóstico meteorológico

La portada y el detalle muestran la temperatura mínima, la máxima y la condición prevista para las actividades de los próximos 14 días. Django consulta Open-Meteo desde el servidor usando la fecha y las coordenadas de la experiencia. Si el servicio no responde, la página muestra un aviso y el visitante puede seguir utilizando el sitio.

## Pruebas

Desde la carpeta que contiene `manage.py`, con `DJANGO_SECRET_KEY` configurada, ejecuta:

```powershell
py manage.py test
```