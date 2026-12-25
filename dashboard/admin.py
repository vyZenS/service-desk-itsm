from django.contrib import admin
from .models import CatalogoServicios, Usuarios, Sla, Activos, Articulos, Cambios, Tickets, Chat

# Aquí le decimos al panel web que muestre tus tablas
admin.site.register(Usuarios)
admin.site.register(Sla)
admin.site.register(CatalogoServicios)
admin.site.register(Activos)
admin.site.register(Articulos)
admin.site.register(Cambios)
admin.site.register(Tickets)
admin.site.register(Chat)