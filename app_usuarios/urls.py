from django.urls import path

from . import views

urlpatterns = [
    path("registro/", views.registro, name="registro"),
    path("registro/verificar/", views.verificar_correo, name="verificar_correo"),
    path("login/", views.iniciar_sesion, name="login"),
    path("logout/", views.cerrar_sesion, name="logout"),
    path("perfil/", views.perfil, name="perfil"),
    path("perfil/editar/", views.editar_perfil, name="editar_perfil"),
    path("mascotas/nueva/", views.nueva_mascota, name="nueva_mascota"),
    path("mascotas/<int:id>/eliminar/", views.eliminar_mascota, name="eliminar_mascota"),
]
