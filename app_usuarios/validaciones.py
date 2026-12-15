from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import Mascota

CAMPOS_REGISTRO = (
    "username",
    "first_name",
    "last_name",
    "email",
    "email2",
    "telefono",
    "direccion",
    "barrio",
)


def validar_registro(datos, password, password2):
    errores = []

    if not datos.get("username"):
        errores.append("Debes ingresar un nombre de usuario.")
    elif len(datos["username"]) > 150:
        errores.append("El nombre de usuario no puede superar 150 caracteres.")
    elif User.objects.filter(username__iexact=datos["username"]).exists():
        errores.append("Ese nombre de usuario ya está registrado.")

    if not datos.get("first_name"):
        errores.append("El nombre es obligatorio.")
    elif len(datos["first_name"]) < 2:
        errores.append("El nombre debe tener al menos 2 caracteres.")

    if not datos.get("last_name"):
        errores.append("El apellido es obligatorio.")
    elif len(datos["last_name"]) < 2:
        errores.append("El apellido debe tener al menos 2 caracteres.")

    correo = datos.get("email", "")
    correo2 = datos.get("email2", "")
    if not correo or "@" not in correo or "." not in correo.split("@")[-1]:
        errores.append("Ingresa un correo electrónico válido.")
    elif not correo2:
        errores.append("Debes confirmar tu correo electrónico.")
    elif correo.lower() != correo2.lower():
        errores.append("Los dos correos electrónicos no coinciden.")
    elif User.objects.filter(email__iexact=correo).exists():
        errores.append("Ya existe una cuenta asociada a ese correo.")

    telefono = datos.get("telefono", "")
    if not telefono:
        errores.append("El teléfono es obligatorio.")
    elif not telefono.isdigit() or len(telefono) != 10:
        errores.append("El teléfono debe tener exactamente 10 dígitos numéricos.")

    if not datos.get("barrio"):
        errores.append("El barrio es obligatorio.")

    if not datos.get("direccion"):
        errores.append("La dirección es obligatoria.")

    if not password or not password2:
        errores.append("Debes escribir y repetir la contraseña.")
    elif password != password2:
        errores.append("Las contraseñas no coinciden.")
    else:
        try:
            validate_password(password)
        except ValidationError as error:
            errores.extend(error.messages)

    return errores


def validar_mascota(datos):
    errores = []
    especies_validas = [codigo for codigo, _ in Mascota.ESPECIES]

    if not datos.get("nombre"):
        errores.append("El nombre de la mascota es obligatorio.")
    if datos.get("especie") not in especies_validas:
        errores.append("Elige una especie válida.")
    if not datos.get("edad_anios", "").isdigit() or int(datos["edad_anios"]) > 40:
        errores.append("La edad debe ser un número entero entre 0 y 40.")

    return errores
