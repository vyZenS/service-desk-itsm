from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.db.models import Q, Count
from django.contrib import messages
from django.contrib.auth import logout
from django.utils import timezone 
from datetime import timedelta
from .models import *
import json
# Create your views here.

# Función para hacer login con el usuario y contraseña
def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        try:
            usuario = Usuarios.objects.get(email_usuario=email, pass_usuario=password)
            
            request.session['user_id'] = usuario.id_usuario
            request.session['tipo_usuario'] = usuario.tipo_usuario
            request.session['nom_usuario'] = f"{usuario.nom_usuario} {usuario.ape_usuario}"
            
            # Redirección unificada al dashboard inicial
            return redirect('home_inicio')
        
        except Usuarios.DoesNotExist:
            messages.error(request, 'Correo electrónico o contraseña incorrectos. Intente nuevamente.')
            return redirect('login')
            
    return render(request, 'dash/login.html')

# Función para mostrar el dashboard de inicio (home)
def home_inicio(request):
    if 'user_id' not in request.session:
        return redirect('login')
    
    tipo_usuario = request.session.get('tipo_usuario')
    usuario_id = request.session.get('user_id')
    usuario_actual = Usuarios.objects.get(id_usuario=usuario_id)
    
    contexto = {}
    
    if tipo_usuario == 'Agente':
        contexto['agente_actual'] = usuario_actual
        
        # Base de consulta para los tickets activos de este agente
        mis_activos_qs = Tickets.objects.filter(estado_ticket='En Proceso', id_agente=usuario_actual)
        
        # 1. KPIs rápidos
        contexto['mis_abiertos'] = mis_activos_qs.count()
        contexto['sin_asignar'] = Tickets.objects.filter(estado_ticket='Abierto', id_agente__isnull=True).count()
        contexto['mis_resueltos'] = Tickets.objects.filter(estado_ticket__in=['Resuelto', 'Cerrado'], id_agente=usuario_actual).count()
        
        # 2. Datos para el Gráfico de Prioridades
        contexto['prio_urgente'] = mis_activos_qs.filter(prioridad='Urgente').count()
        contexto['prio_alta'] = mis_activos_qs.filter(prioridad='Alta').count()
        contexto['prio_media'] = mis_activos_qs.filter(prioridad='Media').count()
        contexto['prio_baja'] = mis_activos_qs.filter(prioridad='Baja').count()
        
        # 3. Datos para el Gráfico de SLA (Vencidos vs A tiempo)
        ahora = timezone.now()
        contexto['sla_atrasado'] = mis_activos_qs.filter(fe_lim_ticket__lt=ahora).count()
        contexto['sla_ok'] = mis_activos_qs.filter(fe_lim_ticket__gte=ahora).count()
        
        return render(request, 'dash/home_agente.html', contexto)
        
    else:
        contexto['usuario_actual'] = usuario_actual
        
        # KPIs rápidos para el inicio del Usuario
        contexto['mis_activos'] = Tickets.objects.filter(estado_ticket__in=['Abierto', 'En Proceso'], id_usuario=usuario_actual).count()
        contexto['mis_historial'] = Tickets.objects.filter(estado_ticket__in=['Resuelto', 'Cerrado'], id_usuario=usuario_actual).count()
        
        return render(request, 'dash/home_usuario.html', contexto)
    
