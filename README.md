# Grupo 27
### Emilio Jauregui Lorda, Álvaro Francisco Aufmuth, Catalina Brochero, Sebastián Pifarre, Julieta Murias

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
  - [Autorización de pedidos (Etapa 2)](#autorización-de-pedidos-etapa-2)

- [Instalación y ejecución](#instalación-y-ejecución)
- [Entorno de desarrollo con Docker](#entorno-de-desarrollo-con-docker)

## Descripción general

Aplicación para digitalizar el Servicio de Alimentación y Dietética del Hospital Interzonal de Agudos Especializado en Pediatría “Sor María Ludovica” que tiene a su cargo la gestión de las comidas destinadas al personal autorizado de los diferentes sectores/ servicios del hospital.

Distingue cuatro roles: **Administrador, Jefe de Servicio, Servicio de Alimentación y Sector Comedor**. Los pedidos se asocian a personas, fechas, tipos de comida (desayuno, malmuerzo, merienda o cena) y menús (general, vegetariano o celíaco), manteniendo por separado la información solicitada y autorizada.

La **aplicación privada** está hecha con Flask y plantillas Jinja para administración; la **API** expone respuestas JSON para clientes operativos (frontend Vue previsto para la segunda etapa, no incluido en este repositorio). *La Etapa 1 comprende los módulos 1 al 8 de administración y el módulo 9 de API.*

## Tecnologías y arquitectura

- **Backend**: Python, Flask, SQLAlchemy mediante flask-sqlalchemy-lite, PostgreSQL y psycopg.
- **Interfaz privada**: Jinja, HTML/CSS, sesiones del lado del servidor con Flask-Session/Cachelib.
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

`GET /auth/login/` muestra `auth/login.html`; `POST /auth/authenticate` recibe email/contraseña y `check_user` compara con bcrypt el hash de la base. Si son válidos y el usuario está activo se limpia la sesión y se guardan `user_id`, `nombre`, `apellido`, luego se redirige al inicio. `GET /auth/perfil/` muestra el perfil; `POST /auth/logout` limpia la sesión. Flask-Session almacena la sesión en Cachelib, con duración configurada de una hora.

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
- **Entrada:** parámetros opcionales `fecha` (formato `AAAA-MM-DD`; por defecto, el día actual), `id_sector`, `tipo_comida_id`, `page` (número de página; por defecto `1`) y `por_pagina` (cantidad de elementos por página; por defecto `25`, máximo `100`).
- **Salida:** `total` (cantidad de entregas que cumplen los filtros), `page` (página actual), `pages` (cantidad de páginas), `por_pagina` y `entregas`, con los datos de cada entrega, su responsable y las personas incluidas; HTTP `200`.
- **Reglas de negocio:** si no se indica fecha se muestran las entregas del día; los resultados se ordenan por fecha de creación. Los valores de paginación fuera de rango se ajustan: una `page` menor a 1 se toma como 1, y `por_pagina` se limita entre 1 y 50.
- **Errores:** `400` si la fecha tiene un formato inválido; `401`/`403` por acceso.
**`POST /api/deliveries/` — Registrar una entrega**
 
- **Roles:** Sector Comedor, con permiso `delivery_new`.
- **Entrada:** JSON con `personas` (lista de IDs de personal incluidas en el retiro, sin repetidos), `id_tipo_comida`, `id_menu`, `id_responsable` (persona que retira; puede estar entre las incluidas o retirar en representación de otras) e `id_sector`.
- **Salida:** mensaje de confirmación y `data` con la entrega registrada: fecha y hora, usuario del Sector Comedor que la efectuó, personas incluidas y responsable del retiro; HTTP `201`.
- **Reglas de negocio:**
  - Cada persona incluida debe tener una solicitud **autorizada** para el día de hoy, el tipo de comida, el menú y el sector indicados, que todavía no haya sido entregada.
  - Una entrega tiene un único tipo de comida y menú: para entregar combinaciones distintas hay que registrar varias entregas.
  - La entrega se registra en una sola operación: se guardan la entrega, las personas y la marca de entrega de cada solicitud, o no se guarda nada.
  - Las solicitudes quedan asociadas a la entrega, lo que impide retirar la misma comida dos veces.
- **Errores:** `400` si alguna persona no tiene una solicitud autorizada para esa comida y fecha; `409` si alguna persona ya retiró esa comida; `422` si faltan campos, la lista de personas está vacía o tiene IDs repetidos, o alguna referencia (persona, responsable, tipo de comida, menú o sector) no existe; `401`/`403` por acceso.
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

Endpoints nuevos o modificados en la Etapa 2, con el mismo formato que la sección anterior.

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



## Instalación y ejecución

Requisitos
- Docker y Docker Compose.
- Puertos locales 5000, 5432 y 5050 disponibles.
Desde la raíz del repositorio: `docker compose up --build`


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