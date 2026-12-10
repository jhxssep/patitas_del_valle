from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from app_usuarios.permisos import solo_administradores

from .datos_ejemplo import cargar_datos
from .models import Categoria, Producto, Servicio


def lista_productos(request):
    productos = Producto.objects.filter(disponible=True).select_related("categoria")
    categorias = Categoria.objects.all()

    categoria_id = request.GET.get("categoria", "")
    busqueda = request.GET.get("q", "").strip()
    economicos = request.GET.get("economicos") == "1"

    if categoria_id.isdigit():
        productos = productos.filter(categoria_id=int(categoria_id))
    if busqueda:
        productos = productos.filter(nombre__icontains=busqueda)
    if economicos:
        productos = productos.filter(precio__lt=50000)

    contexto = {
        "productos": productos,
        "categorias": categorias,
        "categoria_id": categoria_id,
        "busqueda": busqueda,
        "economicos": economicos,
    }
    return render(request, "app_catalogo/productos.html", contexto)


def detalle_producto(request, id):
    producto = get_object_or_404(Producto, id=id, disponible=True)
    return render(request, "app_catalogo/producto_detalle.html", {"producto": producto})


def lista_servicios(request):
    servicios = Servicio.objects.filter(activo=True)
    return render(request, "app_catalogo/servicios.html", {"servicios": servicios})


@login_required
@solo_administradores
def inicializar(request):
    cargar_datos()
    messages.success(request, "Datos de ejemplo cargados y roles creados correctamente.")
    return redirect("lista_productos")