# Vista de los usuarios (Funcionarios, profesores, etc)
def dash_usuarios(request):
    if 'user_id' not in request.session:
        return redirect('login')
    
    usuario_actual = Usuarios.objects.get(id_usuario=request.session['user_id'])
    
    # 1. Contadores dinámicos para los filtros
    kpi_activos = Tickets.objects.filter(
        estado_ticket__in=['Abierto', 'En Proceso'], id_usuario=usuario_actual).count()
    
    kpi_resueltos = Tickets.objects.filter(
        estado_ticket__in=['Resuelto', 'Cerrado'], id_usuario=usuario_actual).count()
    
    filtro = request.GET.get('filtro', 'activos')
    q = request.GET.get('q', '').strip()
    
    # 2. Lógica de filtros para mostrar los tickets según el estado
    if filtro == 'activos':
        tickets = Tickets.objects.filter(estado_ticket__in=['Abierto', 'En Proceso'], id_usuario=usuario_actual).order_by('-fe_ini_ticket')
    elif filtro == 'resueltos':
        tickets = Tickets.objects.filter(
            estado_ticket__in=['Resuelto', 'Cerrado'], id_usuario=usuario_actual).order_by('-fe_ini_ticket')
    else:
        tickets = Tickets.objects.filter(estado_ticket='Abierto', id_usuario=usuario_actual).order_by('-fe_ini_ticket')
        
    # Búsqueda por texto
    if q:
        tickets = tickets.filter(Q(id_ticket__icontains=q) | Q(titulo_ticket__icontains=q))
        
    tickets = tickets.order_by('-fe_ini_ticket')
    
    servicios_qs = CatalogoServicios.objects.values('id_servicio', 'categoria', 'subcategoria', 'detalle_servicio', 'tipo_ticket')
    catalogo_json = json.dumps(list(servicios_qs))
    mis_activos = Activos.objects.filter(id_usuario_resp=usuario_actual)
    
    return render(request, 'dash/dash_usuarios.html', {
        'catalogo_json': catalogo_json,
        'mis_activos': mis_activos,
        'usuario_actual': usuario_actual,
        'kpi_activos': kpi_activos,
        'kpi_resueltos': kpi_resueltos,
        'filtro_actual': filtro,
        'q': q,
        'tickets': tickets
    })

# Vista del agente de soporte
def dash_agente(request):
    if request.session.get('tipo_usuario') != 'Agente':
        return redirect('login')
    
    agente_actual = Usuarios.objects.get(id_usuario=request.session['user_id'])

    # 1. Contadores dinámicos para los filtros
    kpi_asignados = Tickets.objects.filter(estado_ticket='En Proceso', id_agente=agente_actual).count()
    kpi_resueltos = Tickets.objects.filter(
        estado_ticket__in=['Resuelto', 'Cerrado'], id_agente=agente_actual).count()
    kpi_sin_asignar = Tickets.objects.filter(id_agente__isnull=True, estado_ticket='Abierto').count()
    kpi_global = Tickets.objects.all().count()
    
    # 2. Filtros de tarjetas
    filtro = request.GET.get('filtro', 'asignados')
    q = request.GET.get('q', '').strip()
    

    if filtro == 'asignados':
        tickets = Tickets.objects.filter(estado_ticket='En Proceso', id_agente=agente_actual).order_by('-fe_ini_ticket')
    elif filtro == 'resueltos':
        tickets = Tickets.objects.filter(
            estado_ticket__in=['Resuelto', 'Cerrado'], id_agente=agente_actual).order_by('-fe_ini_ticket')
    elif filtro == 'sin_asignar':
        tickets = Tickets.objects.filter(id_agente__isnull=True).order_by('-fe_ini_ticket')
    elif filtro == 'global':
        tickets = Tickets.objects.all().order_by('-fe_ini_ticket')
        
    else:
        # Fallback de seguridad: solo los asignados al agente
        tickets = Tickets.objects.filter(estado_ticket='Abierto', id_agente__isnull=True).order_by('-fe_ini_ticket')
        
    if q:
        tickets = tickets.filter(Q(id_ticket__icontains=q) | Q(titulo_ticket__icontains=q))
        
    tickets = tickets.order_by('-fe_ini_ticket')
    
    return render(request, 'dash/dash_agente.html', {
        'tickets': tickets,
        'agente_actual': agente_actual,
        'kpi_asignados': kpi_asignados,
        'kpi_resueltos': kpi_resueltos,
        'kpi_sin_asignar': kpi_sin_asignar,
        'kpi_global': kpi_global,
        'filtro_actual': filtro,
        'q': q
    })

