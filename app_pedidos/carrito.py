from decimal import Decimal

from app_catalogo.models import Producto, Servicio

CLAVE_SESION = "carrito"


def leer(request):
    return request.session.get(CLAVE_SESION, {})


def guardar(request, carrito):
    request.session[CLAVE_SESION] = carrito
    request.session.modified = True


def cantidad_de(request, producto_id):
    return leer(request).get(str(producto_id), 0)


def agregar(request, producto_id, cantidad=1):
    carrito = leer(request)
    clave = str(producto_id)
    carrito[clave] = carrito.get(clave, 0) + max(1, cantidad)
    guardar(request, carrito)


def fijar(request, producto_id, cantidad):
    carrito = leer(request)
    clave = str(producto_id)
    if cantidad <= 0:
        carrito.pop(clave, None)
    else:
        carrito[clave] = cantidad
    guardar(request, carrito)


def quitar(request, producto_id):
    fijar(request, producto_id, 0)


def agregar_servicio(request, servicio_id, cantidad=1):
    carrito = leer(request)
    clave = f"s_{servicio_id}"
    carrito[clave] = carrito.get(clave, 0) + max(1, cantidad)
    guardar(request, carrito)


def fijar_servicio(request, servicio_id, cantidad):
    carrito = leer(request)
    clave = f"s_{servicio_id}"
    if cantidad <= 0:
        carrito.pop(clave, None)
    else:
        carrito[clave] = cantidad
    guardar(request, carrito)


def quitar_servicio(request, servicio_id):
    fijar_servicio(request, servicio_id, 0)


def vaciar(request):
    guardar(request, {})


def cantidad_total(request):
    return sum(leer(request).values())


def detallar(request):
    carrito = leer(request)
    ids_productos = [int(clave) for clave in carrito if str(clave).isdigit()]
    ids_servicios = [
        int(clave[2:])
        for clave in carrito
        if str(clave).startswith("s_") and str(clave)[2:].isdigit()
    ]

    productos = Producto.objects.filter(id__in=ids_productos)
    servicios = Servicio.objects.filter(id__in=ids_servicios)

    items = []
    total = Decimal("0.00")

    for producto in productos:
        cantidad = int(carrito[str(producto.id)])
        precio = Decimal(str(producto.precio))
        subtotal = precio * cantidad
        items.append(
            {
                "tipo": "producto",
                "producto": producto,
                "servicio": None,
                "nombre": producto.nombre,
                "precio": precio,
                "cantidad": cantidad,
                "subtotal": subtotal,
            }
        )
        total += subtotal

    for servicio in servicios:
        cantidad = int(carrito[f"s_{servicio.id}"])
        precio = Decimal(str(servicio.precio))
        subtotal = precio * cantidad
        items.append(
            {
                "tipo": "servicio",
                "producto": None,
                "servicio": servicio,
                "nombre": servicio.nombre,
                "precio": precio,
                "cantidad": cantidad,
                "subtotal": subtotal,
            }
        )
        total += subtotal

    return items, total


def entero(valor, defecto=1):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return defecto
