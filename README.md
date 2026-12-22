# Grupo 27
### Emilio Jauregui Lorda, Álvaro Francisco Aufmuth, Catalina Brochero, Sebastián Pifarre, Julieta Murias

**App publicada:** [portal del personal](https://sistema-hospital-portal.vercel.app) · [panel de administración](https://sistema-hospital-admin.vercel.app)

## Índice del README:
- [Descripción general](#descripción-general)
- [Tecnologías y arquitectura](#tecnologías-y-arquitectura)
- [Estructura y responsabilidad de cada archivo](#estructura-y-responsabilidad-de-cada-archivo)
  - [Raíz, Docker y dependencias](#raíz-docker-y-dependencias)
  - [Modelos de datos](#modelos-de-datos)
  - [Servicios](#servicios)
  - [Validaciones y utilidades](#validaciones-y-utilidades)
  - [Configuración y persistencia](#configuración-y-persistencia)
  - [Aplicación web, controladores y API](#aplicación-web-controladores-y-api)
  - [Plantillas HTML/Jinja](#plantillas-htmljinja)
  - [Estilos y recursos estáticos](#estilos-y-recursos-estáticos)

- [Flujos de la aplicación privada (módulos 1-8)](#flujos-de-la-aplicación-privada-módulos-1-8)
  - [Módulo 1 - Layout y navegación](#módulo-1---layout-y-navegación)
  - [Módulo 2 — Usuarios](#módulo-2--usuarios)
  - [Módulo 3 — Roles, permisos y bloqueo](#módulo-3--roles-permisos-y-bloqueo)
  - [Módulo 4 — Login y sesiones](#módulo-4--login-y-sesiones)
  - [Módulo 5 — Sectores](#módulo-5--sectores)
  - [Módulo 6 — Personal del hospital](#módulo-6--personal-del-hospital)
  - [Módulo 7 — Cupos](#módulo-7--cupos)
  - [Módulo 8 — Ajustes del sistema](#módulo-8--ajustes-del-sistema)

- [API HTTP/JSON (módulo 9)](#api-httpjson-módulo-9)
  - [Autenticación y seguridad](#autenticación-y-seguridad)
  - [Sectores y datos generales](#sectores-y-datos-generales)
  - [Personal](#personal)
  - [Pedidos de comidas](#pedidos-de-comidas)
  - [Autorización de pedidos](#autorización-de-pedidos)
  - [Cupos por sector](#cupos-por-sector)
  - [Consulta de comidas autorizadas](#consulta-de-comidas-autorizadas)
  - [Entregas](#entregas)
  - [Resúmenes](#resúmenes)
  - [Configuración y usuarios API](#configuración-y-usuarios-api)

- [Ampliaciones de la API (Etapa 2)](#ampliaciones-de-la-api-etapa-2)
  - [Formato de los errores de entregas](#formato-de-los-errores-de-entregas)
  - [Entregas: cambios](#entregas-cambios)
  - [Entregas: endpoints nuevos](#entregas-endpoints-nuevos)
  - [Consulta de comidas: cambios y endpoints nuevos](#consulta-de-comidas-cambios-y-endpoints-nuevos)
  - [Sesión del Sector Comedor y estado de la API](#sesión-del-sector-comedor-y-estado-de-la-api)
  - [Cambios en el modelo de datos y la configuración](#cambios-en-el-modelo-de-datos-y-la-configuración)
  - [Autorización de pedidos (Etapa 2)](#autorización-de-pedidos-etapa-2)
  - [Exportaciones a CSV](#exportaciones-a-csv)
  - [Autenticación: cambios (Etapa 2)](#autenticación-cambios-etapa-2)
  - [Configuración del sistema para el portal](#configuración-del-sistema-para-el-portal)
  - [Personal: sector actual](#personal-sector-actual)
  - [Pedidos de comidas: cambios (Etapa 2)](#pedidos-de-comidas-cambios-etapa-2)
  - [Cupos: cambios (Etapa 2)](#cupos-cambios-etapa-2)
  - [Resúmenes: condición y evolución (Etapa 2)](#resúmenes-condición-y-evolución-etapa-2)

- [Instalación y ejecución](#instalación-y-ejecución)
- [Despliegue en Vercel y Neon](#despliegue-en-vercel-y-neon)
- [Entorno de desarrollo con Docker](#entorno-de-desarrollo-con-docker)

## Descripción general

Aplicación para digitalizar el Servicio de Alimentación y Dietética del Hospital Interzonal de Agudos Especializado en Pediatría “Sor María Ludovica” que tiene a su cargo la gestión de las comidas destinadas al personal autorizado de los diferentes sectores/ servicios del hospital.

Distingue cuatro roles: **Administrador, Jefe de Servicio, Servicio de Alimentación y Sector Comedor**. Los pedidos se asocian a personas, fechas, tipos de comida (desayuno, malmuerzo, merienda o cena) y menús (general, vegetariano o celíaco), manteniendo por separado la información solicitada y autorizada.

La **aplicación privada** está hecha con Flask y plantillas Jinja para administración; la **API** expone respuestas JSON para clientes operativos (frontend Vue previsto para la segunda etapa, no incluido en este repositorio). *La Etapa 1 comprende los módulos 1 al 8 de administración y el módulo 9 de API.*

## Tecnologías y arquitectura

- **Backend**: Python, Flask, SQLAlchemy mediante flask-sqlalchemy-lite, PostgreSQL y psycopg.
- **Interfaz privada**: Jinja, HTML/CSS, sesiones de Flask en una cookie firmada.
- **Seguridad**: bcrypt para comprobar contraseñas, permisos por rol, y tokens firmados con itsdangerous para la API.
- **Entorno**: Docker Compose (backend, bd, pgadmin) y Poetry para dependencias.

El código está separado en **rutas/controladores** (src/web), **servicios/reglas de negocio** (src/core/servicios), **validadores** (src/core/validaciones) y **entidades ORM** (src/core/modelos). Las plantillas Jinja se ubican en src/web/templates y los estilos en admin/static.

## Estructura y responsabilidad de cada archivo

El siguiente inventario incluye los archivos del proyecto.

### Raíz, Docker y dependencias

| Archivo | Función |
|---|---|
| `.gitignore` | Excluye archivos locales o generados del control de versiones. |
| `admin/.dockerignore` | Exclusiones del contexto de construcción de Docker. |
| `admin/.gitignore` | Exclusiones Git específicas del backend. |
| `admin/Dockerfile` | Imagen Python 3.14 con Poetry y arranque de Flask. |
| `admin/README.md` | Archivo introductorio del paquete backend. |
| `admin/main.py` | Punto de entrada para ejecutar la aplicación Flask localmente. |
| `admin/wsgi.py` | Punto de entrada en producción (Vercel). |
| `admin/poetry.lock` | Versiones resueltas de las dependencias. |
| `admin/poetry.toml` | Preferencias locales de Poetry. |
| `admin/pyproject.toml` | Metadatos del paquete y dependencias Python. |
| `compose.yaml` | Define PostgreSQL, pgAdmin y el backend Flask, puertos, dependencias y volumen persistente. |


### Modelos de datos

| Archivo | Función |
|---|---|
| `admin/src/core/modelos/__init__.py` | Importa y expone las entidades ORM para registrar el esquema. |
| `admin/src/core/modelos/comida_menu_related/menus.py` | Entidad ORM de tipos de menú. |
| `admin/src/core/modelos/comida_menu_related/tipos_de_comida.py` | Entidad ORM de tipos de comida. |
| `admin/src/core/modelos/configuracion/mantenimiento.py` | Entidad ORM del estado y texto de mantenimiento. |
| `admin/src/core/modelos/configuracion/paginacion.py` | Entidad ORM de la preferencia global de paginación. |
| `admin/src/core/modelos/personal_hospital_related/personales.py` | Entidad ORM de personas, sector, tipo de personal y menú. |
| `admin/src/core/modelos/personal_hospital_related/tipos_personal_hospital.py` | Entidad ORM de tipos de personal. |
| `admin/src/core/modelos/schema/consulta_comida.py` | Estructura de datos para representar resultados de consultas de comidas. |
| `admin/src/core/modelos/sector_related/cupos.py` | Entidad ORM para límites de comensales por sector y comida. |
| `admin/src/core/modelos/sector_related/sector.py` | Entidad ORM de sectores hospitalarios y sus relaciones. |
| `admin/src/core/modelos/servicios_related/entregas.py` | Entidad ORM de retiros/entregas. |
| `admin/src/core/modelos/servicios_related/entregas_personas.py` | Entidad ORM que relaciona cada entrega con las personas incluidas en el retiro. |
| `admin/src/core/modelos/servicios_related/estados.py` | Entidad ORM de estados de los pedidos. |
| `admin/src/core/modelos/servicios_related/pedido.py` | Entidad ORM que representa un pedido y sus relaciones. |
| `admin/src/core/modelos/servicios_related/perioricidad.py` | Entidad ORM de periodicidades de pedidos (nombre conservado del código). |
| `admin/src/core/modelos/servicios_related/solicitudes.py` | Entidad ORM de solicitudes nominadas del pedido. |
| `admin/src/core/modelos/servicios_related/tipos_solicitud.py` | Entidad ORM para clasificar solicitudes regulares o por excepción. |
| `admin/src/core/modelos/usuario_related/permissions.py` | Entidad ORM del catálogo de permisos. |
| `admin/src/core/modelos/usuario_related/role_permissions.py` | Tabla/entidad relacional entre roles y permisos. |
| `admin/src/core/modelos/usuario_related/roles.py` | Entidad ORM de roles. |
| `admin/src/core/modelos/usuario_related/usuarios.py` | Entidad ORM de usuarios, autenticación, rol y sector. |


### Servicios

| Archivo | Función |
|---|---|
| `admin/src/core/servicios/consultas_comidas_service.py` | Consultas de comidas autorizadas y consulta por persona/fecha. |
| `admin/src/core/servicios/servicio_entregas.py` | Listado paginado, detalle y registro de entregas (marca las solicitudes como entregadas) y resumen de comidas autorizadas vs. entregadas. |
| `admin/src/core/servicios/mantenimiento_service.py` | Lectura y actualización de estado y mensaje de mantenimiento. |
| `admin/src/core/servicios/paginacion_service.py` | Lectura y modificación de la cantidad global de elementos por página. |
| `admin/src/core/servicios/resumen_service.py` | Agregaciones de solicitudes y autorizaciones por criterios y agrupamientos. |
| `admin/src/core/servicios/servicio_autorizacion.py` | Lógica de listado/detalle, autorización nominada y rechazo de pedidos. |
| `admin/src/core/servicios/servicio_cupos.py` | Consultas y cambios de cupos, incluyendo borrado lógico y restauración. |
| `admin/src/core/servicios/servicio_importacion_personal.py` | Importa personas desde filas CSV, resuelve referencias y registra rechazos. |
| `admin/src/core/servicios/servicio_menu.py` | Catálogo de menús almacenados. |
| `admin/src/core/servicios/servicio_pedidos.py` | Creación, modificación, consulta y eliminación de pedidos; valida cupos y concurrencia. |
| `admin/src/core/servicios/servicio_personal.py` | CRUD lógico, búsqueda paginada y catálogos del personal. |
| `admin/src/core/servicios/servicio_roles.py` | Consulta de roles y verificación de permisos asociados. |
| `admin/src/core/servicios/servicio_sectores.py` | CRUD, asignación de jefes, búsqueda paginada y estados de sectores. |
| `admin/src/core/servicios/servicio_solicitudes.py` | Búsqueda de solicitudes nominadas por persona, fecha, sector, tipo de comida y menú. |
| `admin/src/core/servicios/servicio_tipo_comida.py` | Consulta del catálogo de desayuno, almuerzo, merienda y cena. |
| `admin/src/core/servicios/servicio_usuarios.py` | Operaciones sobre usuarios y búsqueda/ordenamiento/paginación. |


### Validaciones y utilidades

| Archivo | Función |
|---|---|
| `admin/src/core/utils/hashing.py` | Funciones auxiliares para tratamiento seguro de contraseñas. |
| `admin/src/core/validaciones/utils.py` | Utilidades compartidas de validación de entradas y valores. |
| `admin/src/core/validaciones/validador_comidas.py` | Validaciones de entrada y reglas para comidas. |
| `admin/src/core/validaciones/validador_config.py` | Validaciones de entrada y reglas para config. |
| `admin/src/core/validaciones/validador_csv.py` | Validaciones de entrada y reglas para csv. |
| `admin/src/core/validaciones/validador_cupo.py` | Validaciones de entrada y reglas para cupo. |
| `admin/src/core/validaciones/validador_entregas.py` | Validaciones de entrada y reglas para entregas: campos, existencia de referencias, autorización vigente y retiros repetidos. |
| `admin/src/core/validaciones/validador_pedido.py` | Validaciones de entrada y reglas para pedido. |
| `admin/src/core/validaciones/validador_personal.py` | Validaciones de entrada y reglas para personal. |
| `admin/src/core/validaciones/validador_resumen.py` | Validaciones de entrada y reglas para resumen. |
| `admin/src/core/validaciones/validador_rol.py` | Validaciones de entrada y reglas para rol. |
| `admin/src/core/validaciones/validador_sector.py` | Validaciones de entrada y reglas para sector. |
| `admin/src/core/validaciones/validador_usuario.py` | Validaciones de entrada y reglas para usuario. |


### Configuración y persistencia

| Archivo | Función |
|---|---|
| `admin/src/config.py` | Configuración por entorno, conexión PostgreSQL, secreto y sesiones. |
| `admin/src/core/database.py` | Inicializa ORM; modelo base; commit, creación y reinicio/seed de la base. |
| `admin/src/core/seed.py` | Funciones que precargan catálogos, permisos, usuarios y registros de prueba. |


### Aplicación web, controladores y API

| Archivo | Función |
|---|---|
| `admin/src/web/__init__.py` | Factory create_app: inicialización, blueprints, errores, mantenimiento y comando reset-db. |
| `admin/src/web/api/api_usuarios.py` | Rutas JSON para CRUD de usuarios. |
| `admin/src/web/api/api_entregas.py` | Listado, registro y detalle de entregas, y resumen de autorizadas vs. entregadas. |
| `admin/src/web/api/auth.py` | Login con token firmado, validación Bearer, permisos, datos del usuario y logout. |
| `admin/src/web/api/autorizacion_pedidos_api.py` | Listado, detalle, autorización y rechazo de pedidos. |
| `admin/src/web/api/configuraciones.py` | Consulta y modificación JSON de ajustes. |
| `admin/src/web/api/consultas_comidas.py` | Consulta de comidas autorizadas y búsquedas asociadas. |
| `admin/src/web/api/cupos_api.py` | Endpoints registrados de consulta y administración de cupos. |
| `admin/src/web/api/init.py` | Agrupa blueprints de API registrados y convierte errores HTTP en JSON. |
| `admin/src/web/api/pedido_api.py` | CRUD de pedidos de Jefe de Servicio, verificando permisos/sector. |
| `admin/src/web/api/personal.py` | Endpoints registrados para listar, crear, editar, desactivar personal y consultar catálogos. |
| `admin/src/web/api/resumenes.py` | Resúmenes de pedidos y autorizaciones. |
| `admin/src/web/api/sectores.py` | Endpoints registrados para listar y consultar sectores. |
| `admin/src/web/controllers/auth.py` | Login privado, credenciales bcrypt, sesiones, perfil y protección por permiso. |
| `admin/src/web/controllers/configuraciones.py` | Pantalla administrativa de mantenimiento y cantidad de resultados por página. |
| `admin/src/web/controllers/controller_usuarios.py` | Controlador privado activo: listado, alta, detalle, edición, baja y bloqueo de usuarios. |
| `admin/src/web/controllers/menus.py` | Vista HTML de tipos de menú. |
| `admin/src/web/controllers/pedidos.py` | Prototipo de controlador HTML de pedidos. |
| `admin/src/web/controllers/personal.py` | Pantallas de gestión de personal, importación CSV y descarga de errores/plantillas. |
| `admin/src/web/controllers/sectores.py` | Pantallas para consultar, crear, editar, eliminar, activar y desactivar sectores. |
| `admin/src/web/controllers/usuarios.py` | Controlador alternativo de usuarios. |
| `admin/src/web/controllers/usuarios_viejo.py` | Versión anterior de controlador de usuarios. |
| `admin/src/web/handlers/decorador_pedido.py` | Decorador para comprobar pertenencia sectorial del pedido mediante g.usuario. |
| `admin/src/web/handlers/error.py` | Páginas/funciones de error para respuestas HTML de la aplicación privada. |
| `admin/src/web/handlers/roles.py` | Decorador auxiliar de protección por permisos de rol. |


### Plantillas HTML/Jinja

| Archivo | Función |
|---|---|
| `admin/src/web/templates/auth/login.html` | Plantilla Jinja de login para la sección auth. |
| `admin/src/web/templates/auth/perfil.html` | Plantilla Jinja de perfil para la sección auth. |
| `admin/src/web/templates/configuraciones/index.html` | Plantilla Jinja de index para la sección configuraciones. |
| `admin/src/web/templates/error.html` | Plantilla Jinja de error para la sección templates. |
| `admin/src/web/templates/home.html` | Plantilla Jinja de home para la sección templates. |
| `admin/src/web/templates/layout.html` | Plantilla Jinja de layout para la sección templates. |
| `admin/src/web/templates/mantenimiento.html` | Plantilla Jinja de mantenimiento para la sección templates. |
| `admin/src/web/templates/menus/index.html` | Plantilla Jinja de index para la sección menus. |
| `admin/src/web/templates/personal/form.html` | Plantilla Jinja de form para la sección personal. |
| `admin/src/web/templates/personal/importar.html` | Plantilla Jinja de importar para la sección personal. |
| `admin/src/web/templates/personal/index.html` | Plantilla Jinja de index para la sección personal. |
| `admin/src/web/templates/sectores/form.html` | Plantilla Jinja de form para la sección sectores. |
| `admin/src/web/templates/sectores/index.html` | Plantilla Jinja de index para la sección sectores. |
| `admin/src/web/templates/usuarios/detalle.html` | Plantilla Jinja de detalle para la sección usuarios. |
| `admin/src/web/templates/usuarios/form.html` | Plantilla Jinja de form para la sección usuarios. |
| `admin/src/web/templates/usuarios/home.html` | Plantilla Jinja de home para la sección usuarios. |
| `admin/src/web/templates/usuarios/index.html` | Plantilla Jinja de index para la sección usuarios. |


### Estilos y recursos estáticos

| Archivo | Función |
|---|---|
| `admin/static/configuracion.css` | Hoja de estilos de la interfaz configuracion. |
| `admin/static/error.css` | Hoja de estilos de la interfaz error. |
| `admin/static/estilos.css` | Hoja de estilos de la interfaz estilos. |
| `admin/static/images/logo-hospital-real.png` | Imagen de logo hospital real utilizada en la interfaz. |
| `admin/static/login.css` | Hoja de estilos de la interfaz login. |
| `admin/static/mantenimiento.css` | Hoja de estilos de la interfaz mantenimiento. |
| `admin/static/menus.css` | Hoja de estilos de la interfaz menus. |
| `admin/static/personal.css` | Hoja de estilos de la interfaz personal. |
| `admin/static/sectores.css` | Hoja de estilos de la interfaz sectores. |
| `admin/static/usuarios.css` | Hoja de estilos de la interfaz usuarios. |


## Flujos de la aplicación privada (módulos 1-8)

La aplicación privada trabaja con formularios y plantillas. Sus blueprints registrados en `create_app` son `auth`, `sectores`, `personal`, `usuarios` (desde `controller_usuarios.py`), `menus` y `configuracion`. Los módulos se protegen con `requiere_permiso(...)` cuando corresponde.

### Módulo 1 - Layout y navegación

`layout.html` aporta estructura común de vistas, encabezado/navegación y área de contenido. Las vistas específicas heredan o usan este entorno y muestran formularios, listados y mensajes `flash`. `home.html` es la entrada desde `/`; `error.html` representa errores HTML. Los estilos se dividen entre `estilos.css` y CSS por sección.

### Módulo 2 — Usuarios

Un administrador entra a `/usuarios`, el controlador `controller_usuarios.py` comprueba permisos (`user_index`, `user_create`, `user_update`, etc.), obtiene parámetros de formulario y llama a `servicio_usuarios`. La lógica verifica datos con `validador_usuario`, consulta/modifica la entidad `Usuario` y devuelve plantillas de listado, detalle o edición. El bloqueo se maneja con operaciones de activación/desactivación.

### Módulo 3 — Roles, permisos y bloqueo

Cada usuario referencia un rol; `roles.py`, `permissions.py` y `role_permissions.py` representan las asignaciones. `requiere_permiso` obtiene al usuario de la sesión, consulta `servicio_roles.rol_tiene_permisos` y exige todos los permisos del decorador. Sin sesión se redirige al login; sin permiso, responde 403. El administrador puede gestionar el estado del usuario desde el módulo de usuarios.

### Módulo 4 — Login y sesiones

`GET /auth/login/` muestra `auth/login.html`; `POST /auth/authenticate` recibe email/contraseña y `check_user` compara con bcrypt el hash de la base. Si son válidos y el usuario está activo se limpia la sesión y se guardan `user_id`, `nombre`, `apellido`, luego se redirige al inicio. `GET /auth/perfil/` muestra el perfil; `POST /auth/logout` limpia la sesión. La sesión viaja en una cookie firmada con `SECRET_KEY` y vence a la hora sin uso.

### Módulo 5 — Sectores

En `/sectores`, los controladores reciben filtros, altas, cambios de estado, ediciones y eliminaciones. `validador_sector` comprueba entradas y asociaciones válidas; `ServicioSector` consulta o cambia `Sector` y gestiona la asociación de Jefes de Servicio. Las plantillas `sectores/index.html` y `sectores/form.html` muestran resultados y formularios. Se contemplan sectores inactivos y protección del historial.

### Módulo 6 — Personal del hospital

El administrador abre `/personal`, filtra por atributos y consulta los registros paginados. Los formularios de alta/edición pasan por `validador_personal` y `ServicioPersonal`. Para importar CSV, la vista de importación toma un archivo y `ServicioImportacionPersonal` procesa filas, valida referencias y permite descargar errores y plantilla. El personal (`Personal`) es distinto de las cuentas (`Usuario`).

### Módulo 7 — Cupos

`Cupo` relaciona sector, tipo de comida y cantidad de comensales. **En este ZIP la gestión de cupos está publicada mediante API (`/api/quotas/`), no mediante un controlador HTML privado registrado**. `ServicioCupo` permite buscar, crear, actualizar y dar de baja lógica; `validador_cupo` comprueba sector activo, tipo de comida, cantidad y unicidad. En la creación de solicitudes, `ServicioPedido` consulta/bloquea los cupos y clasifica cada solicitud como Regular o Excepción según la disponibilidad.

### Módulo 8 — Ajustes del sistema

El administrador accede a `/configuracion/` para consultar/actualizar elementos por página, activar mantenimiento y definir el mensaje. El controlador valida los datos y llama a `Paginacion_Service` y `Mantenimiento_Service`, persistidos en entidades de configuración. En `create_app`, un `before_request` comprueba el estado de mantenimiento; si está activo, presenta `mantenimiento.html` con HTTP 503 salvo excepciones (recursos estáticos, login y administrador identificado).


## API HTTP/JSON (módulo 9)

La API comienza en `/api` y define su propio tratamiento de errores HTTP con JSON.

La API REST, desarrollada con **Flask**, permite que las futuras interfaces operativas consuman los datos del sistema mediante peticiones HTTP y respuestas JSON. Está destinada a los roles **Jefe de Servicio**, **Servicio de Alimentación** y **Sector Comedor**; cada operación requiere los permisos correspondientes.

### Autenticación y seguridad

**Flujo general:** el usuario envía email y contraseña; si son válidos, la API genera un token firmado con `itsdangerous`. En las siguientes solicitudes, el cliente envía `Authorization: Bearer <token>`. `@requiere_token` verifica firma, vencimiento y usuario, y guarda la identidad autenticada en `g.usuario`. Luego, `@requiere_permiso_api(...)` comprueba los permisos del rol. Para pedidos también se usa `@requiere_jefe_servicio(...)` para limitar el acceso al sector correspondiente.

**`POST /api/auth/login` — Iniciar sesión**

- **Roles:** usuarios con credenciales válidas; no requiere token previo.
- **Entrada:** JSON con `email` y `password`.
- **Salida:** JSON con `token`, `tipo: "Bearer"` y `expira_en` (3600 segundos); HTTP `200`.
- **Reglas de negocio:** se validan las credenciales y se rechazan cuentas con baja lógica. El token contiene el identificador del usuario.
- **Errores:** `400` si faltan datos o el cuerpo no es válido; `401` ante credenciales inválidas.

**`GET /api/auth/me` — Consultar usuario autenticado**

- **Roles:** cualquier usuario con token válido.
- **Entrada:** token Bearer en el encabezado `Authorization`.
- **Salida:** `id`, `nombre`, `apellido`, `email`, `rol` y `sector_id`; HTTP `200`.
- **Reglas de negocio:** el sector asociado se informa si corresponde al usuario.
- **Errores:** `401` si falta el token, es inválido, expiró o el usuario no está disponible.

**`POST /api/auth/logout` — Cerrar sesión**

- **Roles:** cualquier usuario autenticado.
- **Entrada:** token Bearer.
- **Salida:** mensaje de sesión cerrada; HTTP `200`.
- **Reglas de negocio:** el cliente debe descartar el token. **El servidor no lo revoca**, por lo que un token emitido puede seguir utilizándose hasta su vencimiento.
- **Errores:** `401` ante token ausente o inválido.

### Sectores y datos generales

**`GET /api/sectors/` — Listar sectores**

- **Roles:** usuarios con permiso `sector_index` (sujeto a la configuración de permisos de cada rol).
- **Entrada:** parámetro opcional `estado`, que permite consultar activos o incluir inactivos.
- **Salida:** listado de sectores en JSON; HTTP `200`.
- **Reglas de negocio:** permite consultar los sectores disponibles para operaciones y referencias históricas.
- **Errores:** `401` sin token; `403` sin permiso; los parámetros inválidos dependen de las validaciones del controlador.

**`GET /api/sectors/<id_sector>` — Obtener un sector**

- **Roles:** usuarios con permiso `sector_show`.
- **Entrada:** ID del sector en la URL.
- **Salida:** datos del sector; HTTP `200`.
- **Reglas de negocio:** consulta de un sector particular.
- **Errores:** `401`, `403` y `404` si no existe.


### Personal 

**`GET /api/personal` — Buscar y listar personal**

- **Roles:** usuarios con permiso `personal_index`.
- **Entrada:** filtros de búsqueda y parámetro `pagina`.
- **Salida:** personas en `data`, junto con `pagina`, `paginas` y `total`; HTTP `200`.
- **Reglas de negocio:** los filtros pasan por un validador que contempla restricciones según el usuario. La cantidad por página proviene de los ajustes del sistema.
- **Errores:** `400` por datos inválidos; `401`/`403` por autenticación o permisos.

**`GET /api/personal/<id_personal>` — Consultar una persona**

- **Roles:** permiso `personal_show`.
- **Entrada:** ID de personal.
- **Salida:** ficha de la persona en `data`; HTTP `200`.
- **Reglas de negocio:** `validar_acceso_persona` verifica que el usuario pueda ver esa persona.
- **Errores:** `404` si no existe; `403` si no tiene acceso; `401` sin token válido.

**`GET /api/sectores/<id_sector>/personal` — Listar personal de un sector**

- **Roles:** permiso `personal_index`.
- **Entrada:** ID del sector y paginación.
- **Salida:** listado paginado de personal activo del sector.
- **Reglas de negocio:** se comprueba la existencia del sector y que el usuario tenga acceso a él; un Jefe de Servicio no puede consultar otro sector.
- **Errores:** `403` por sector ajeno; `404` si el sector no existe; `401` sin token válido.

**`POST /api/personal` — Crear personal**

- **Roles:** permiso `personal_new`.
- **Entrada:** JSON con los datos de la persona: DNI, nombre, apellido y las referencias de tipo de personal, menú y sector cuando corresponda.
- **Salida:** ficha de la persona creada; HTTP `201`.
- **Reglas de negocio:** validación de campos y restricciones de gestión según el usuario; los residentes y el personal fijo tienen reglas diferentes de pertenencia sectorial.
- **Errores:** `400` por datos inválidos; posibles conflictos de unicidad; `403` por falta de permiso o sector no permitido.

**`PUT /api/personal/<id_personal>` — Modificar personal**

- **Roles:** permiso `personal_update`.
- **Entrada:** ID y JSON con los campos modificables.
- **Salida:** ficha actualizada; HTTP `200`.
- **Reglas de negocio:** se comprueba que el usuario pueda administrar esa persona y se validan los nuevos datos.
- **Errores:** `400` por datos inválidos; `403` por acceso indebido; `404` si no existe.

**`DELETE /api/personal/<id_personal>` — Desactivar personal**

- **Roles:** permiso `personal_destroy`.
- **Entrada:** ID de la persona.
- **Salida:** mensaje y datos de la persona desactivada; HTTP `200`.
- **Reglas de negocio:** **el controlador realiza desactivación lógica**, no eliminación física, para preservar información relacionada.
- **Errores:** `403` por permisos; `404` si no existe.

**`GET /api/personal/tipos` y `GET /api/personal/menus` — Catálogos**

- **Roles:** permiso `personal_index`.
- **Entrada:** token; sin cuerpo JSON.
- **Salida:** tipos de personal o tipos de menú, respectivamente; HTTP `200`.
- **Reglas de negocio:** consultas de los catálogos que se usan en formularios y pedidos.
- **Errores:** `401` o `403`.

### Pedidos de comidas 

Los endpoints se encuentran en `admin/src/web/api/pedido_api.py`. Las solicitudes se gestionan por **Jefe de Servicio** y el backend obtiene el sector desde el usuario autenticado, sin confiar en un sector enviado por el cliente. El servicio aplica las reglas de personal fijo y residentes, comprueba duplicados y calcula solicitudes **Regulares** o por **Excepción** según los cupos.

**`GET /api/requests` — Listar pedidos**

- **Roles:** Jefe de Servicio, con permiso `pedido_index`.
- **Entrada:** `page`, `sort_by` (por defecto `fecha_inicio`) y `order` (por defecto `asc`).
- **Salida:** `pages`, `current_page`, `total` y `pedidos`; HTTP `200`.
- **Reglas de negocio:** se consultan únicamente los pedidos del sector del Jefe de Servicio identificado por el decorador.
- **Errores:** `400` si un criterio es inválido; `401`/`403` por acceso; `500` ante fallas inesperadas.

**`POST /api/requests` — Crear un pedido**

- **Roles:** Jefe de Servicio, con permiso `pedido_new`.
- **Entrada:** JSON validado por `validar_datos_pedido`, con periodicidad, fechas y solicitudes nominadas por tipo de comida.
- **Salida:** mensaje de confirmación e `id` del pedido creado; HTTP `201`.
- **Reglas de negocio:** sector tomado del usuario; personal fijo del sector o residentes; validación de personas activas; prevención de solicitudes duplicadas; clasificación Regular/Excepción según cupos. El servicio incorpora controles de concurrencia al realizar la operación.
- **Errores:** `400` por datos inválidos; `403` por acceso indebido; `404` por referencias inexistentes; `409` por conflictos de pedido; `500` por error interno.

**`GET /api/requests/<pedido_id>` — Obtener un pedido**

- **Roles:** Jefe de Servicio, con permiso `pedido_show`.
- **Entrada:** ID del pedido.
- **Salida:** representación JSON del pedido; HTTP `200`.
- **Reglas de negocio:** el decorador valida existencia y pertenencia del pedido al sector del usuario.
- **Errores:** `403` si es de otro sector; `404` si no existe; `401` sin token.

**`PUT /api/requests/<pedido_id>` — Modificar un pedido**

- **Roles:** Jefe de Servicio, con permiso `pedido_update`.
- **Entrada:** ID y JSON con los datos actualizados del pedido.
- **Salida:** mensaje y objeto `pedido` actualizado; HTTP `200`.
- **Reglas de negocio:** solo se pueden modificar pedidos que aún se encuentren en un estado modificable; el servicio vuelve a validar las solicitudes y su clasificación según el cupo.
- **Errores:** `400` por datos inválidos; `403` por sector ajeno; `404` por pedido inexistente; `409` si el estado impide modificarlo.

**`DELETE /api/requests/<pedido_id>` — Eliminar un pedido**

- **Roles:** Jefe de Servicio, con permiso `pedido_destroy`.
- **Entrada:** ID del pedido.
- **Salida:** respuesta vacía; HTTP `204`.
- **Reglas de negocio:** el servicio usa `eliminar_log_pedido`; no se permite eliminar un pedido ya autorizado o rechazado.
- **Errores:** `403` por sector ajeno; `404` si no existe; `409` por estado incompatible.

**Flujo de creación:** `POST /api/requests` → comprobación de token/permiso/sector → validación JSON → `ServicioPedido.crear_pedido` → control de personas, fechas, cupos y duplicados → persistencia de pedido y solicitudes → respuesta JSON.

### Autorización de pedidos 

Estos endpoints están definidos en `admin/src/web/api/autorizacion_pedidos_api.py`, para el rol **Servicio de Alimentación**. 

**`GET /api/authorizations` — Listar pedidos para autorización**

- **Roles:** Servicio de Alimentación, permiso `autorizacion_index`.
- **Entrada:** filtros opcionales `fecha_inicio`, `fecha_fin`, `estado`, `tipo_comida`, `tipo_menu`, `sector` y `pagina`; **se exige al menos un filtro**.
- **Salida:** listado de pedidos y sus totales pedidos/autorizados, según el resultado del servicio; HTTP `200`.
- **Reglas de negocio:** permite revisar pedidos por fechas, sector, estado, comidas y menús sin mezclar lo solicitado y lo autorizado.
- **Errores:** `400` si no se proporciona ningún filtro o hay datos inválidos; `401`/`403` por acceso; `500` por error interno.

**`GET /api/authorizations/<pedido_id>` — Ver detalle para autorizar**

- **Roles:** Servicio de Alimentación, permiso `autorizacion_show`.
- **Entrada:** ID del pedido.
- **Salida:** detalle con solicitudes nominadas y cantidades pedidas y autorizadas, discriminadas por comida y menú; HTTP `200`.
- **Reglas de negocio:** consulta previa para decidir qué solicitudes autorizar.
- **Errores:** `404` si no existe; `401`/`403` por acceso.

**`PUT /api/authorizations/<pedido_id>` — Autorizar un pedido**

- **Roles:** Servicio de Alimentación, permiso `autorizacion_update`.
- **Entrada:** ID y JSON con las decisiones de autorización de las solicitudes nominadas.
- **Salida:** resultado actualizado del pedido; HTTP `200`.
- **Reglas de negocio:** `validar_autorizacion` verifica el cuerpo; `ServicioAutorizacion.autorizar_pedido` comprueba las solicitudes y el estado del pedido. La autorización no debe incorporar solicitudes ajenas al pedido original.
- **Errores:** `400` por datos inválidos; `404` por pedido inexistente; `409` por estado incompatible; `401`/`403` por acceso.

**`POST /api/authorizations/<pedido_id>/reject` — Rechazar un pedido**

- **Roles:** Servicio de Alimentación, permiso `autorizacion_reject`.
- **Entrada:** ID y cuerpo JSON para el rechazo, con posibilidad de indicar motivo.
- **Salida:** resultado de la operación; HTTP `200` si es exitosa.
- **Reglas de negocio:** se rechaza el pedido completo y se conserva su información para consulta histórica; el rechazo se valida antes de actualizar el estado.
- **Errores:** `400` por datos inválidos; `404` si no existe; `409` por estado incompatible.

**Flujo de autorización:** `GET /api/authorizations` → `GET /api/authorizations/<id>` → revisión de solicitudes → `PUT /api/authorizations/<id>` para autorizar o `POST /api/authorizations/<id>/reject` para rechazar → actualización del estado y las autorizaciones nominadas.

### Cupos por sector 

**`GET /api/quotas/` — Listar cupos**

- **Roles:** permiso `cupo_index`.
- **Entrada:** filtros de sector/tipo de comida y paginación.
- **Salida:** listado de cupos; HTTP `200`.
- **Reglas de negocio:** cada cupo define cuántas solicitudes se consideran regulares por sector y tipo de comida.
- **Errores:** `401`/`403` por autenticación o permisos; `400` ante datos inválidos.

**`GET /api/quotas/<id_cupo>` — Obtener un cupo**

- **Roles:** permiso `cupo_show`.
- **Entrada:** ID del cupo.
- **Salida:** detalle del cupo; HTTP `200`.
- **Reglas de negocio:** consulta de capacidad configurada.
- **Errores:** `404` si no existe; `401`/`403` por acceso.

**`POST /api/quotas/` — Crear un cupo**

- **Roles:** permiso `cupo_new` (gestión prevista para Servicio de Alimentación).
- **Entrada:** sector, tipo de comida y cantidad.
- **Salida:** cupo creado; respuesta de creación definida por el controlador.
- **Reglas de negocio:** validar datos, sector y unicidad de combinación sector/tipo de comida.
- **Errores:** `400` por datos inválidos; posibles conflictos al duplicar un cupo; `403` sin permiso.

**`PUT /api/quotas/<id_cupo>` — Modificar un cupo**

- **Roles:** permiso `cupo_update`.
- **Entrada:** ID y campos a modificar.
- **Salida:** cupo actualizado.
- **Reglas de negocio:** actualizar cupos sin reescribir retroactivamente las solicitudes ya registradas.
- **Errores:** `400` por datos inválidos; `404` si no existe; `403` sin permiso.

**`DELETE /api/quotas/<id_cupo>` — Dar de baja un cupo**

- **Roles:** permiso `cupo_destroy`.
- **Entrada:** ID del cupo.
- **Salida:** confirmación de baja.
- **Reglas de negocio:** el controlador invoca la baja lógica del cupo, conservando su registro.
- **Errores:** `404` si no existe; `403` sin permiso.

### Consulta de comidas autorizadas 

En `admin/src/web/api/consultas_comidas.py` existe un blueprint con prefijo `/api/authorized-meals`.

**`GET /api/authorized-meals` — Buscar comidas autorizadas**

- **Roles:** permiso `comedor` en el código.
- **Entrada:** filtros de consulta, como fecha y datos de identificación.
- **Salida:** resultados paginados de comidas y personas, según el esquema de serialización usado por el controlador.
- **Reglas de negocio:** sirve de base para verificar qué comidas están autorizadas antes de entregarlas.
- **Errores:** `400` ante valores inválidos; respuestas de error ante fallas de base de datos.

**`GET /api/authorized-meals/sectores` y `GET /api/authorized-meals/tipos-comida` — Datos auxiliares**

- **Roles:** permiso `comedor`.
- **Entrada:** sin cuerpo.
- **Salida:** listados de nombres de sectores o tipos de comida.
- **Reglas de negocio:** facilitan las opciones de filtrado de consultas.
- **Errores:** control de permisos y errores del controlador.

**`GET /api/authorized-meals/<dni>` — Consulta individual**

- **Roles:** permiso `comida`.
- **Entrada:** parámetro numérico de la URL y `fecha` opcional.
- **Salida:** consulta individual de comidas.
- **Reglas de negocio:** usa la fecha actual si no se indica otra.


### Entregas 
 
Estos endpoints están definidos en `admin/src/web/api/api_entregas.py`, bajo el prefijo `/api/deliveries`, para el rol **Sector Comedor** (y **Servicio de Alimentación** para consultas y reportes). Permiten registrar la entrega de una o varias comidas en una misma operación, indicando quién las retira, y evitan que se retire dos veces lo mismo. **Fecha, hora y usuario que entrega los completa siempre el servidor**: el cliente no los envía y, si llegan en el cuerpo, se descartan.

 **`GET /api/deliveries/` — Listar entregas**
 
- **Roles:** Sector Comedor y Servicio de Alimentación, con permiso `delivery_index`.
- **Entrada:** parámetros opcionales `fecha` (formato `AAAA-MM-DD`; por defecto, el día actual), `id_sector`, `tipo_comida_id`, `incluir_anuladas` (`true` para incluir las entregas anuladas), `page` (número de página; por defecto `1`) y `por_pagina` (cantidad de elementos por página; por defecto `25`, máximo `50`).
- **Salida:** `total` (cantidad de entregas que cumplen los filtros), `page` (página actual), `por_pagina` y `entregas`, con los datos de cada entrega, su responsable y las personas incluidas; HTTP `200`.
- **Reglas de negocio:** si no se indica fecha se muestran las entregas del día; los resultados se ordenan por fecha de creación. Los valores de paginación fuera de rango se ajustan: una `page` menor a 1 se toma como 1, y `por_pagina` se limita entre 1 y 50.
- **Errores:** `400` si la fecha tiene un formato inválido; `401`/`403` por acceso.
**`POST /api/deliveries/` — Registrar una entrega**
 
- **Roles:** Sector Comedor, con permiso `delivery_new`.
- **Entrada:** JSON con `personas` (lista de `person_id` de las personas incluidas en el retiro, sin repetidos), `id_tipo_comida` y `responsable` (quién retira: el `person_id` de una de las personas incluidas o, si es un tercero, su DNI, nombre y apellido). El tipo de menú **no se envía**: el servidor lo toma de la solicitud autorizada de cada persona. Ver el detalle en [Ampliaciones de la API](#ampliaciones-de-la-api-etapa-2).
- **Salida:** mensaje de confirmación y `data` con la entrega registrada: fecha y hora, usuario del Sector Comedor que la efectuó, personas incluidas y responsable del retiro; HTTP `201`.
- **Reglas de negocio:**
  - Cada persona incluida debe tener una solicitud **autorizada** para el día de hoy y el tipo de comida indicado, que todavía no haya sido entregada. El menú de cada persona es el de su solicitud.
  - Una entrega tiene un único tipo de comida: para entregar comidas distintas hay que registrar varias entregas.
  - La entrega se registra en una sola operación: se guardan la entrega, las personas y la marca de entrega de cada solicitud, o no se guarda nada.
  - Las solicitudes quedan asociadas a la entrega, lo que impide retirar la misma comida dos veces.
- **Errores:** `400` si falta el responsable en un retiro de varias personas, si su DNI no es válido, si se supera el máximo de personas por entrega o si alguna persona no tiene una solicitud autorizada para esa comida y fecha; `409` si alguna persona ya retiró esa comida; `422` si faltan campos, la lista de personas está vacía o tiene IDs repetidos, o alguna referencia (persona o tipo de comida) no existe; `401`/`403` por acceso. Cuando el error afecta a varias personas, la respuesta las lista a todas (ver [formato de los errores](#formato-de-los-errores-de-entregas)).
**`GET /api/deliveries/<delivery_id>/` — Obtener una entrega**
 
- **Roles:** Sector Comedor y Servicio de Alimentación, con permiso `delivery_show`.
- **Entrada:** ID de la entrega en la URL.
- **Salida:** detalle completo de la entrega; HTTP `200`.
- **Reglas de negocio:** consulta de una entrega registrada.
- **Errores:** `404` si no existe; `401`/`403` por acceso.
**`GET /api/deliveries/summary/` — Resumen de entregas**
 
- **Roles:** Sector Comedor (para ver el total autorizado y entregado durante el día) y Servicio de Alimentación, con permiso `delivery_summary`.
- **Entrada:** parámetros opcionales `fecha` (`AAAA-MM-DD`), `tipo_comida_id` e `id_sector`.
- **Salida:** `data` con `fecha`, `resumen` (una fila por tipo de comida y menú, con `tipo_comida_id`, `tipo_comida`, `tipo_menu_id`, `tipo_menu`, `autorizadas` y `entregadas`), `total_autorizadas` y `total_entregadas`; HTTP `200`.
- **Reglas de negocio:** si no se indica fecha ni tipo de comida, se toma el día actual. Las autorizadas son las solicitudes en estado Autorizado; las entregadas se cuentan **por persona** (una entrega con varias personas suma una por cada una), no por cantidad de entregas. No se consideran registros con borrado lógico.
- **Errores:** `400` si la fecha tiene un formato inválido; `401`/`403` por acceso.
**Flujo de entrega:** `GET /api/authorized-meals` (consultar qué comidas están autorizadas) → `POST /api/deliveries/` → validación de campos, autorización vigente y retiros repetidos → registro de la entrega, de las personas incluidas y de la marca de entrega en cada solicitud → respuesta JSON → `GET /api/deliveries/summary/` para seguir el total autorizado vs. entregado del día.
 

### Resúmenes 

**`GET /api/summaries/requests` — Resumen de pedidos**

- **Roles:** permiso `resumen_comidas`.
- **Entrada:** `fecha_desde`, `fecha_hasta`, `sector`, `tipo_comida`, `tipo_menu` y `agrupar_por` (por defecto `dia`).
- **Salida:** `filtro_aplicado_agrupacion` y `resumen`; HTTP `200`.
- **Reglas de negocio:** agrupa cantidades solicitadas y aplica restricciones según el usuario autenticado en el servicio.
- **Errores:** `400` por parámetros inválidos; `401`/`403` por permisos; `500` por fallas del servidor.

**`GET /api/summaries/authorizations` — Resumen de autorizaciones**

- **Roles:** permiso `resumen_autorizadas`.
- **Entrada:** mismos filtros y agrupamiento.
- **Salida:** datos del resumen de autorizaciones; HTTP `200`.
- **Reglas de negocio:** consolida información autorizada para seguimiento del circuito.
- **Errores:** `400`, `401`, `403` o `500`, según la causa.

**`GET /api/summaries/deliveries — Resumen de entregas` **

  - **Roles:** permiso `resumen_entrega`.
  - **Entrada:** fecha_desde, fecha_hasta, sector, tipo_comida, tipo_menu y agrupar_por (por defecto dia).
  - **Salida:** filtro_aplicado_agrupacion y resumen; HTTP `200`.
  - **Reglas de negocio:** compara el volumen de raciones autorizadas frente a las efectivamente entregadas, calculando diferencias según el agrupamiento.
  - **Errores:** `400` por parámetros inválidos; `401/403` por permisos; `500` por fallas del servidor.



## Ampliaciones de la API (Etapa 2)

Cambios y endpoints nuevos que necesita la aplicación web (el portal en Vue) y que no estaban en la Etapa 1. Todos mantienen los criterios de la API: autenticación por cookie con token CSRF (`401` si falta o es inválido), permisos verificados en el propio endpoint (`403`) y errores con el código HTTP que corresponde. Las rutas son relativas a `/api`.

### Formato de los errores de entregas

Los errores de `/api/deliveries` (y solo los de ese blueprint) responden con el mismo formato que el resto de la API, `{ "error", "detalle" }`, más dos campos opcionales cuando el error afecta a varias personas:

```json
{
  "error": "Conflict",
  "detalle": "error: la persona 40111222 ya retiró su comida para Almuerzo. error: la persona 40222333 ya retiró su comida para Almuerzo.",
  "errores": [
    "error: la persona 40111222 ya retiró su comida para Almuerzo.",
    "error: la persona 40222333 ya retiró su comida para Almuerzo."
  ],
  "errores_por_persona": [
    { "person_id": 1, "mensaje": "error: la persona 40111222 ya retiró su comida para Almuerzo." },
    { "person_id": 2, "mensaje": "error: la persona 40222333 ya retiró su comida para Almuerzo." }
  ]
}
```

- `error`: nombre del error HTTP (`Bad Request`, `Conflict`, `Unprocessable Entity`...). **Cambio:** antes `error` traía el mensaje (a veces una lista).
- `detalle`: el mensaje, siempre como texto. Si hay varias personas, sus mensajes van unidos.
- `errores`: la lista de mensajes, una línea por persona y comida. Solo aparece si hay más de uno.
- `errores_por_persona`: lo mismo, con el `person_id` de la persona a la que corresponde cada mensaje, para que la pantalla lo marque en su ficha. Solo aparece en los `400` y `409` que dependen de personas concretas.
- Los `400` y `409` listan **a todas las personas afectadas** (qué persona y qué comida), no solo a la primera.

### Entregas: cambios

**`POST /api/deliveries/` — Registrar una entrega** *(cambio sobre la Etapa 1)*

- **Roles:** Sector Comedor, permiso `delivery_new`.
- **Entrada:** JSON con:
  - `personas`: lista de `person_id` de las personas que reciben la comida, sin repetidos y hasta `MAX_PERSONAS_POR_ENTREGA` (20 por defecto).
  - `id_tipo_comida`.
  - `responsable`: `{ "person_id": 12 }` (una de las personas incluidas) o `{ "dni": "30111999", "nombre": "Hugo", "apellido": "Godoy" }` (un tercero que no está en la entrega; el DNI son 7 u 8 dígitos y se guarda como texto para no perder ceros).
  - **Ya no se envía el tipo de menú.** El servidor lo toma de la solicitud autorizada de cada persona. Si el cliente manda `id_menu`, `id_sector`, `id_responsable` u otro campo, se ignora. Fecha, hora y usuario los completa el servidor.
- **Salida:** `201` con `mensaje` y `data`: `id`, `usuario_que_entrega`, `id_tipo_comida`, `responsable` (`tipo` `personal` o `tercero`, con `dni`, `nombre`, `apellido` y, si es personal, `person_id`), `personas` (cada una con `person_id`, `dni` como texto, `sector_id`, `nombre`, `apellido` y `menu` `{id, nombre}`), `fecha` (con hora, en formato ISO), `anulada` y `anulada_en`.
- **Reglas de negocio:**
  - El responsable es **obligatorio** si el retiro incluye más de una persona. Con una sola, esa persona es el responsable por defecto.
  - Si el responsable es una persona, tiene que estar entre las incluidas. No se puede mandar `person_id` y datos de tercero a la vez.
  - Cada persona debe tener una solicitud autorizada para hoy y ese tipo de comida, que todavía no se haya entregado.
  - Si falla la validación de **una** persona, no se registra nada y se informa a todas las que fallaron.
  - Todo se registra en una sola transacción. Cada solicitud se marca con un `UPDATE` condicional (solo si sigue sin entregar), así que dos tablets que entregan lo mismo a la vez no generan una entrega doble: la segunda recibe `409`.
- **Errores:** `400` (falta el responsable en un retiro de varias personas, el responsable no está entre las personas incluidas, mezcla de `person_id` y datos de tercero, DNI de tercero inválido, más personas que el máximo, o alguna persona sin solicitud autorizada para esa comida: informa a todas), `409` (alguna persona ya retiró esa comida: informa a todas), `422` (faltan campos, personas que no son una lista de enteros o repetidas, o referencias que no existen), `401`/`403` por acceso.

**`GET /api/deliveries/` — Listar entregas** *(cambio sobre la Etapa 1)*

- **Roles:** Sector Comedor y Servicio de Alimentación, permiso `delivery_index`.
- **Reglas de negocio:**
  - El **Sector Comedor ve solo las entregas que registró él**; el Servicio de Alimentación (reportes) ve todas.
  - Las entregas anuladas no se listan, salvo que se mande `incluir_anuladas=true`.
  - Cada entrega trae `anulada` y `anulada_en`, y sus personas traen el DNI como texto y su `sector_id`.

**`GET /api/deliveries/{delivery_id}/` — Obtener una entrega** *(cambio sobre la Etapa 1)*

- Devuelve el mismo formato que el `POST`. Una entrega anulada sigue disponible, con `anulada: true` y las personas que tenía.

### Entregas: endpoints nuevos

**`POST /api/deliveries/{delivery_id}/cancel/` — Anular una entrega**

- **Roles:** Sector Comedor, permiso `delivery_cancel` (nuevo).
- **Entrada:** el ID de la entrega en la URL. Sin cuerpo.
- **Salida:** `200` con `mensaje` y `data` con la entrega anulada (`anulada: true`, `anulada_en`).
- **Reglas de negocio:**
  - Sirve para corregir una entrega cargada por error, por ejemplo con un DNI equivocado. La entrega **no se borra**: queda marcada como anulada, con quién la anuló y cuándo.
  - Las solicitudes quedan otra vez sin entregar, así que esas comidas se pueden volver a entregar y los resúmenes y reportes dejan de contarlas como entregadas. Las personas que tenía la entrega se guardan en la propia entrega para no perder la trazabilidad.
  - Solo la puede anular **quien la registró**, **el mismo día** y **una sola vez**.
- **Errores:** `403` si la registró otro usuario o falta el permiso, `404` si no existe, `409` si ya estaba anulada o no es de hoy, `401` por acceso.

**`GET /api/deliveries/config/` — Límites para registrar entregas**

- **Roles:** quien puede registrar entregas (permiso `delivery_new`).
- **Salida:** `{ "max_personas": 20 }`, la cantidad máxima de personas por entrega (variable de entorno `MAX_PERSONAS_POR_ENTREGA`). El kiosco la usa para avisar antes de enviar; quien la hace cumplir es siempre el servidor (`400`).

### Consulta de comidas: cambios y endpoints nuevos

**`GET /api/authorized-meals/` y `GET /api/authorized-meals/{person_id}`** *(cambios aditivos)*

- Cada comida del listado suma `persona.id` (el `person_id` que se usa para registrar la entrega), `sector_id` y `menu` (`{id, nombre}`).
- La consulta por persona suma `id_tipo_comida` y `ya_entregada` a cada comida.
- Siguen devolviendo **solo solicitudes autorizadas**, como pide el enunciado.

**`GET /api/meal-requests/` — Solicitudes de comida en cualquier estado** *(nuevo)*

- **Roles:** Sector Comedor y Servicio de Alimentación, permiso `comida_show`.
- **Entrada:** los mismos filtros que `authorized-meals` (`fecha_desde` y `fecha_hasta`, que van juntas, `dni`, `nya`, `sector`, `tipo_comida`, `pagina`) y `estado`: `autorizado`, `confirmado`, `rechazado`, varios separados por coma (`confirmado,rechazado`) o `todos` (valor por defecto). Hay que mandar al menos un filtro.
- **Salida:** la misma estructura paginada que `authorized-meals`. Cada comida trae su `estado` real, `ya_entregada` y `entregada_en` (el momento de la entrega, o `null` si no se entregó).
- **Reglas de negocio:** el kiosco lo usa para distinguir una comida **rechazada** de una **pendiente de autorización** (`confirmado`) o de una que **nunca se pidió** (no aparece), en lugar de decir "no autorizada" para todo. Cada persona tiene a lo sumo una solicitud por fecha y tipo de comida.
- **Errores:** `400` si no hay ningún filtro, si el estado no existe, si falta una de las dos fechas o tienen formato inválido, o si el tipo de comida o el sector no existen; `401`/`403` por acceso.

**`GET /api/authorized-meals/sectores-pendientes` — Sectores con comidas pendientes de entrega** *(nuevo)*

- **Roles:** permiso `comida_index`.
- **Entrada:** `tipo_comida` (obligatorio) y `fecha` (`AAAA-MM-DD`; por defecto, hoy).
- **Salida:** lista de `{ "id", "nombre", "pendientes" }`, de mayor a menor cantidad. Cuenta las solicitudes autorizadas que todavía no se entregaron.
- **Errores:** `400` si falta `tipo_comida` o la fecha es inválida.

### Sesión del Sector Comedor y estado de la API

- **Duración de la sesión.** El kiosco queda con la sesión abierta durante todo un turno, sin pedir el login en cada operación. La sesión (token y cookies) de los usuarios con rol **Sector Comedor** dura **12 horas** (variable `SESION_COMEDOR_HORAS`); la de los demás roles sigue durando 1 hora. `POST /auth/login` y `POST /auth/google` informan la duración real en `expira_en` (segundos).
- **`GET /api/health`** *(nuevo)*: público, responde `200` con `{ "estado": "ok" }`. El kiosco lo consulta cada pocos segundos para avisar si se pierde la conexión con la API. Si el sistema está en mantenimiento responde `503`, como el resto.

### Cambios en el modelo de datos y la configuración

- **Entrega:** el responsable puede ser personal registrado (`id_responsable`) o un tercero (`responsable_dni`, `responsable_nombre`, `responsable_apellido`), uno u otro (restricción `ck_entrega_responsable_xor`). Ya no guarda el menú ni el sector: salen de las solicitudes. Campos nuevos para la anulación: `anulada`, `anulada_en`, `usuario_que_anula` y `personas_anuladas`.
- **Solicitud:** el índice único `uq_solicitud_personal_fecha_tipo_comida` es sobre persona, fecha y tipo de comida (sin el sector) y solo cuenta las solicitudes sin borrado lógico.
- **Permiso nuevo:** `delivery_cancel` (Sector Comedor y Admin). Se crea solo al iniciar la aplicación.
- **Variables de entorno nuevas:** `MAX_PERSONAS_POR_ENTREGA` (por defecto 20) y `SESION_COMEDOR_HORAS` (por defecto 12).
- **Base de datos:** al cambiar las columnas de `Entrega` y el índice de `Solicitud`, una base ya creada hay que recrearla (`flask reset-db`): `create_all` no modifica tablas existentes.
- **Pruebas:** la colección de Postman (75 requests, 163 comprobaciones) y el script que carga sus datos están en `admin/pruebas/entregas/`.

### Autorización de pedidos (Etapa 2)

**`GET /api/authorization-dates` — Fechas con pedidos (nuevo)**

Definido en `admin/src/web/api/api_fechas_autorizacion.py`.

- **Roles:** Servicio de Alimentación, permiso `autorizacion_index`.
- **Entrada:** `fecha_inicio` y `fecha_fin` obligatorias, con formato `AAAA-MM-DD`; filtros opcionales `sector` (id) y `estado` (`confirmado`, `autorizado` o `rechazado`).
- **Salida:** `data`, la lista de las fechas del rango que tienen pedidos, cada una con la cantidad de pedidos `pendientes`, `autorizados` y `rechazados`; los días sin pedidos no aparecen. HTTP `200`.
- **Reglas de negocio:** lo usa el calendario del portal para marcar los días con datos y para saltar al día anterior o siguiente que tenga pedidos, sin traer los pedidos completos. Los conteos se calculan en el backend.
- **Errores:** `400` si falta alguna fecha, no tiene formato `AAAA-MM-DD`, el inicio es posterior al fin, el sector no es un id válido o el estado no existe; `401`/`403` por acceso.

**`GET /api/authorizations` — Listar pedidos para autorización (modificado)**

- **Entrada nueva:** filtro opcional `condicion` (`regular` o `excepcion`): devuelve los pedidos con al menos una solicitud de esa condición.
- **Salida nueva:** cada pedido incluye `ultima_modificacion` y `editable` (ver el detalle).
- **Errores nuevos:** `400` si la condición no es `regular` ni `excepcion`.

**`GET /api/authorizations/<pedido_id>` — Ver detalle para autorizar (modificado)**

- **Salida nueva:** `ultima_modificacion`, la fecha y hora con zona horaria del último cambio del pedido, que se devuelve tal cual en el `PUT`; y `editable`, que es `false` si el pedido es de un día anterior, fue rechazado o tiene comidas entregadas.

**`PUT /api/authorizations/<pedido_id>` — Autorizar o corregir un pedido (modificado)**

- **Roles:** Servicio de Alimentación, permiso `autorizacion_update`.
- **Entrada:** `{"ultima_modificacion": "...", "solicitudes": [{"solicitud_id": 12, "autorizada": true}, ...]}`. `ultima_modificacion` es obligatoria y tiene que ser la que devolvió el detalle.
- **Salida:** el pedido actualizado con sus totales; HTTP `200`.
- **Reglas de negocio:** también corrige un pedido ya autorizado, si es de la fecha actual o futura y no tiene comidas entregadas. Cada solicitud que cambia de estado queda en el historial con el usuario, la fecha y la hora. Las cantidades pedidas no se modifican.
- **Errores:** `400` si falta `ultima_modificacion`, no trae zona horaria o las solicitudes son inválidas o están repetidas; `404` si el pedido no existe; `409` si es de un día anterior, fue rechazado, tiene entregas o cambió desde que se leyó (otro usuario lo modificó); `401`/`403` por acceso.

**`POST /api/authorizations/<pedido_id>/reject` — Rechazar un pedido (modificado)**

- **Roles:** Servicio de Alimentación, permiso `autorizacion_reject`.
- **Entrada:** `{"motivo_rechazo": "..."}`, obligatorio, de hasta 500 caracteres.
- **Salida:** el pedido rechazado; HTTP `200`.
- **Reglas de negocio:** solo se rechazan pedidos confirmados de la fecha actual o futura; el pedido completo queda rechazado con su motivo.
- **Errores:** `400` si falta el motivo, está vacío o supera los 500 caracteres; `404` si no existe; `409` si es de un día anterior o ya fue autorizado o rechazado.

**`POST /api/resident-lunches` — Generar los almuerzos de los residentes (nuevo)**

Definido en `admin/src/web/api/almuerzos_residentes_api.py`; la lógica está en `ServicioAlmuerzosResidentes`.

- **Roles:** Servicio de Alimentación, permiso `almuerzo_residente_new` (nuevo).
- **Entrada:** `{"fecha_inicio": "2026-11-20", "fecha_fin": "2026-11-24", "excluir": [7, 12]}`. `fecha_inicio` es obligatoria; `fecha_fin` es opcional (si falta, se genera un solo día); `excluir` es una lista opcional con los `person_id` de los residentes que no reciben almuerzo.
- **Salida:** HTTP `200` con `generados` (cantidad de almuerzos creados) y `omitidos`, una lista con `person_id`, `nombre`, `apellido`, `fecha`, `motivo` (`excluido`, `ya_generado` o `asignado_en_otro_sector`) y `detalle` (el texto para mostrar).
- **Reglas de negocio:**
  - Genera un almuerzo **ya autorizado**, con tipo de solicitud `Residente`, por cada persona activa de tipo Residente y cada fecha del rango, con el menú de la persona.
  - Los almuerzos van al pedido diario del sector Residentes (el que tiene `es_residentes`). Si el pedido de esa fecha ya existe, solo se agregan los residentes que faltan; si no, se crea ya autorizado.
  - No consume cupos de ningún sector.
  - Omite a los excluidos y a quienes ya tienen el almuerzo de esa fecha en cualquier sector, aunque esté rechazado, porque el índice único de solicitudes no admite otro.
  - Bloquea el sector Residentes mientras genera, así dos generaciones simultáneas no duplican pedidos ni solicitudes.
  - Cada generación queda en el log con el usuario, la fecha y la hora.
- **Errores:** `400` si falta `fecha_inicio`, alguna fecha no tiene formato `AAAA-MM-DD`, el inicio es anterior a hoy o posterior al fin, `excluir` no es una lista de ids válidos, alguno de esos ids no es un residente activo o no existe el sector Residentes; `409` si otra operación asignó almuerzos a los mismos residentes al mismo tiempo; `401`/`403` por acceso; `500` por error interno.

**Fecha actual.** Las reglas que dependen de "hoy" (días anteriores en solo lectura, corrección, rechazo y almuerzos de residentes) toman la fecha de Argentina con `hoy_local()`, no la del servidor, que en Docker corre en UTC. Así, entre las 21 y las 24 h el día en curso se sigue tratando como el actual.

**Cambios en el modelo y los permisos**

- **`historial_autorizaciones`** (tabla nueva, modelo `HistorialAutorizacion`): una fila por cada solicitud que cambia de estado al autorizar o corregir un pedido, con `id_solicitud`, `id_usuario`, `id_estado_anterior`, `id_estado_nuevo` y la fecha y hora en `created_at`.
- **`Sector.es_residentes`**: marca el sector Residentes, que no tiene Jefes de Servicio ni cupos.
- **Tipo de solicitud `Residente`**, además de `Regular` y `Excepcion`.
- **Permiso nuevo:** `almuerzo_residente_new` (Servicio de Alimentación y Admin).

### Exportaciones a CSV

**`GET /api/authorized-meals/` y `GET /api/summaries/*` con `formato=csv` (modificados)**

- **Roles:** los mismos que la consulta en JSON: permiso `comida_show` para `authorized-meals`; `resumen_pedido`, `resumen_autorizacion` y `resumen_entrega` para cada resumen.
- **Entrada:** los mismos filtros que la consulta, más `formato` (`json` por defecto, o `csv`). Para CSV, `fecha_desde` y `fecha_hasta` son obligatorias.
- **Salida:** un archivo para descargar (`text/csv`), separado por punto y coma y con BOM UTF-8 para que lo abra bien una planilla de cálculo. Trae el resultado completo para los filtros, sin paginar.
  - `authorized-meals` (`comidas_autorizadas.csv`): una fila por persona y fecha, con `fecha`, `apellido y nombre`, `DNI`, `sector`, una columna por comida (`desayuno`, `almuerzo`, `merienda` y `cena`, con `Sí` si está autorizada) y `tipo de menú`.
  - `summaries/authorizations` (`resumen_autorizados.csv`): una fila por grupo de `agrupar_por` (`dia`, `semana`, `mes`, `sector`, `tipo_comida`, `tipo_menu` o `tipo_solicitud`), con `regulares`, `excepciones`, `residentes`, `total_solicitudes`, `total_autorizadas` y `diferencia`. Acepta `condicion`: `regulares`, `excepciones`, `residentes` o `todas`.
  - `summaries/requests` y `summaries/deliveries` devuelven `resumen_pedidos.csv` y `resumen_entregas.csv`, con los mismos totales que su respuesta en JSON.
- **Reglas de negocio:** se aplican los mismos filtros, permisos y validaciones que en la consulta en JSON. La pantalla de Autorización los usa en «Exportar CSV», con los filtros que tiene puestos la lista.
- **Errores:** `400` si el formato no es `json` ni `csv`, si se pide CSV sin las dos fechas o si algún filtro es inválido; `401`/`403` por acceso.


### Autenticación: cambios (Etapa 2)

Esta sección **reemplaza** lo dicho en «Autenticación y seguridad» (Etapa 1) sobre el token `Bearer`: la API ya no usa el header `Authorization`.

- **El token viaja en una cookie.** `POST /api/auth/login` y `POST /api/auth/google` ponen el JWT en la cookie `access_token_cookie` (`HttpOnly`, `SameSite=Lax`, ruta `/api/`) y el token CSRF en la cookie `csrf_access_token`. JavaScript no puede leer el JWT, lo que mitiga el robo por XSS. El cliente HTTP del portal manda las cookies con `withCredentials`.
- **Protección CSRF.** Los `POST`, `PUT`, `PATCH` y `DELETE` exigen el header `X-CSRF-TOKEN` con el valor del token CSRF; si falta o no coincide responden `401`. El portal lo toma de `csrf_token`, que devuelven el login y `GET /api/auth/me` (así lo recupera al recargar la página).
- **Duración.** La sesión dura 1 hora, salvo el Sector Comedor (12 horas, ver «Sesión del Sector Comedor y estado de la API»). Las cookies vencen junto con el token.

**`POST /api/auth/login` (modificado)**

- **Salida:** `200` con `data` (`expira_en` en segundos y `usuario`: `id`, `nombre`, `apellido`, `email`, `rol`, `sector_id` y `sector`, el nombre del sector, solo para los Jefes de Servicio) y `csrf_token`. **Ya no devuelve `token` ni `tipo`.**
- **Reglas de negocio:** solo pueden ingresar usuarios activos con rol Jefe de Servicio, Servicio de Alimentación o Sector Comedor.
- **Errores:** `400` si faltan `email` o `password`; `401` si las credenciales no sirven; `403` si la contraseña es correcta pero la cuenta está bloqueada, dada de baja o es de un Administrador (los administradores usan la aplicación privada).

**`POST /api/auth/google` — Iniciar sesión con Google** *(nuevo)*

- **Roles:** no requiere sesión previa, igual que el login.
- **Entrada:** `{ "id_token": "..." }`, el ID token que devuelve Google Identity Services.
- **Salida:** la misma que `POST /api/auth/login`, con las mismas cookies.
- **Reglas de negocio:** el backend verifica el ID token con Google (firma, emisor, audiencia igual al `GOOGLE_CLIENT_ID` configurado y vencimiento) y busca al usuario por el email verificado de la cuenta. Nunca confía en un email enviado por el cliente. No crea usuarios.
- **Errores:** `400` si falta el `id_token`; `401` si es inválido o venció; `403` si el email no corresponde a un usuario activo con un rol habilitado; `503` si el login con Google no está configurado.

**`GET /api/auth/me` (modificado)**

- **Salida:** `data` con los datos del usuario (los mismos que el login, incluido `sector`) y `csrf_token`.
- **Errores:** `401` si falta la cookie, el token es inválido o venció, falta el token CSRF o el usuario ya no está habilitado.

**`POST /api/auth/logout` (modificado)**

- Borra las cookies del JWT y del CSRF. El servidor no revoca el token: una copia sigue siendo válida hasta que venza.

### Configuración del sistema para el portal

**`GET /api/configuracion/` — Parámetros generales** *(nuevo; la Etapa 2 lo llama `GET /api/configuration`)*

- **Roles:** cualquier usuario, **sin autenticación**, para que el portal pueda leerlo antes del login. No devuelve datos sensibles.
- **Entrada:** ninguna.
- **Salida:** `200` con:
  - `elementos_por_pagina`: cantidad de registros por página en los listados.
  - `horarios_comidas`: lista de `{ id, nombre, horario_inicio, horario_fin }` (horas `HH:MM`), uno por desayuno, almuerzo, merienda y cena. El kiosco los usa para determinar la comida en curso.
  - `horario_corte_pedido`: hora (`HH:MM`) límite del día anterior para cargar, modificar o eliminar un pedido.
  - `mantenimiento_activo` y `mensaje_mantenimiento`.
- **Reglas de negocio:** los valores los administra el Administrador desde Ajustes del sistema, en la aplicación privada. El portal lo consulta al iniciar.
- **Errores:** `400` si falta alguna configuración en la base. Mientras el modo mantenimiento está activo, **este endpoint también responde `503`** (con `{ "error": "maintenance_mode", "mensaje": "..." }`), igual que el resto de `/api`.

### Personal: sector actual

Aclaración sobre la Etapa 1 para `GET /api/personal`, `GET /api/personal/<id_personal>` y `GET /api/sectores/<id_sector>/personal`: el personal no tiene asignaciones con fecha. Donde la Etapa 1 habla de la «asignación vigente» en el sector del Jefe de Servicio, se entiende que la persona es de tipo **Personal Fijo y su sector actual es el del Jefe**, o que es de tipo **Residente**.

- `GET /api/sectores/<id_sector>/personal` **no recibe el parámetro `fecha`**: siempre lista el personal activo cuyo sector actual es el indicado.
- Cambiar el sector de una persona no modifica pedidos, autorizaciones ni entregas anteriores.

### Pedidos de comidas: cambios (Etapa 2)

Las rutas están en `admin/src/web/api/pedido_api.py`. Son solo del Jefe de Servicio y el sector sale siempre del usuario autenticado. **Los errores de este blueprint tienen la forma `{ "error": "<mensaje>" }`** (no llevan `detalle`).

**Permiso de operación y período de gracia** *(nuevo)*

Para cargar, modificar o eliminar un pedido hay que abrir el formulario antes del horario de corte y mandar un permiso de un solo uso. El horario de corte es el de `GET /api/configuracion/` (por ejemplo, con corte a las 18:00 el pedido del jueves se puede cargar hasta el miércoles a las 18:00). Si el formulario se abrió antes del corte, se puede guardar hasta **10 minutos después** (período de gracia). La validación se hace en el servidor, con la hora de Argentina.

- **`POST /api/requests/operation-permits`** — pide un permiso.
  - **Roles:** Jefe de Servicio, con permiso `pedido_index` y además el de la operación pedida (`pedido_new`, `pedido_update` o `pedido_destroy`).
  - **Entrada:** `{ "operacion": "crear" | "modificar" | "eliminar", "pedido_id": 7 }`. `pedido_id` es obligatorio para modificar y eliminar, y no se envía al crear.
  - **Salida:** `201` con `token`, `operacion`, `fecha_apertura`, `fecha_corte` y `fecha_vencimiento`.
  - **Errores:** `400` si la operación no es válida o falta o sobra `pedido_id`; `403` si falta el permiso, el usuario no tiene sector o el pedido es de otro sector; `404` si el pedido no existe; `409` si el pedido no está confirmado o ya venció el corte para abrir la operación.
- **`DELETE /api/requests/operation-permits/<token>`** — cancela el permiso cuando el usuario abandona el formulario. Responde `204`; repetirlo no cambia nada. `403` si el permiso es de otro usuario y `404` si no existe.
- El permiso se manda en el header **`X-Pedido-Permiso`** de `POST /api/requests`, `PUT /api/requests/<id>` y `DELETE /api/requests/<id>`. Se consume al guardar, así que no sirve dos veces.
- Errores del permiso al guardar: `403` si no existe, no es del usuario, no corresponde a la operación o al pedido; `409` si ya se usó o cancelaron, si la fecha pedida ya estaba cerrada al abrir el formulario o si terminó el período de gracia; `400` si el rango de fechas no es válido.

**`GET /api/requests/tipos-comida` — Tipos de comida para filtrar** *(nuevo)*

- **Roles:** Jefe de Servicio, permiso `pedido_index`.
- **Salida:** `200` con una lista de `{ "id", "nombre" }`. Le sirve al Jefe para filtrar sus pedidos sin necesitar permisos del Servicio de Alimentación.

**`GET /api/requests` (modificado)**

- **Entrada nueva:** además de `page` y `order`, filtros opcionales `fecha_desde` y `fecha_hasta` (`AAAA-MM-DD`), `tipo_comida` y `tipo_menu` (ids), y `estado` (`confirmado`, `autorizado` o `rechazado`).
- **Errores:** `400` si una fecha no tiene el formato correcto, un id no es un entero positivo o el estado no existe.

**`POST /api/requests` (modificado)**

- **Entrada:** `{ "periodicidad": "diaria" | "semanal" | "mensual", "fecha_inicio": "2026-11-23", "fecha_fin": "2026-11-27", "fechas_excluidas": ["2026-11-25"], "personas_desayuno": [3, 4], "personas_almuerzo": [3], "personas_merienda": [], "personas_cena": [3] }`. `fecha_fin` es opcional (si falta, es un solo día); `fechas_excluidas` es opcional; cada lista `personas_*` contiene `person_id` y puede faltar.
- **Salida:** `201` con `message` y `pedidos`, la lista de los pedidos creados: `{ "id", "fecha" }` por cada día. **Ya no es un único `id`.**
- **Reglas de negocio:**
  - **Un pedido por sector y fecha**, que agrupa las cuatro comidas. Una carga semanal o mensual crea un pedido por cada día del período (menos los excluidos). Si algún día ya tiene pedido, no se registra ninguno.
  - Para agregar comidas o personas a un día que ya tiene pedido se usa `PUT /api/requests/<id>`.
  - No se aceptan fechas pasadas ni personas inactivas ni de Personal Fijo de otro sector. No se repite la combinación persona y comida.
  - **Residentes entre sectores:** no se registra la solicitud de un Residente que ya tiene la misma comida, el mismo día, en un pedido de otro sector.
  - **Regular o Excepción:** para cada fecha y comida, las solicitudes son Regulares en el orden en que figuran en la lista, hasta completar el cupo del sector; las siguientes son Excepción. Si no hay cupo configurado para una comida, la carga se rechaza.
  - Requiere el permiso de operación (`X-Pedido-Permiso`).
- **Errores:** `400` (fechas inválidas o pasadas, personas inválidas, sin cupo configurado, `periodicidad` inválida); `403` (sin permiso o permiso de operación que no corresponde); `409` si alguna fecha ya tiene pedido — el mensaje trae la lista de `{ "fecha", "request_id" }` de los pedidos existentes — o si un Residente ya tiene esa comida en otro sector — el mensaje trae `persona`, `fecha`, `comida` y `sector`; y los `409` del permiso de operación.

**`PUT /api/requests/<id>` (modificado)**

- **Entrada:** la misma que la creación; no se puede cambiar la fecha de un pedido existente.
- **Reglas de negocio:** solo se modifica un pedido en estado confirmado y antes de su corte (con el permiso de operación). Se vuelve a calcular Regular o Excepción según el cupo actual. Las solicitudes que se mantienen conservan su orden de incorporación y las nuevas se agregan al final.
- **Errores:** `400`, `403`, `404`, `409` (estado distinto de confirmado, residente ya asignado en otro sector, o permiso de operación inválido o vencido).

**`DELETE /api/requests/<id>` (modificado)**

- Solo un pedido confirmado y antes de su corte, con el permiso de operación. `204` sin cuerpo; `409` si ya fue autorizado o rechazado.

**`GET /api/requests/<id>` (modificado)**

- El detalle incluye `motivo_rechazo` cuando el pedido fue rechazado (si no, es `null`).

### Cupos: cambios (Etapa 2)

**`PUT /api/quotas/<id_cupo>` (modificado)**

- Se eliminó el error `400` por una cantidad menor a lo ya autorizado o entregado: la modificación solo se aplica a los pedidos que se registren **después** del cambio y no altera pedidos ni entregas existentes.
- **Errores:** `400` si la cantidad no es mayor que cero, el sector no existe o está inactivo, o el tipo de comida no existe; `404` si el cupo no existe; `409` si ya existe otro cupo para el mismo sector y tipo de comida.

**`GET /api/quotas/by-sector` — Cupos agrupados por sector** *(nuevo)*

- **Roles:** Servicio de Alimentación, permiso `cupo_index`. Un Jefe de Servicio recibe `403`.
- **Entrada:** `nombre` (búsqueda por nombre de sector), `sentido` (`asc` o `desc`) y `pagina`. La cantidad por página la define Ajustes del sistema.
- **Salida:** `200` con `data` (una fila por sector: `id_sector`, `sector` y `cupos`, un elemento por tipo de comida con `id_tipo_comida`, `comida`, `id_cupo` y `cantidad`, que son `null` si el sector no tiene cupo para esa comida), más `pagina`, `paginas`, `total` y `por_pagina`.
- **Reglas de negocio:** lo usa la pantalla de Cupos para mostrar y editar de una vez los cuatro cupos de cada sector.

### Resúmenes: condición y evolución (Etapa 2)

**`GET /api/summaries/requests`, `/authorizations` y `/deliveries` (modificados)**

- **Entrada nueva:**
  - `condicion`: `regulares`, `excepciones`, `residentes` o `todas` (por defecto).
  - `estado`: `confirmado`, `autorizado` o `rechazado`.
  - `agrupar_por` acepta ahora también `tipo_solicitud`, además de `dia`, `semana`, `mes`, `sector`, `tipo_comida` y `tipo_menu`.
  - `formato`: `json` (por defecto) o `csv` (ver «Exportaciones a CSV»).
  - Solo en `summaries/requests`: `periodo_por` (`dia`, `semana` o `mes`) devuelve la **evolución** por período de cada grupo, y solo se usa cuando `agrupar_por` es `sector`, `tipo_comida`, `tipo_menu` o `tipo_solicitud`; no está disponible en CSV.
- **Salida:** `filtro_aplicado_agrupacion` (y `filtro_aplicado_periodo` con `periodo_por`) y `resumen`, una fila por grupo con `agrupacion` y los totales separados por condición: `regulares`, `excepciones` y `residentes`.
  - `requests`: `total`.
  - `authorizations`: `total_solicitudes`, `total_autorizadas` y `diferencia` (pedidas menos autorizadas).
  - `deliveries`: `total_autorizadas`, `total_entregadas` y `diferencia` (autorizadas menos entregadas; las entregas anuladas no cuentan).
- **Reglas de negocio:** los almuerzos de residentes generados por el Servicio de Alimentación (sector Residentes) no tienen condición Regular ni Excepción: se informan aparte, en `residentes`. Un Jefe de Servicio que consulta `summaries/requests` queda limitado a su sector.
- **Errores:** `400` si falta una de las dos fechas, el rango está invertido, o `agrupar_por`, `condicion`, `estado`, `periodo_por`, el sector, el tipo de comida o el menú son inválidos. Este blueprint responde los errores `400` como `{ "Error": "<mensaje>" }` (con la clave en mayúscula).

## Instalación y ejecución

Requisitos
- Docker y Docker Compose.
- Puertos locales 5000, 5432 y 5050 disponibles.
Desde la raíz del repositorio: `docker compose up --build`


## Despliegue en Vercel y Neon

Son dos proyectos de Vercel creados desde el mismo repositorio, más una base PostgreSQL en Neon. Cada push a `main` despliega los dos.

1. **Base:** crear un proyecto en Neon y copiar la cadena de conexión directa (sin *connection pooling*).
2. **Backend:** proyecto de Vercel `sistema-hospital-admin` con *Root Directory* `admin` y las variables `DATABASE_URL` (la de Neon), `SECRET_KEY` y `JWT_SECRET_KEY` (dos claves largas y aleatorias distintas).
3. **Portal:** otro proyecto con *Root Directory* `portal`. Si el backend quedó con otro dominio, corregirlo en `portal/vercel.json`.
4. **Google:** agregar el dominio del portal a los orígenes autorizados del Client ID en Google Cloud Console.
5. **Cargar la base**, una sola vez, desde `admin/` con `DATABASE_URL` y `SECRET_KEY` definidas en la terminal: `flask --app wsgi reset-db`. **Borra todos los datos** y carga los de prueba. En producción la app no crea ni modifica tablas al arrancar: si cambian los modelos hay que repetir este paso o modificar las tablas a mano.
6. **Contraseñas:** las de los usuarios de prueba están en el código, que es público. Cambiar las de los administradores apenas se carga la base.

## Entorno de desarrollo con Docker

El proyecto se levanta con Docker Compose. El archivo `compose.yaml`, ubicado en la raíz del repositorio, define tres servicios:

| Servicio  | Contenido                               | Acceso desde la máquina local |
|-----------|-----------------------------------------|-------------------------------|
| `backend` | Aplicación Flask de la carpeta `admin/` | http://localhost:5000         |
| `bd`      | PostgreSQL 16                           | `localhost:5432`              |
| `pgadmin` | pgAdmin 4, cliente web para la base     | http://localhost:5050         |

Todos los comandos de este documento se ejecutan desde la raíz del repositorio. Se requiere Docker con el plugin Compose, que se invoca como `docker compose` (con espacio), no `docker-compose`.

### Resumen

| Acción                                | Comando                                            |
|---------------------------------------|----------------------------------------------------|
| Levantar los contenedores             | `docker compose up`                                |
| Levantar reconstruyendo la imagen     | `docker compose up --build`                        |
| Detener los contenedores              | `docker compose down`                              |
| Eliminar la base de datos y sus datos | `docker compose down -v`                           |
| Ver el estado de los servicios        | `docker compose ps`                                |

### Levantar los contenedores

```bash
docker compose up
```

Inicia la base de datos, espera a que esté lista para aceptar conexiones y luego inicia el backend. También inicia pgAdmin. La terminal queda ocupada mostrando los logs de todos los servicios; `Ctrl+C` los detiene.

Para dejarlos corriendo en segundo plano y recuperar la terminal:

```bash
docker compose up -d
```

### Levantar reconstruyendo la imagen

```bash
docker compose up --build
```

Si se agregaron dependencias, hay que usar --build para que cree las imagenes de nuevo. Chequear si el archivo se cambio con git, suele tirar este error

```
Usage: flask run [OPTIONS]
Try 'flask run --help' for help.

Error: While importing 'src.web', an ImportError was raised:
...
ModuleNotFoundError: No module named 'flask_sqlalchemy_lite'
```

siempre que haya quilombo tirar --build

### Detener los contenedores

```bash
docker compose down
```

Detiene y elimina los contenedores y la red del proyecto. Los datos de la base no se pierden, porque se guardan en un volumen (`pgdata`) que este comando no toca.
Si solo se quiere pausar el trabajo sin eliminar los contenedores:

```bash
docker compose stop     # detiene los contenedores
docker compose start    # vuelve a iniciar los mismos contenedores
```

### Eliminar la base de datos

```bash
docker compose down -v
```

Además de detener y eliminar los contenedores, borra el volumen `pgdata`, donde PostgreSQL guarda toda la información. La operación no se puede deshacer: se pierden todas las tablas y todos los datos cargados.
En el siguiente `docker compose up` se crea una base vacía y la aplicación vuelve a generar las tablas.

### Otros comandos útiles

Estado de los servicios (con `-a` incluye los detenidos):

```bash
docker compose ps
```

Consola SQL dentro del contenedor de la base (`\dt` lista las tablas, `\q` sale):

```bash
docker compose exec bd psql -U admin -d proyecto
```

Terminal dentro del contenedor del backend:

```bash
docker compose exec backend bash
```

### pgAdmin

El servicio `pgadmin` publica la interfaz web de pgAdmin 4 en el puerto `5050` de la máquina local:

http://localhost:5050


