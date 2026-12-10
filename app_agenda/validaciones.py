from datetime import datetime, timedelta

from django.utils import timezone

from .models import Cita

HORA_APERTURA = 8
HORA_CIERRE = 17
DIA_CERRADO = 6  # Domingo


def validar_cita(servicio, mascota, fecha_texto):
    errores = []

    if mascota is None:
        errores.append("Seleccione una de sus mascotas.")

    try:
        naive = datetime.strptime(fecha_texto, "%Y-%m-%dT%H:%M")
    except (TypeError, ValueError):
        errores.append("Indique una fecha y hora válidas.")
        return None, errores

    fecha_hora = timezone.make_aware(naive)

    if fecha_hora < timezone.now() + timedelta(hours=1):
        errores.append("La cita debe programarse con al menos una hora de anticipación.")
    if fecha_hora.weekday() == DIA_CERRADO:
        errores.append("No atendemos los domingos. Elija de lunes a sábado.")
    if not (HORA_APERTURA <= fecha_hora.hour < HORA_CIERRE):
        errores.append("El horario de atención es de 8:00 a.m. a 5:00 p.m.")
    if fecha_hora.minute not in (0, 30):
        errores.append("Las citas se programan en punto o y media (por ejemplo 9:00 o 9:30).")

    cupo_ocupado = (
        Cita.objects.filter(servicio=servicio, fecha_hora=fecha_hora)
        .exclude(estado="CANCELADA")
        .exists()
    )
    if cupo_ocupado:
        errores.append("Ese horario ya está reservado para este servicio. Elija otro.")

    return (None if errores else fecha_hora), errores
