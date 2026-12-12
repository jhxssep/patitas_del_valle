from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from . import views

admin.site.site_header = "Patitas del Valle · Administración"
admin.site.site_title = "Patitas del Valle"
admin.site.index_title = "Panel de gestión"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.inicio, name="inicio"),
    path("panel/", views.panel_admin, name="panel_admin"),
    path("panel/pedido/<int:id>/estado/", views.cambiar_estado_pedido, name="cambiar_estado_pedido"),
    path("panel/cita/<int:id>/estado/", views.cambiar_estado_cita, name="cambiar_estado_cita"),
    path("panel/producto/<int:id>/stock/", views.actualizar_stock, name="actualizar_stock"),
    path("usuarios/", include("app_usuarios.urls")),
    path("catalogo/", include("app_catalogo.urls")),
    path("tienda/", include("app_pedidos.urls")),
    path("agenda/", include("app_agenda.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

from django.conf import settings
from django.urls import re_path
from django.views.static import serve

urlpatterns += [
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
