from django.urls import path

from . import views

urlpatterns = [
    path("carrito/", views.ver_carrito, name="ver_carrito"),
    path("carrito/agregar/<int:id>/", views.agregar_al_carrito, name="agregar_al_carrito"),
    path("carrito/actualizar/<int:id>/", views.actualizar_carrito, name="actualizar_carrito"),
    path("carrito/quitar/<int:id>/", views.quitar_del_carrito, name="quitar_del_carrito"),
    path("carrito/servicio/agregar/<int:id>/", views.agregar_servicio_al_carrito, name="agregar_servicio_al_carrito"),
    path("carrito/servicios/agregar-todos/", views.agregar_todos_servicios, name="agregar_todos_servicios"),
    path("carrito/servicio/actualizar/<int:id>/", views.actualizar_servicio_carrito, name="actualizar_servicio_carrito"),
    path("carrito/servicio/quitar/<int:id>/", views.quitar_servicio_carrito, name="quitar_servicio_carrito"),
    path("carrito/vaciar/", views.vaciar_carrito, name="vaciar_carrito"),
    path("confirmar/", views.confirmar_pedido, name="confirmar_pedido"),
    path("mis-pedidos/", views.mis_pedidos, name="mis_pedidos"),
    path("pedido/<int:id>/", views.detalle_pedido, name="detalle_pedido"),
]
