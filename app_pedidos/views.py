from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from app_catalogo.models import Producto, Servicio
from app_usuarios.models import Perfil
from app_usuarios.permisos import es_administrador

from . import carrito
from .models import DetallePedido, Pedido
from .validaciones import validar_pedido


def ver_carrito(request):
    items, total = carrito.detallar(request)
    return render(request, "app_pedidos/carrito.html", {"items": items, "total": total})


@require_POST
def agregar_al_carrito(request, id):
    producto = get_object_or_404(Producto, id=id, disponible=True)
    cantidad = max(1, carrito.entero(request.POST.get("cantidad"), 1))
    ya_en_carrito = carrito.cantidad_de(request, producto.id)

    if ya_en_carrito + cantidad > producto.stock:
        disponibles = max(0, producto.stock - ya_en_carrito)
        messages.error(
            request,
            f"No hay suficiente inventario de «{producto.nombre}». Puede agregar hasta {disponibles} unidad(es) más.",
        )
        return redirect("detalle_producto", id=producto.id)

    carrito.agregar(request, producto.id, cantidad)
    messages.success(request, f"«{producto.nombre}» se agregó al carrito.")
    return redirect("ver_carrito")


@require_POST
def actualizar_carrito(request, id):
    producto = get_object_or_404(Producto, id=id)
    cantidad = carrito.entero(request.POST.get("cantidad"), 1)

    if cantidad > producto.stock:
        messages.error(request, f"Solo hay {producto.stock} unidad(es) de «{producto.nombre}».")
    else:
        carrito.fijar(request, producto.id, cantidad)
        messages.info(request, "Carrito actualizado.")
    return redirect("ver_carrito")


@require_POST
def quitar_del_carrito(request, id):
    carrito.quitar(request, id)
    messages.info(request, "Producto retirado del carrito.")
    return redirect("ver_carrito")


@require_POST
def agregar_servicio_al_carrito(request, id):
    servicio = get_object_or_404(Servicio, id=id, activo=True)
    cantidad = max(1, carrito.entero(request.POST.get("cantidad"), 1))
    carrito.agregar_servicio(request, servicio.id, cantidad)
    messages.success(request, f"El servicio «{servicio.nombre}» se agregó al carrito.")
    return redirect("ver_carrito")


@require_POST
def agregar_todos_servicios(request):
    servicios = Servicio.objects.filter(activo=True)
    if not servicios.exists():
        messages.warning(request, "No hay servicios activos para agregar.")
        return redirect("lista_servicios")
    for servicio in servicios:
        carrito.agregar_servicio(request, servicio.id, 1)
    messages.success(request, f"Se agregaron {servicios.count()} servicio(s) al carrito.")
    return redirect("ver_carrito")


@require_POST
def actualizar_servicio_carrito(request, id):
    get_object_or_404(Servicio, id=id)
    cantidad = carrito.entero(request.POST.get("cantidad"), 1)
    carrito.fijar_servicio(request, id, cantidad)
    messages.info(request, "Carrito actualizado.")
    return redirect("ver_carrito")


@require_POST
def quitar_servicio_carrito(request, id):
    carrito.quitar_servicio(request, id)
    messages.info(request, "Servicio retirado del carrito.")
    return redirect("ver_carrito")


@require_POST
def vaciar_carrito(request):
    carrito.vaciar(request)
    messages.info(request, "Su carrito quedó vacío.")
    return redirect("ver_carrito")


@login_required
def confirmar_pedido(request):
    items, total = carrito.detallar(request)
    if not items:
        messages.warning(request, "Su carrito está vacío. Agregue productos o servicios antes de confirmar.")
        return redirect("lista_productos")

    perfil = Perfil.objects.filter(usuario=request.user).first()
    datos = {
        "direccion_entrega": perfil.direccion if perfil else "",
        "metodo_pago": "CONTRAENTREGA",
        "notas": "",
    }
    errores = []

    if request.method == "POST":
        datos = {
            "direccion_entrega": request.POST.get("direccion_entrega", "").strip(),
            "metodo_pago": request.POST.get("metodo_pago", ""),
            "notas": request.POST.get("notas", "").strip(),
        }
        errores = validar_pedido(datos, items)

        if not errores:
            with transaction.atomic():
                pedido = Pedido.objects.create(
                    cliente=request.user,
                    direccion_entrega=datos["direccion_entrega"],
                    metodo_pago=datos["metodo_pago"],
                    notas=datos["notas"],
                    total=total,
                )
                for item in items:
                    producto = item["producto"]
                    servicio = item["servicio"]
                    DetallePedido.objects.create(
                        pedido=pedido,
                        producto=producto,
                        servicio=servicio,
                        nombre_producto=item["nombre"],
                        precio_unitario=item["precio"],
                        cantidad=item["cantidad"],
                    )
                    if producto is not None:
                        producto.stock -= item["cantidad"]
                        producto.save(update_fields=["stock"])

            carrito.vaciar(request)
            messages.success(request, f"¡Gracias por su compra! Su pedido #{pedido.id} fue registrado.")
            return redirect("detalle_pedido", id=pedido.id)

    contexto = {
        "items": items,
        "total": total,
        "datos": datos,
        "errores": errores,
        "metodos_pago": Pedido.METODOS_PAGO,
    }
    return render(request, "app_pedidos/confirmar.html", contexto)


@login_required
def mis_pedidos(request):
    pedidos = Pedido.objects.filter(cliente=request.user)
    return render(request, "app_pedidos/mis_pedidos.html", {"pedidos": pedidos})


@login_required
def detalle_pedido(request, id):
    if es_administrador(request.user):
        pedido = get_object_or_404(Pedido, id=id)
    else:
        pedido = get_object_or_404(Pedido, id=id, cliente=request.user)
    return render(request, "app_pedidos/pedido_detalle.html", {"pedido": pedido})
