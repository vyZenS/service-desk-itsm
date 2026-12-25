# Service Desk ITSM

Plataforma web de **Service Desk / Gestión de Servicios TI (ITSM)** inspirada en buenas prácticas ITIL, desarrollada con **Python, Django, MariaDB y Docker**.

Permite gestionar el ciclo de vida completo de incidentes y requerimientos, control de SLAs, inventario de activos tecnológicos, base de conocimiento, mensajería interna con adjuntos y métricas de desempeño para agentes de soporte.

---

## Capturas de pantalla

### Dashboard de Agente (KPIs, Prioridades y SLA)
![Dashboard de Agente](./docs/screenshots/dashboard.png)

### Gestión de Tickets
![Gestión de Tickets](./docs/screenshots/tickets.png)

### Inventario y Ciclo de Vida de Activos TI
![Gestión de Activos TI](./docs/screenshots/assets.png)

---

## Funcionalidades principales

- **Flujos por rol:** vistas y paneles diferenciados para **Agentes de Soporte** y **Usuarios finales** (funcionarios / académicos).
- **Gestión de Tickets y SLAs:** creación, asignación, cambio de estado (`Abierto`, `En Proceso`, `Resuelto`, `Cerrado`), prioridades (`Urgente`, `Alta`, `Media`, `Baja`) y seguimiento de cumplimiento de SLA.
- **Chat integrado por ticket:** comunicación directa entre usuario y agente con soporte para archivos adjuntos e historial de conversaciones.
- **Gestión de Activos TI:** registro, asignación a responsables, edición y baja de equipos con cálculo automático de fecha de obsolescencia.
- **Base de Conocimiento:** artículos categorizados por servicio para agilizar la resolución de incidentes frecuentes.
- **Panel de Métricas y KPIs:** visualización de carga activa, tickets sin asignar, distribución por prioridad y cumplimiento de SLA.

---

## Stack tecnológico

- **Backend:** Python 3.14, Django 6
- **Base de datos:** MariaDB 11 (con opción de SQLite para pruebas locales rápidas sin Docker)
- **Frontend:** Django Templates (HTML5, CSS3, JavaScript)
- **Contenedores:** Docker & Docker Compose

### Modelo de datos (`dashboard/models.py`)
`Usuarios` · `Tickets` · `Chat` · `CatalogoServicios` · `Sla` · `Activos` · `Articulos` · `Cambios`

---

## Ejecución rápida con Docker (recomendado)

1. Clona el repositorio y entra en la carpeta:
   ```bash
   git clone https://github.com/vyZenS/service-desk-itsm.git
   cd service-desk-itsm
   ```

2. Crea tu archivo de variables de entorno a partir de la plantilla:
   ```bash
   cp .env.example .env
   ```

3. Levanta los contenedores (ejecuta automáticamente las migraciones y carga datos de demostración):
   ```bash
   docker compose up --build
   ```

4. Abre [http://localhost:8000](http://localhost:8000) en tu navegador.

---

## Credenciales de demostración

Al iniciar con `docker compose up`, el comando `python manage.py seed_demo` carga usuarios y datos ficticios para probar ambos roles de inmediato:

| Rol | Correo | Contraseña |
| :--- | :--- | :--- |
| Agente de Soporte | `agente@demo.local` | `demo1234` |
| Usuario (Funcionario) | `usuario@demo.local` | `demo1234` |
| Usuario (Académico) | `academico@demo.local` | `demo1234` |

---

## Ejecución local sin Docker (SQLite)

Si solo quieres probar el proyecto rápidamente sin levantar MariaDB:

```bash
python -m venv venv
# Windows: venv\Scripts\activate  |  Linux/macOS: source venv/bin/activate
pip install Django==6.0.5 tzdata
```

Configura `DB_ENGINE=sqlite` en tu entorno y ejecuta:

```bash
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

---

## Estructura del proyecto

```text
service-desk-itsm/
├── dashboard/
│   ├── management/commands/seed_demo.py  # Datos ficticios para demo
│   ├── migrations/                       # Migraciones de BD
│   ├── static/css/                       # Estilos personalizados
│   ├── templates/dash/                   # Vistas de agente y usuario
│   ├── models.py                         # Modelos ITSM (8 entidades)
│   ├── urls.py                           # Rutas de la aplicación
│   └── views.py                          # Lógica de negocio y KPIs
├── service_desk/
│   ├── settings.py                       # Configuración por variables de entorno
│   └── urls.py
├── .env.example
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

---

## Autor

**Vicente Durán Morales** — Ingeniería en Informática Empresarial (Universidad de Talca).
