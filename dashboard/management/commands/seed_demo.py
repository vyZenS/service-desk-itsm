from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone

from dashboard.models import (
    Activos,
    Articulos,
    CatalogoServicios,
    Chat,
    Sla,
    Tickets,
    Usuarios,
)


class Command(BaseCommand):
    help = "Populates the database with sanitized demo data (idempotent)."

    def handle(self, *args, **options):
        if Usuarios.objects.exists():
            self.stdout.write(self.style.WARNING("Demo data already exists; skipping seed."))
            return

        now = timezone.now()

        # 1. Demo users (non-real accounts for local testing only)
        agente = Usuarios.objects.create(
            nom_usuario="Alex",
            ape_usuario="Soporte",
            email_usuario="agente@demo.local",
            pass_usuario="demo1234",
            tipo_usuario="Agente",
        )
        funcionario = Usuarios.objects.create(
            nom_usuario="Camila",
            ape_usuario="Operaciones",
            email_usuario="usuario@demo.local",
            pass_usuario="demo1234",
            tipo_usuario="Funcionario",
        )
        academico = Usuarios.objects.create(
            nom_usuario="Diego",
            ape_usuario="Docente",
            email_usuario="academico@demo.local",
            pass_usuario="demo1234",
            tipo_usuario="Academico",
        )

        # 2. SLAs
        sla_critico = Sla.objects.create(nom_sla="Incidente Crítico", tiempo_sla=4)
        sla_alto = Sla.objects.create(nom_sla="Incidente Alto", tiempo_sla=8)
        sla_medio = Sla.objects.create(nom_sla="Requerimiento Estándar", tiempo_sla=24)
        sla_bajo = Sla.objects.create(nom_sla="Consulta General", tiempo_sla=48)

        # 3. Service Catalog
        srv_red = CatalogoServicios.objects.create(
            categoria="Redes",
            subcategoria="Conectividad",
            detalle_servicio="Caída de red / acceso VPN",
            tipo_ticket="Incidente",
            id_sla=sla_critico,
        )
        srv_hw = CatalogoServicios.objects.create(
            categoria="Hardware",
            subcategoria="Equipos",
            detalle_servicio="Falla en notebook o estación de trabajo",
            tipo_ticket="Incidente",
            id_sla=sla_alto,
        )
        srv_sw = CatalogoServicios.objects.create(
            categoria="Software",
            subcategoria="Licencias",
            detalle_servicio="Instalación o actualización de software",
            tipo_ticket="Requerimiento",
            id_sla=sla_medio,
        )
        srv_correo = CatalogoServicios.objects.create(
            categoria="Software",
            subcategoria="Accesos",
            detalle_servicio="Restablecimiento de cuenta institucional",
            tipo_ticket="Requerimiento",
            id_sla=sla_bajo,
        )

        # 4. IT Assets
        activo_1 = Activos.objects.create(
            serial_activo="DEMO-NB-001",
            marca_activo="Lenovo",
            modelo_activo="ThinkPad T14",
            cate_activo="Hardware",
            subcate_activo="Notebook",
            fec_compra=date(2024, 3, 15),
            estado_activo="Operativo",
            desc_activo="Equipo asignado a área de operaciones.",
            id_usuario_resp=funcionario,
        )
        activo_2 = Activos.objects.create(
            serial_activo="DEMO-NB-002",
            marca_activo="Dell",
            modelo_activo="Latitude 5430",
            cate_activo="Hardware",
            subcate_activo="Notebook",
            fec_compra=date(2023, 8, 10),
            estado_activo="En Mantención",
            desc_activo="Revisión preventiva de batería y ventilación.",
            id_usuario_resp=academico,
        )
        Activos.objects.create(
            serial_activo="DEMO-PR-003",
            marca_activo="HP",
            modelo_activo="LaserJet Pro",
            cate_activo="Hardware",
            subcate_activo="Impresora",
            fec_compra=date(2019, 5, 20),
            estado_activo="Obsoleto",
            desc_activo="Dado de baja por fin de vida útil.",
            id_usuario_resp=None,
        )

        # 5. Knowledge Base Articles
        art_vpn = Articulos.objects.create(
            titulo_articulo="Cómo restablecer la conexión VPN institucional",
            conten_articulo=(
                "1. Verifique su conexión a internet local.\n"
                "2. Cierre y vuelva a abrir el cliente VPN.\n"
                "3. Si persiste el error de autenticación, cree un ticket indicando el código mostrado."
            ),
            cate_articulo="Redes",
            subcate_articulo="Conectividad",
            fecha_articulo=date.today(),
            id_tecnico_creador=agente,
            estado_articulo="Publicado",
            id_servicio=srv_red,
        )
        Articulos.objects.create(
            titulo_articulo="Solicitud de licencias y software autorizado",
            conten_articulo=(
                "Para solicitar software corporativo seleccione la categoría Software > Licencias "
                "e indique el número de serie de su equipo asignado."
            ),
            cate_articulo="Software",
            subcate_articulo="Licencias",
            fecha_articulo=date.today(),
            id_tecnico_creador=agente,
            estado_articulo="Publicado",
            id_servicio=srv_sw,
        )

        # 6. Tickets across statuses and priorities
        t1 = Tickets.objects.create(
            tipo_ticket="Incidente",
            titulo_ticket="Sin acceso a VPN desde red remota",
            desc_ticket="Al conectar el cliente VPN aparece error de tiempo de espera agotado.",
            fe_ini_ticket=now - timedelta(hours=2),
            fe_lim_ticket=now + timedelta(hours=2),
            estado_ticket="En Proceso",
            prioridad="Urgente",
            id_usuario=funcionario,
            id_agente=agente,
            id_articulo=art_vpn,
            id_activo=activo_1,
            id_servicio=srv_red,
            id_sla=sla_critico,
        )
        Tickets.objects.create(
            tipo_ticket="Incidente",
            titulo_ticket="Sobrecalentamiento en notebook durante clases",
            desc_ticket="El ventilador suena fuerte y el equipo se apaga tras 40 minutos.",
            fe_ini_ticket=now - timedelta(hours=10),
            fe_lim_ticket=now - timedelta(hours=2),
            estado_ticket="En Proceso",
            prioridad="Alta",
            id_usuario=academico,
            id_agente=agente,
            id_activo=activo_2,
            id_servicio=srv_hw,
            id_sla=sla_alto,
        )
        Tickets.objects.create(
            tipo_ticket="Requerimiento",
            titulo_ticket="Instalación de herramienta de análisis estadístico",
            desc_ticket="Se requiere instalación en equipo de escritorio para proyecto semestral.",
            fe_ini_ticket=now - timedelta(hours=5),
            fe_lim_ticket=now + timedelta(hours=19),
            estado_ticket="Abierto",
            prioridad="Media",
            id_usuario=funcionario,
            id_agente=None,
            id_activo=activo_1,
            id_servicio=srv_sw,
            id_sla=sla_medio,
        )
        Tickets.objects.create(
            tipo_ticket="Requerimiento",
            titulo_ticket="Actualización de permisos de correo institucional",
            desc_ticket="Acceso habilitado y validado correctamente por el usuario.",
            fe_ini_ticket=now - timedelta(days=3),
            fe_fin_ticket=now - timedelta(days=2),
            fe_lim_ticket=now - timedelta(days=1),
            estado_ticket="Resuelto",
            prioridad="Baja",
            id_usuario=funcionario,
            id_agente=agente,
            id_servicio=srv_correo,
            id_sla=sla_bajo,
            cump_sla=1,
        )

        # 7. Sample Chat Messages
        Chat.objects.create(
            texto="Hola, estoy sin acceso a la VPN desde esta mañana.",
            ticket=t1,
            autor=funcionario,
        )
        Chat.objects.create(
            texto="Hola Camila, ya revisé tu perfil y reinicié la sesión VPN. ¿Puedes probar nuevamente?",
            ticket=t1,
            autor=agente,
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Demo data seeded successfully (agente@demo.local / usuario@demo.local — pass: demo1234)."
            )
        )