# Métricas de tickets para el agente
def metricas_agente(request):
    if request.session.get('tipo_usuario') != 'Agente':
        return redirect('login')
        
    agente_id = request.session.get('user_id')
    agente_actual = Usuarios.objects.get(id_usuario=agente_id)
    
    # 1. Captura de parámetros del filtro (GET)
    periodo = request.GET.get('periodo', '30') 
    alcance = request.GET.get('alcance', 'mis_tickets') 
    categoria_filtro = request.GET.get('categoria', 'todas')

    # 2. QuerySet Base Dinámico (Alcance)
    if alcance == 'global':
        tickets_base = Tickets.objects.all()
    else:
        tickets_base = Tickets.objects.filter(id_agente__id_usuario=agente_id)

    # 3. Aplicar Filtro de Tiempo
    ahora = timezone.now()
    if periodo == 'hoy':
        tickets_base = tickets_base.filter(fe_ini_ticket__date=ahora.date())
    elif periodo == '7':
        tickets_base = tickets_base.filter(fe_ini_ticket__gte=ahora - timedelta(days=7))
    elif periodo == '30':
        tickets_base = tickets_base.filter(fe_ini_ticket__gte=ahora - timedelta(days=30))

    # 4. Aplicar Filtro de Categoría
    if categoria_filtro != 'todas':
        tickets_base = tickets_base.filter(id_servicio__categoria=categoria_filtro)

    # 5. Cálculos para los KPIs
    kpis = {
        'Total': tickets_base.count(),
        'Abiertos': tickets_base.filter(estado_ticket='Abierto').count(),
        'En Proceso': tickets_base.filter(estado_ticket='En Proceso').count(),
        'Resueltos': tickets_base.filter(estado_ticket__in=['Resuelto', 'Cerrado']).count(),
    }

    # 6. Cálculos para Gráficos
    prioridades = tickets_base.values('prioridad').annotate(total=Count('prioridad'))
    prio_labels = [p['prioridad'] for p in prioridades]
    prio_values = [p['total'] for p in prioridades]

    categorias = tickets_base.values('id_servicio__categoria').annotate(total=Count('id_servicio__categoria'))
    cat_labels = [c['id_servicio__categoria'] for c in categorias]
    cat_values = [c['total'] for c in categorias]

    sla_ok = tickets_base.filter(cump_sla=1).count()
    sla_fail = tickets_base.filter(cump_sla=0).count()

    # 7. Obtener todas las categorías para poblar el select del filtro
    categorias_disponibles = CatalogoServicios.objects.values_list('categoria', flat=True).distinct()

    contexto = {
        'agente_actual': agente_actual,
        'kpis': kpis,
        'categorias_disponibles': categorias_disponibles,
        'periodo_actual': periodo,
        'alcance_actual': alcance,
        'cat_actual': categoria_filtro,
        'prio_labels': json.dumps(prio_labels),
        'prio_values': json.dumps(prio_values),
        'cat_labels': json.dumps(cat_labels),
        'cat_values': json.dumps(cat_values),
        'sla_data': json.dumps([sla_fail, sla_ok])
    }
    return render(request, 'dash/metricas_agente.html', contexto)

