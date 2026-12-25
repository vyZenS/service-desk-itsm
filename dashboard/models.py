# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models
from django.utils import timezone


class Activos(models.Model):
    id_activo = models.BigAutoField(primary_key=True)
    serial_activo = models.CharField(max_length=100, blank=True, null=True)
    marca_activo = models.CharField(max_length=100, blank=True, null=True)
    modelo_activo = models.CharField(max_length=100, blank=True, null=True)
    cate_activo = models.CharField(max_length=100, blank=True, null=True)
    subcate_activo = models.CharField(max_length=100, blank=True, null=True)
    fec_compra = models.DateField(blank=True, null=True)
    
    ESTADO_CHOICES = [
        ('Operativo', 'Operativo'),
        ('En Mantención', 'En Mantención'),
        ('Obsoleto', 'Obsoleto'),
        ('En bodega', 'En bodega')
    ]
    
    estado_activo = models.CharField(max_length=50, choices=ESTADO_CHOICES, blank=True, null=True, default='Operativo')
    desc_activo = models.TextField(blank=True, null=True)
    fec_obsolescencia = models.DateField(blank=True, null=True)
    id_usuario_resp = models.ForeignKey('Usuarios', models.DO_NOTHING, db_column='id_usuario_resp', blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'activos'
        verbose_name = 'Activo'
        verbose_name_plural = 'Activos'
    
    def save(self, *args, **kwargs):
        # Regla 1: Si se marca como Obsoleto, se debe establecer la fecha de obsolescencia como la fecha actual si no se ha proporcionado.
        if self.estado_activo == 'Obsoleto' and not self.fec_obsolescencia:
            self.fec_obsolescencia = timezone.now().date()
        # Regla 2: Si se cambia de Obsoleto a otro estado, se debe borrar la fecha de obsolescencia.
        elif self.estado_activo != 'Obsoleto' and self.fec_obsolescencia:
            self.fec_obsolescencia = None
        
        super().save(*args, **kwargs)
        
    def __str__(self):
        # Muestra: "Software - Error en Educandus"
        return f"{self.cate_activo} - {self.marca_activo} {self.modelo_activo}"


class Articulos(models.Model):
    id_articulo = models.BigAutoField(primary_key=True)
    titulo_articulo = models.CharField(max_length=200, blank=True, null=True)
    conten_articulo = models.TextField(blank=True, null=True)
    cate_articulo = models.CharField(max_length=100, blank=True, null=True)
    subcate_articulo = models.CharField(max_length=100, blank=True, null=True)
    fecha_articulo = models.DateField(blank=True, null=True)
    id_tecnico_creador = models.ForeignKey('Usuarios', models.DO_NOTHING, db_column='id_tecnico_creador', blank=True, null=True)
    estado_articulo = models.CharField(max_length=20, default='Borrador', blank=True, null=True)
    id_servicio = models.ForeignKey('CatalogoServicios', models.DO_NOTHING, db_column='id_servicio', blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'articulos'
        verbose_name = 'Artículo'
        verbose_name_plural = 'Artículos'
        
    def __str__(self):
        # Muestra: "Software - Error en Educandus"
        return f"{self.cate_articulo} - {self.titulo_articulo}"


class Cambios(models.Model):
    id_cambio = models.BigAutoField(primary_key=True)
    titulo_cambio = models.CharField(max_length=200, blank=True, null=True)
    desc_cambio = models.TextField(blank=True, null=True)
    tipo_cambio = models.CharField(max_length=100, blank=True, null=True)
    fecha_cambio = models.DateTimeField(blank=True, null=True)
    riesgo_cambio = models.CharField(max_length=50, blank=True, null=True)
    estado_cambio = models.CharField(max_length=50, blank=True, null=True)
    id_tecnico = models.ForeignKey('Usuarios', models.DO_NOTHING, db_column='id_tecnico', blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'cambios'
        verbose_name = 'Cambio'
        verbose_name_plural = 'Cambios'


class CatalogoServicios(models.Model):
    id_servicio = models.BigAutoField(primary_key=True)
    
    CATEGORIA_CHOICES = [
        ('Hardware', 'Hardware'),
        ('Software', 'Software'),
        ('Redes', 'Redes'),
        ('Otro', 'Otro'),
    ]
    
    categoria = models.CharField(max_length=100, choices=CATEGORIA_CHOICES, blank=True, null=True)
    subcategoria = models.CharField(max_length=100, blank=True, null=True)
    detalle_servicio = models.CharField(max_length=200, blank=True, null=True)
    
    TIPO_TICKET_CHOICES = [
        ('Incidente', 'Incidente (Falla)'),
        ('Requerimiento', 'Requerimiento (Solicitud)'),
    ]
    
    tipo_ticket = models.CharField(max_length=50, choices=TIPO_TICKET_CHOICES, blank=True, null=True)
    id_sla = models.ForeignKey('Sla', models.DO_NOTHING, db_column='id_sla', blank=True, null=True, related_name='catalogo_id_sla_set')

    class Meta:
        managed = True
        db_table = 'catalogo_servicios'
        verbose_name = 'Servicio'
        verbose_name_plural = 'Servicios'
        
    def __str__(self):
        # Muestra: "Software - Error en Educandus"
        return f"{self.categoria} - {self.detalle_servicio}"


class Sla(models.Model):
    id_sla = models.BigAutoField(primary_key=True)
    nom_sla = models.CharField(max_length=100, blank=True, null=True)
    tiempo_sla = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'sla'
        verbose_name_plural = 'SLA'
        
    def __str__(self):
        # Muestra: "SLA 1: Incidente Crítico (8 hrs)"
        return f"SLA {self.id_sla}: {self.nom_sla} ({self.tiempo_sla} hrs)"


class Tickets(models.Model):
    id_ticket = models.BigAutoField(primary_key=True)
    tipo_ticket = models.CharField(max_length=50, blank=True, null=True)
    titulo_ticket = models.CharField(max_length=200, blank=True, null=True)
    desc_ticket = models.TextField(blank=True, null=True)
    fe_ini_ticket = models.DateTimeField(blank=True, null=True)
    fe_fin_ticket = models.DateTimeField(blank=True, null=True)
    estado_ticket = models.CharField(max_length=50, blank=True, null=True)
    prioridad = models.CharField(max_length=20, null=True, blank=True)
    id_usuario = models.ForeignKey('Usuarios', models.DO_NOTHING, db_column='id_usuario')
    id_agente = models.ForeignKey('Usuarios', models.DO_NOTHING, db_column='id_agente', related_name='tickets_id_agente_set', blank=True, null=True)
    id_articulo = models.ForeignKey(Articulos, models.DO_NOTHING, db_column='id_articulo', blank=True, null=True)
    id_activo = models.ForeignKey(Activos, models.DO_NOTHING, db_column='id_activo', blank=True, null=True)
    id_servicio = models.ForeignKey(CatalogoServicios, models.DO_NOTHING, db_column='id_servicio')
    id_sla = models.ForeignKey(Sla, models.DO_NOTHING, db_column='id_sla', blank=True, null=True)
    fe_lim_ticket = models.DateTimeField(blank=True, null=True)
    cump_sla = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'tickets'
        verbose_name = 'Ticket'
        verbose_name_plural = 'Tickets'


class Usuarios(models.Model):
    id_usuario = models.BigAutoField(primary_key=True)
    nom_usuario = models.CharField(max_length=100, blank=True, null=True)
    ape_usuario = models.CharField(max_length=100, blank=True, null=True)
    email_usuario = models.CharField(max_length=100, blank=True, null=True)
    pass_usuario = models.CharField(max_length=100, blank=True, null=True)
    
    ROL_CHOICES = [
        ('Funcionario', 'Funcionario'),
        ('Academico', 'Académico'),
        ('Agente', 'Agente de Soporte'),
    ]
    
    tipo_usuario = models.CharField(max_length=50, choices=ROL_CHOICES, blank=True, null=True)
    
    class Meta:
        managed = True
        db_table = 'usuarios'
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        
    def __str__(self):
        # Muestra en el admin: "1 - Vicente Durán (Agente)"
        return f"{self.id_usuario} - {self.nom_usuario} {self.ape_usuario} ({self.tipo_usuario})"
   

class Chat(models.Model):
     id_mensaje = models.BigAutoField(primary_key=True)
     texto = models.TextField(blank=True, null=True)
     archivo_adjunto = models.FileField(upload_to='adjuntos_chat/', blank=True, null=True)
     fecha_envio = models.DateTimeField(auto_now_add=True)
     ticket = models.ForeignKey('Tickets', on_delete=models.CASCADE, related_name='mensajes')
     autor = models.ForeignKey('Usuarios', on_delete=models.DO_NOTHING)
        
     class Meta:
         managed = True
         db_table = 'chat'
         ordering = ['fecha_envio']
         verbose_name = 'chat'
         verbose_name_plural = 'Chat'
