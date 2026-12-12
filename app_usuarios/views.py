import random

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import Mascota, Perfil
from .permisos import crear_roles
from .validaciones import CAMPOS_REGISTRO, validar_mascota, validar_registro


def registro(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    errores = []
    datos = {}

    if request.method == "POST":
        datos = {campo: request.POST.get(campo, "").strip() for campo in CAMPOS_REGISTRO}
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")
        errores = validar_registro(datos, password, password2)

        if not errores:
            codigo = f"{random.randint(100000, 999999)}"
            request.session["registro_pendiente"] = {
                "datos": datos,
                "password": password,
                "codigo": codigo,
            }
            enviado = False
            if getattr(settings, "EMAIL_HOST", ""):
                try:
                    send_mail(
                        "Código de verificación · Patitas del Valle",
                        f"Hola {datos['first_name']}, tu código de verificación es: {codigo}",
                        getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@patitas.local"),
                        [datos["email"]],
                        fail_silently=False,
                    )
                    enviado = True
                except Exception:
                    enviado = False

            if enviado:
                messages.info(request, f"Enviamos un código de 6 dígitos a {datos['email']}.")
            else:
                messages.info(
                    request,
                    f"Código de verificación generado para {datos['email']}: {codigo}",
                )
            return redirect("verificar_correo")

    return render(request, "app_usuarios/registro.html", {"errores": errores, "datos": datos})


def verificar_correo(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    pendiente = request.session.get("registro_pendiente")
    if not pendiente:
        messages.warning(request, "Primero complete el formulario de registro.")
        return redirect("registro")

    errores = []
    if request.method == "POST":
        codigo_ingresado = request.POST.get("codigo", "").strip()
        if codigo_ingresado != pendiente["codigo"]:
            errores.append("El código de verificación es incorrecto.")
        else:
            datos = pendiente["datos"]
            if User.objects.filter(username__iexact=datos["username"]).exists():
                errores.append("Ese nombre de usuario ya fue registrado.")
            elif User.objects.filter(email__iexact=datos["email"]).exists():
                errores.append("Ese correo electrónico ya fue registrado.")
            else:
                usuario = User.objects.create_user(
                    username=datos["username"],
                    email=datos["email"],
                    password=pendiente["password"],
                    first_name=datos["first_name"],
                    last_name=datos["last_name"],
                )
                Perfil.objects.create(
                    usuario=usuario,
                    telefono=datos["telefono"],
                    direccion=datos["direccion"],
                    barrio=datos["barrio"],
                )
                cliente, _ = crear_roles()
                usuario.groups.add(cliente)
                request.session.pop("registro_pendiente", None)

                login(request, usuario)
                messages.success(
                    request,
                    f"¡Bienvenido(a), {usuario.first_name}! Su correo fue verificado y su cuenta creada.",
                )
                return redirect("inicio")

    return render(
        request,
        "app_usuarios/verificar_correo.html",
        {"errores": errores, "correo": pendiente["datos"]["email"]},
    )


def iniciar_sesion(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    siguiente = request.POST.get("next") or request.GET.get("next", "")
    error = None

    if request.method == "POST":
        usuario = authenticate(
            request,
            username=request.POST.get("username", "").strip(),
            password=request.POST.get("password", ""),
        )
        if usuario is not None:
            login(request, usuario)
            messages.success(request, f"Hola de nuevo, {usuario.first_name or usuario.username}.")
            destino_seguro = url_has_allowed_host_and_scheme(
                siguiente, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            )
            if siguiente and destino_seguro:
                return redirect(siguiente)
            return redirect("inicio")
        error = "Usuario o contraseña incorrectos."

    return render(request, "app_usuarios/login.html", {"error": error, "siguiente": siguiente})


@require_POST
def cerrar_sesion(request):
    logout(request)
    messages.info(request, "Su sesión se cerró correctamente.")
    return redirect("inicio")


@login_required
def perfil(request):
    perfil_cliente, _ = Perfil.objects.get_or_create(usuario=request.user)
    mascotas = Mascota.objects.filter(propietario=request.user)
    return render(request, "app_usuarios/perfil.html", {"perfil": perfil_cliente, "mascotas": mascotas})


@login_required
def editar_perfil(request):
    perfil_cliente, _ = Perfil.objects.get_or_create(usuario=request.user)
    errores = []
    datos = {
        "first_name": request.user.first_name,
        "last_name": request.user.last_name,
        "telefono": perfil_cliente.telefono,
        "direccion": perfil_cliente.direccion,
        "barrio": perfil_cliente.barrio,
    }

    if request.method == "POST":
        datos = {
            "first_name": request.POST.get("first_name", "").strip(),
            "last_name": request.POST.get("last_name", "").strip(),
            "telefono": request.POST.get("telefono", "").strip(),
            "direccion": request.POST.get("direccion", "").strip(),
            "barrio": request.POST.get("barrio", "").strip(),
        }
        if not datos["first_name"]:
            errores.append("El nombre es obligatorio.")
        if datos["telefono"]:
            if not datos["telefono"].isdigit():
                errores.append("El teléfono debe contener solo números.")
            elif len(datos["telefono"]) != 10:
                errores.append("El teléfono debe tener 10 dígitos.")

        if not errores:
            request.user.first_name = datos["first_name"]
            request.user.last_name = datos["last_name"]
            request.user.save(update_fields=["first_name", "last_name"])

            perfil_cliente.telefono = datos["telefono"]
            perfil_cliente.direccion = datos["direccion"]
            perfil_cliente.barrio = datos["barrio"]
            perfil_cliente.save(update_fields=["telefono", "direccion", "barrio"])

            messages.success(request, "Perfil actualizado correctamente.")
            return redirect("perfil")

    return render(request, "app_usuarios/editar_perfil.html", {"errores": errores, "datos": datos})


@login_required
def nueva_mascota(request):
    errores = []
    datos = {}

    if request.method == "POST":
        datos = {campo: request.POST.get(campo, "").strip() for campo in ("nombre", "especie", "raza", "edad_anios")}
        errores = validar_mascota(datos)

        if not errores:
            Mascota.objects.create(
                propietario=request.user,
                nombre=datos["nombre"],
                especie=datos["especie"],
                raza=datos["raza"],
                edad_anios=int(datos["edad_anios"]),
            )
            messages.success(request, f"{datos['nombre']} fue registrado(a) correctamente.")
            return redirect("perfil")

    return render(
        request,
        "app_usuarios/mascota_form.html",
        {"errores": errores, "datos": datos, "especies": Mascota.ESPECIES},
    )


@login_required
@require_POST
def eliminar_mascota(request, id):
    mascota = get_object_or_404(Mascota, id=id, propietario=request.user)
    mascota.delete()
    messages.info(request, "Mascota eliminada.")
    return redirect("perfil")