# Función para crear el ticket
def crear_ticket(request):
    if 'user_id' not in request.session:
        return redirect('login')

    usuario_actual = Usuarios.objects.get(id_usuario=request.session['user_id'])

    if request.method == 'POST':
        # Capturamos los textos
        titulo = request.POST.get('titulo')
        descripcion = request.POST.get('descripcion')
        servicio_id = request.POST.get('servicio')
        
        servicio_elegido = CatalogoServicios.objects.get(id_servicio=servicio_id)
        horas_sla = servicio_elegido.id_sla.tiempo_sla
        fecha_limite = timezone.now() + timedelta(hours=horas_sla)
        
        # 1. Identificar el tipo base
        tipo_ticket = servicio_elegido.tipo_ticket  # 'Incidente' o 'Requerimiento'
        titulo_lower = titulo.lower()
        desc_lower = descripcion.lower()
        
        palabras_urgentes = ['caido', 'caida', 'bloqueado', 'error grave', 'sap', 'servidor', 'no enciende']
        palabras_altas = ['no puedo trabajar', 'urgente', 'falla', 'red', 'impresora']
        
        if tipo_ticket == 'Requerimiento':
            prioridad_calculada= 'Baja'
        else:
            if any(p in titulo_lower or p in desc_lower for p in palabras_urgentes):
                prioridad_calculada = 'Urgente'
            elif any(p in titulo_lower or p in desc_lower for p in palabras_altas):
                prioridad_calculada = 'Alta'
            else:
                prioridad_calculada = 'Media'
        
        nuevo_ticket = Tickets(
            titulo_ticket = titulo,
            desc_ticket = descripcion,
            id_usuario = usuario_actual,             
            id_servicio = servicio_elegido,         
            tipo_ticket = servicio_elegido.tipo_ticket, 
            id_sla = servicio_elegido.id_sla,        
            fe_ini_ticket = timezone.now(),          
            fe_lim_ticket = fecha_limite,            
            estado_ticket = 'Abierto',
            prioridad=prioridad_calculada
        )
        
        activo_id = request.POST.get('activo')
        if activo_id:
            nuevo_ticket.id_activo = Activos.objects.get(id_activo=activo_id)
            
        nuevo_ticket.save()
        messages.success(request, 'Ticket creado exitosamente. Un agente lo revisará pronto.')
        
        # 1. Buscar artículos relacionados con el servicio del ticket recién creado
        articulos_relacionados = Articulos.objects.filter(id_servicio=nuevo_ticket.id_servicio, estado_articulo='Publicado')
        
        if articulos_relacionados.exists():
            texto_automatizado = "Hemos encontrado información que podría ayudarte:<br><br>"
            for articulo in articulos_relacionados:
                link_final = f"{reverse('gestion_conocimiento')}?leer_articulo={articulo.id_articulo}"
                texto_automatizado += f"- <a href='{link_final}' class='text-white fw-bold text-decoration-underline'>{articulo.titulo_articulo}</a><br>"
        
            Chat.objects.create(
                ticket=nuevo_ticket,
                autor=usuario_actual,
                texto="🤖 <em>Mensaje automático del Sistema:</em><br><br>" + texto_automatizado,
                fecha_envio=timezone.now()
            )
            
        return redirect('dash_usuarios')

    servicios_qs = CatalogoServicios.objects.values(
    'id_servicio', 
    'categoria',
    'subcategoria',  
    'detalle_servicio', 
    'tipo_ticket'
    )
    
    catalogo_json = json.dumps(list(servicios_qs))
    mis_activos = Activos.objects.filter(id_usuario_resp=usuario_actual)
    
    return render(request, 'dash/crear_ticket.html', {
        'catalogo_json': catalogo_json,
        'mis_activos': mis_activos
    })

