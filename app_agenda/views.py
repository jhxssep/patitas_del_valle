from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from app_catalogo.models import Servicio
from app_usuarios.models import Mascota

from .models import Cita
from .validaciones import validar_cita


@login_required
def agendar(request, servicio_id):
    servicio = get_object_or_404(Servicio, id=servicio_id, activo=True)
    mascotas = Mascota.objects.filter(propietario=request.user)

    if not mascotas.exists():
        messages.warning(request, "Para agendar un servicio primero registre a su mascota.")
        return redirect("nueva_mascota")

    errores = []
    datos = {"mascota": "", "fecha_hora": "", "observaciones": ""}

    if request.method == "POST":
        datos = {
            "mascota": request.POST.get("mascota", ""),
            "fecha_hora": request.POST.get("fecha_hora", ""),
            "observaciones": request.POST.get("observaciones", "").strip(),
        }
        mascota = mascotas.filter(id=datos["mascota"]).first() if datos["mascota"].isdigit() else None
        fecha_hora, errores = validar_cita(servicio, mascota, datos["fecha_hora"])

        if not errores:
            Cita.objects.create(
                cliente=request.user,
                mascota=mascota,
                servicio=servicio,
                fecha_hora=fecha_hora,
                observaciones=datos["observaciones"],
            )
            messages.success(request, "Su cita fue solicitada. Le confirmaremos pronto.")
            return redirect("mis_citas")

    contexto = {"servicio": servicio, "mascotas": mascotas, "datos": datos, "errores": errores}
    return render(request, "app_agenda/agendar.html", contexto)


@login_required
def mis_citas(request):
    citas = Cita.objects.filter(cliente=request.user).select_related("servicio", "mascota")
    return render(request, "app_agenda/mis_citas.html", {"citas": citas})


@login_required
@require_POST
def cancelar_cita(request, id):
    cita = get_object_or_404(Cita, id=id, cliente=request.user)
    if cita.estado in ("SOLICITADA", "CONFIRMADA"):
        cita.estado = "CANCELADA"
        cita.save(update_fields=["estado"])
        messages.info(request, "La cita fue cancelada.")
    else:
        messages.error(request, "Esta cita ya no se puede cancelar.")
    return redirect("mis_citas")
