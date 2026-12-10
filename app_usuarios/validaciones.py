from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import Mascota

CAMPOS_REGISTRO = ("username", "first_name", "last_name", "email", "telefono", "direccion", "barrio")


def validar_registro(datos, password, password2):
    errores = []

    if not datos["username"]:
        errores.append("El nombre de usuario es obligatorio.")
    elif len(datos["username"]) > 150:
        errores.append("El nombre de usuario no puede superar los 150 caracteres.")
    elif User.objects.filter(username__iexact=datos["username"]).exists():
        errores.append("Ese nombre de usuario ya está en uso.")

    if not datos["first_name"]:
        errores.append("El nombre es obligatorio.")
    elif len(datos["first_name"]) < 2:
        errores.append("El nombre debe tener al menos 2 letras.")

    correo = datos["email"]
    if "@" not in correo or "." not in correo.split("@")[-1]:
        errores.append("El correo electrónico no es válido.")
    elif User.objects.filter(email__iexact=correo).exists():
        errores.append("Ya existe una cuenta con ese correo electrónico.")

    if datos["telefono"]:
        if not datos["telefono"].isdigit():
            errores.append("El teléfono debe contener solo números.")
        elif len(datos["telefono"]) != 10:
            errores.append("El teléfono debe tener 10 dígitos.")

    if password != password2:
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

    if not datos["nombre"]:
        errores.append("El nombre de la mascota es obligatorio.")
    if datos["especie"] not in especies_validas:
        errores.append("Seleccione una especie válida.")
    if not datos["edad_anios"].isdigit() or int(datos["edad_anios"]) > 40:
        errores.append("La edad debe ser un número entero entre 0 y 40.")

    return errores