# Función gestion de tickets de agentes de soporte  
def gestionar_ticket_agente(request, ticket_id):
    if request.session.get('tipo_usuario') != 'Agente':
        return redirect('login')
    
    ticket = get_object_or_404(Tickets, id_ticket=ticket_id)
    agente_actual = Usuarios.objects.get(id_usuario=request.session['user_id'])
    
    # Traer el historial del chat del ticket seleccionado
    mensajes = Chat.objects.filter(ticket=ticket).order_by('fecha_envio')
    
    # Manejo de formulario
    if request.method == 'POST':
        # VALIDACIÓN: Solo bloquea si se intenta modificar algo
        if ticket.estado_ticket == 'Cerrado':
            messages.error(request, "Este ticket ya está cerrado y no permite modificaciones.")
            return redirect('gestionar_ticket_agente', ticket_id=ticket.id_ticket)
            
        accion = request.POST.get('accion')
        
        if accion == 'tomar_ticket':
            ticket.id_agente = agente_actual
            ticket.estado_ticket = 'En Proceso'
            ticket.save()
            messages.success(request, f'Te has asignado el ticket #{ticket.id_ticket} exitosamente.')
            return redirect('gestionar_ticket_agente', ticket_id=ticket.id_ticket)
        
        elif accion == 'enviar_mensaje':
            texto_mensaje = request.POST.get('mensaje')
            archivo_subido = request.FILES.get('archivo')
            
            if texto_mensaje or archivo_subido:
                Chat.objects.create(
                    ticket=ticket, 
                    autor=agente_actual, 
                    texto=texto_mensaje if texto_mensaje else "",
                    archivo_adjunto=archivo_subido
                )
            return redirect('gestionar_ticket_agente', ticket_id=ticket.id_ticket)
        
        elif accion == 'cambiar_estado':
            nuevo_estado = request.POST.get('nuevo_estado')
            if nuevo_estado:
                # Lógica de reabrir ticket
                if nuevo_estado in ['Abierto', 'En Proceso'] and ticket.estado_ticket in ['Resuelto', 'Cerrado']:
                    if ticket.id_agente and ticket.estado_ticket == 'Abierto':
                        ticket.estado_ticket = 'En Proceso'
                    else:
                        ticket.estado_ticket = 'Abierto'
                        
                    ticket.fe_fin_ticket = None
                    ticket.cump_sla = None
                    messages.warning(request, f'Ticket #{ticket.id_ticket} reabierto. El reloj del SLA vuelve a correr.')
                    
                # Lógica de resolución/cierre y cálculo de SLA
                elif nuevo_estado in ['Resuelto', 'Cerrado']:
                    if not ticket.fe_fin_ticket:
                        ticket.fe_fin_ticket = timezone.now()

                    if ticket.fe_lim_ticket:
                        ticket.cump_sla = 1 if ticket.fe_fin_ticket <= ticket.fe_lim_ticket else 0
                    else:
                        ticket.cump_sla = None
                    
                if nuevo_estado == 'Resuelto':
                    messages.success(request, f'Ticket #{ticket.id_ticket} marcado como Resuelto. Esperando confirmación.')
                else:
                    messages.success(request, f'Ticket #{ticket.id_ticket} cerrado definitivamente.')
                
                ticket.estado_ticket = nuevo_estado
                ticket.save()
                return redirect('gestionar_ticket_agente', ticket_id=ticket.id_ticket)
    
    # Consultas para el panel de Gestión de Conocimiento
    lista_articulos = Articulos.objects.filter(id_servicio=ticket.id_servicio, estado_articulo='Publicado')
    
    tickets_resueltos = Tickets.objects.filter(
        id_servicio=ticket.id_servicio, 
        estado_ticket__in=['Resuelto', 'Cerrado']
    ).exclude(id_ticket=ticket.id_ticket)[:5] 

    return render(request, 'dash/gestionar_ticket_agente.html', {
        'ticket': ticket,
        'mensajes': mensajes,
        'agente_actual': agente_actual,
        'lista_articulos': lista_articulos,        
        'tickets_resueltos': tickets_resueltos    
    })

