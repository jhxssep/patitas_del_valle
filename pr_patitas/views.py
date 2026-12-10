from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from app_agenda.models import Cita
from app_catalogo.models import Producto, Servicio
from app_pedidos.models import Pedido
from app_usuarios.permisos import solo_administradores


def inicio(request):
    contexto = {
        "destacados": Producto.objects.filter(disponible=True, stock__gt=0)[:4],
        "servicios": Servicio.objects.filter(activo=True)[:3],
    }
    return render(request, "inicio.html", contexto)


@login_required
@solo_administradores
def panel_admin(request):
    tab = request.GET.get("tab", "pedidos")
    if tab not in ("pedidos", "citas", "inventario"):
        tab = "pedidos"

    filtro_pedido = request.GET.get("estado_pedido", "")
    filtro_cita = request.GET.get("estado_cita", "")

    pedidos_activos = Pedido.objects.exclude(estado="CANCELADO")
    total_ventas = sum(pedido.total for pedido in pedidos_activos)

    pedidos = Pedido.objects.select_related("cliente")
    if filtro_pedido:
        pedidos = pedidos.filter(estado=filtro_pedido)

    citas = Cita.objects.select_related("cliente", "mascota", "servicio").order_by("-fecha_hora")
    if filtro_cita:
        citas = citas.filter(estado=filtro_cita)

    productos = Producto.objects.select_related("categoria").order_by("stock", "nombre")
    bajo_stock_count = Producto.objects.filter(disponible=True, stock__lt=5).count()

    contexto = {
        "tab": tab,
        "filtro_pedido": filtro_pedido,
        "filtro_cita": filtro_cita,
        "total_ventas": total_ventas,
        "total_pedidos": pedidos_activos.count(),
        "pedidos_pendientes": Pedido.objects.filter(estado="PENDIENTE").count(),
        "citas_solicitadas": Cita.objects.filter(estado="SOLICITADA").count(),
        "total_clientes": User.objects.filter(is_staff=False, is_superuser=False).count(),
        "bajo_stock_count": bajo_stock_count,
        "pedidos": pedidos[:20],
        "citas": citas[:20],
        "productos": productos,
        "estados_pedido": Pedido.ESTADOS,
        "estados_cita": Cita.ESTADOS,
    }
    return render(request, "panel_admin.html", contexto)


@login_required
@solo_administradores
@require_POST
def cambiar_estado_pedido(request, id):
    pedido = get_object_or_404(Pedido, id=id)
    nuevo_estado = request.POST.get("estado", "")
    estados_validos = [codigo for codigo, _ in Pedido.ESTADOS]

    if nuevo_estado in estados_validos:
        pedido.estado = nuevo_estado
        pedido.save(update_fields=["estado"])
        messages.success(request, f"Pedido #{pedido.id} cambiado a {pedido.get_estado_display()}.")
    else:
        messages.error(request, "Estado de pedido no válido.")
    return redirect(f"{reverse('panel_admin')}?tab=pedidos")


@login_required
@solo_administradores
@require_POST
def cambiar_estado_cita(request, id):
    cita = get_object_or_404(Cita, id=id)
    nuevo_estado = request.POST.get("estado", "")
    estados_validos = [codigo for codigo, _ in Cita.ESTADOS]

    if nuevo_estado in estados_validos:
        cita.estado = nuevo_estado
        cita.save(update_fields=["estado"])
        messages.success(request, f"Cita de {cita.mascota.nombre} cambiada a {cita.get_estado_display()}.")
    else:
        messages.error(request, "Estado de cita no válido.")
    return redirect(f"{reverse('panel_admin')}?tab=citas")


@login_required
@solo_administradores
@require_POST
def actualizar_stock(request, id):
    producto = get_object_or_404(Producto, id=id)
    nuevo_stock = request.POST.get("stock", "").strip()

    if nuevo_stock.isdigit():
        producto.stock = int(nuevo_stock)
        producto.save(update_fields=["stock"])
        messages.success(request, f"Inventario de «{producto.nombre}» actualizado a {producto.stock} unidad(es).")
    else:
        messages.error(request, "El stock debe ser un número entero mayor o igual a 0.")
    return redirect(f"{reverse('panel_admin')}?tab=inventario")
