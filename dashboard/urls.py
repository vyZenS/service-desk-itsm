from django.urls import path
from . import views 

urlpatterns = [
    path('', views.login_view, name='login'),
    path('dashboard/', views.home_inicio, name='home_inicio'),
    path('dashboard-usuario/', views.dash_usuarios, name='dash_usuarios'),
    path('dashboard_agente/', views.dash_agente, name='dash_agente'),
    path('crear-ticket/', views.crear_ticket, name='crear_ticket'),
    path('ticket-agente/<int:ticket_id>/', views.gestionar_ticket_agente, name='gestionar_ticket_agente'),
    path('gestionar-ticket/<int:ticket_id>/', views.gestionar_ticket_usuario, name='gestionar_ticket_usuario'),
    path('historial-chats/', views.historial_chats, name='historial_chats'),
    path('gestion-conocimiento/', views.gestion_conocimiento, name='gestion_conocimiento'),
    path('gestion-activos/', views.activos_agente, name='activos_agente'),
    path('activos-usuario/', views.activos_usuario, name='activos_usuario'),
    path('crear-activo/', views.crear_activo, name='crear_activo'),
    path('activos/editar/<int:id_activo>/', views.editar_activo, name='editar_activo'),
    path('activos/baja/<int:id_activo>/', views.dar_baja_activo, name='dar_baja_activo'),
    path('metricas/', views.metricas_agente, name='metricas_agente'),
    path('cerrar_sesion/', views.cerrar_sesion, name='cerrar_sesion'),
]