# Función gestión del ticket usuarios (Funcionarios, profesores, etc)
def gestionar_ticket_usuario(request, ticket_id):
    if 'user_id' not in request.session:
        return redirect('login')
    
    ticket = get_object_or_404(Tickets, id_ticket=ticket_id, id_usuario__id_usuario=request.session['user_id'])
    usuario_actual = Usuarios.objects.get(id_usuario=request.session['user_id'])
    
    # Traer el historial del chat del ticket seleccionado
    mensajes = Chat.objects.filter(ticket=ticket).order_by('fecha_envio')
    
    if request.method == 'POST':
        texto_mensaje = request.POST.get('mensaje')
        archivo_subido = request.FILES.get('archivo')
        accion = request.POST.get('accion')
        
        # Si se trae un mensaje, se guarda
        if texto_mensaje or archivo_subido:
            Chat.objects.create (
                ticket=ticket,
                autor=usuario_actual,
                texto=texto_mensaje if texto_mensaje else "",
                archivo_adjunto=archivo_subido
            )
            return redirect('gestionar_ticket_usuario', ticket_id=ticket.id_ticket)
        
        if accion == 'confirmar':
            ticket.estado_ticket = 'Cerrado'
            messages.success(request, f'Ticket #{ticket.id_ticket} confirmado como y marcado como Cerrado. Gracias por su feedback.')
        elif accion == 'rechazar':
            ticket.estado_ticket = 'En Proceso'
            ticket.cump_sla = None
            messages.warning(request, f'Ticket #{ticket.id_ticket} reabierto. El agente lo revisará nuevamente.')
        
        ticket.save()
        return redirect('dash_usuarios')
    
    return render(request, 'dash/gestionar_ticket_usuario.html', {
        'ticket': ticket,
        'mensajes':mensajes,
        'usuario_actual': usuario_actual
    })
    
def historial_chats(request):
    if 'user_id' not in request.session:
        return redirect('login')
    
    tipo_usuario = request.session.get('tipo_usuario')
    usuario_id = request.session.get('user_id') 
    
    contexto = {}
    
    usuario_logeado = Usuarios.objects.get(id_usuario=usuario_id)
    
    filtro = request.GET.get('filtro', 'activos')
    contexto['filtro_actual'] = filtro
    
    # Mostrar los tickets según el usuario logueado
    if tipo_usuario == 'Agente':
        contexto['agente_actual'] = usuario_logeado
        # Al agente se le muestran sus tickets asignados
        tickets_b = Tickets.objects.filter(id_agente_id=usuario_logeado).order_by('-fe_ini_ticket')
    else:
        contexto['usuario_actual'] = usuario_logeado
        # Al usuario se le muestran sus tickets creados
        tickets_b = Tickets.objects.filter(id_usuario_id=usuario_logeado).order_by('-fe_ini_ticket')
        
        
    # Filtrar según el estado del ticket
    if filtro == 'activos':
        tickets = tickets_b.filter(estado_ticket__in=['Abierto', 'En Proceso'])
    elif filtro == 'cerrados':
        tickets = tickets_b.filter(estado_ticket__in=['Cerrado'])
    elif filtro == 'todos':
        tickets = tickets_b
    else:
        tickets = tickets_b.filter(estado_ticket__in=['Abierto', 'En Proceso'])
    
    for t in tickets:
        ultimo_msg = Chat.objects.filter(ticket_id=t).order_by('-fecha_envio').first()
        t.ultimo_mensaje = ultimo_msg
    
    contexto['tickets'] = tickets
        
    return render(request, 'dash/historial_chats.html', contexto)
    
    
def gestion_conocimiento(request):
    if 'user_id' not in request.session:
        return redirect('login')
        
    usuario_id = request.session.get('user_id')
    tipo_usuario = request.session.get('tipo_usuario')
    
    contexto = {}
    usuario_logeado = Usuarios.objects.get(id_usuario=usuario_id)
    
    # Mantener el perfil en el sidebar
    if tipo_usuario == 'Agente':
        contexto['agente_actual'] = usuario_logeado
    else:
        contexto['usuario_actual'] = usuario_logeado
    
    contexto['servicios_catalogo'] = CatalogoServicios.objects.all().order_by('categoria')

    # Si se envía el formulario del Modal para crear un artículo
    if request.method == 'POST':
        accion = request.POST.get('accion')
        
        if accion == 'crear_articulo' and tipo_usuario == 'Agente':
            estado_elegido = request.POST.get('estado_articulo', 'Borrador')
            servicio_asociado = CatalogoServicios.objects.get(id_servicio=request.POST.get('servicio_asociado'))
            
            Articulos.objects.create(
                titulo_articulo = request.POST.get('titulo'),
                conten_articulo = request.POST.get('contenido'),
                cate_articulo = servicio_asociado.categoria,
                subcate_articulo = request.POST.get('sistema_afectado'),
                fecha_articulo = timezone.now().date(),
                id_tecnico_creador = usuario_logeado,
                estado_articulo = estado_elegido,
                id_servicio = servicio_asociado
            )
            # ESTO IBA AQUÍ ADENTRO:
            messages.success(request, f'Artículo guardado exitosamente como {estado_elegido}.')
            return redirect('gestion_conocimiento')
            
        elif accion == 'cambiar_estado' and tipo_usuario == 'Agente':
            id_art = request.POST.get('id_articulo')
            nuevo_estado = request.POST.get('nuevo_estado')
            
            articulo_obj = Articulos.objects.get(id_articulo=id_art)
            articulo_obj.estado_articulo = nuevo_estado
            articulo_obj.save()
            
            messages.success(request, f'El artículo ahora está {nuevo_estado}.')
            return redirect('gestion_conocimiento')

        # NUEVO BLOQUE: Eliminar artículo
        elif accion == 'eliminar_articulo' and tipo_usuario == 'Agente':
            id_art = request.POST.get('id_articulo')
            articulo_obj = Articulos.objects.get(id_articulo=id_art)
            articulo_obj.delete()
            
            messages.success(request, 'El artículo fue eliminado permanentemente.')
            return redirect('gestion_conocimiento')
    
    if tipo_usuario == 'Agente':
        # Traer todos los artículos para mostrarlos en las tarjetas
        articulos = Articulos.objects.all().order_by('-fecha_articulo')
    else:
        articulos = Articulos.objects.filter(estado_articulo='Publicado').order_by('-fecha_articulo')
    
    contexto['articulos'] = articulos
    return render(request, 'dash/gestion_conocimiento.html', contexto)

def activos_usuario(request):
    if 'user_id' not in request.session:
        return redirect('login')
    
    usuario_id = request.session.get('user_id')
    usuario_actual = Usuarios.objects.get(id_usuario=usuario_id)
    
    # 1. Atrapamos el filtro de la URL (por defecto 'operativos')
    estado_filtro = request.GET.get('estado', 'operativos')
    
    # Consulta base
    mis_activos = Activos.objects.filter(id_usuario_resp=usuario_actual).order_by('-fec_compra')
    
    # 2. Aplicamos la lógica de filtrado
    if estado_filtro == 'operativos':
        # Excluye los obsoletos para dejar solo Operativos o En Mantención
        mis_activos = mis_activos.exclude(estado_activo='Obsoleto')
    elif estado_filtro == 'obsoletos':
        mis_activos = mis_activos.filter(estado_activo='Obsoleto')
    # Si es 'todos', pasa la consulta base sin filtrar

    return render(request, 'dash/activos_usuario.html', {
        'usuario_actual': usuario_actual,
        'mis_activos': mis_activos,
        'estado_filtro': estado_filtro
    })
def activos_agente(request):
    if 'user_id' not in request.session or request.session.get('tipo_usuario') != 'Agente':
        return redirect('login')
    
    usuario_id= request.session.get('user_id')
    agente_actual = Usuarios.objects.get(id_usuario=usuario_id)
    
    # Filtros para los activos
    estado_filtro = request.GET.get('estado', 'todos')
    q = request.GET.get('q', '').strip()
    
    activos = Activos.objects.all().order_by('-fec_compra')
    usuarios_lista = Usuarios.objects.all().order_by('nom_usuario', 'ape_usuario')
    
    if estado_filtro != 'todos':
        activos = activos.filter(estado_activo=estado_filtro)
        
    if q:
        activos = activos.filter(
            Q(serial_activo__icontains=q) | 
            Q(marca_activo__icontains=q) | 
            Q(modelo_activo__icontains=q) | 
            Q(cate_activo__icontains=q)
        )
    
    kpi_operativos = Activos.objects.filter(estado_activo='Operativo').count()
    kpi_mantencion = Activos.objects.filter(estado_activo='En Mantención').count()
    kpi_obsoletos = Activos.objects.filter(estado_activo='Obsoleto').count()
    kpi_bodega = Activos.objects.filter(estado_activo='En bodega').count()
    
    return render(request, 'dash/activos_agente.html', {
        'activos': activos,
        'agente_actual': agente_actual,
        'kpi_operativos': kpi_operativos,
        'kpi_mantencion': kpi_mantencion,
        'kpi_obsoletos': kpi_obsoletos,
        'kpi_bodega': kpi_bodega,
        'estado_filtro': estado_filtro,
        'q': q,
        'usuarios_lista': usuarios_lista
    })
    
def crear_activo(request):
    # Validar que solo los agentes puedan crear activos
    if 'user_id' not in request.session or request.session.get('tipo_usuario') != 'Agente':
        return redirect('login')
        
    if request.method == 'POST':
        # Capturar los datos enviados desde el modal HTML
        serial = request.POST.get('serial_activo')
        estado = request.POST.get('estado_activo')
        marca = request.POST.get('marca_activo')
        modelo = request.POST.get('modelo_activo')
        categoria = request.POST.get('cate_activo')
        subcategoria = request.POST.get('subcate_activo')
        fecha_compra = request.POST.get('fec_compra')
        descripcion = request.POST.get('desc_activo')
        id_resp = request.POST.get('id_usuario_resp')
        
        usuario_responsable = Usuarios.objects.get(pk=id_resp) if id_resp else None
        
        # Manejar la fecha vacía (si el usuario no la selecciona, se guarda como nula)
        if not fecha_compra:
            fecha_compra = None
            
        # Crear el registro en la base de datos
        Activos.objects.create(
            serial_activo=serial,
            estado_activo=estado,
            marca_activo=marca,
            modelo_activo=modelo,
            cate_activo=categoria,
            subcate_activo=subcategoria,
            fec_compra=fecha_compra,
            desc_activo=descripcion,
            id_usuario_resp=usuario_responsable
        )
        
        return redirect(f"{reverse('activos_agente')}?estado={estado}")
    
    # Una vez guardado, redirigimos de vuelta a la vista del dashboard de activos
    return redirect('activos_agente')

def editar_activo(request, id_activo):
    if 'user_id' not in request.session or request.session.get('tipo_usuario') != 'Agente':
        return redirect('login')
        
    activo = get_object_or_404(Activos, pk=id_activo)
    
    if request.method == 'POST':
        activo.serial_activo = request.POST.get('serial_activo')
        estado_nuevo = request.POST.get('estado_activo')
        activo.estado_activo = estado_nuevo
        activo.marca_activo = request.POST.get('marca_activo')
        activo.modelo_activo = request.POST.get('modelo_activo')
        activo.cate_activo = request.POST.get('cate_activo')
        activo.subcate_activo = request.POST.get('subcate_activo')
        
        fecha_compra = request.POST.get('fec_compra')
        if fecha_compra:
            activo.fec_compra = fecha_compra
            
        activo.desc_activo = request.POST.get('desc_activo')
        id_resp = request.POST.get('id_usuario_resp')
        activo.id_usuario_resp = Usuarios.objects.get(pk=id_resp) if id_resp else None
        
        activo.save()
        
        return redirect(f"{reverse('activos_agente')}?estado={estado_nuevo}")
        
    return redirect('activos_agente')

def dar_baja_activo(request, id_activo):
    if 'user_id' not in request.session or request.session.get('tipo_usuario') != 'Agente':
        return redirect('login')
        
    activo = get_object_or_404(Activos, pk=id_activo)
    activo.estado_activo = 'Obsoleto'
    activo.save() 
    
    return redirect(f"{reverse('activos_agente')}?estado=Obsoleto")
    
def cerrar_sesion(request):
    logout(request)
    return redirect('login')