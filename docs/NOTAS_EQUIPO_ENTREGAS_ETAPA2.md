# Entregas y kiosco (Etapa 2): notas para el equipo

Resumen de lo que cambió en el módulo de entregas y en el kiosco del Sector Comedor, qué tienen que saber quienes tocan código compartido, qué quedó por decidir y qué problemas aparecieron en el camino.
La referencia de los endpoints (formato Roles / Entrada / Salida / Reglas / Errores) está en el `README.md`, sección **Ampliaciones de la API (Etapa 2)**. Este documento es el complemento para el equipo.

## 1. Antes de levantar la rama

| Qué | Por qué |
|---|---|
| **Recrear la base** (`flask reset-db`) | `Entrega` tiene columnas nuevas (`anulada`, `anulada_en`, `usuario_que_anula`, `personas_anuladas`) y cambió el índice único de `Solicitud` (ahora persona + fecha + tipo de comida, sin sector). `create_all` no modifica tablas que ya existen. |
| **Variables de entorno nuevas** (opcionales) | `MAX_PERSONAS_POR_ENTREGA` (20 por defecto) y `SESION_COMEDOR_HORAS` (12 por defecto). |
| **Permiso nuevo** `delivery_cancel` | Se crea solo al iniciar (el seed es idempotente). Lo tienen Sector Comedor y Admin. |
| **Dependencias** | Si falta algún módulo al arrancar (`flask_jwt_extended`, `flask_cors`, `google-auth`), correr `poetry install`: el `.venv` quedó desactualizado en algún momento. |
| **Carpeta `modules/kiosco_entregas/` del portal** | Ya no existe: todo está en `modules/entregas/`. Si alguien editó archivos de la carpeta vieja en su rama, habrá conflicto de merge: resolver con `git rm` de esos archivos. |

## 2. Cambios que pueden afectar a código de otras partes

Hay cambios de comportamiento (no solo agregados). Si alguna parte del portal o de la API depende de esto, hay que adaptarla:

1. **Errores de `/api/deliveries`**: `error` ahora es el *nombre* del error HTTP (`"Conflict"`) y el mensaje va en `detalle`; si hay varias personas se suman `errores` y `errores_por_persona`. Solo afecta a ese blueprint. Antes `error` traía el mensaje (a veces una lista).
2. **`personas[].dni` de una entrega** pasó de número a **texto**.
3. **`POST /deliveries`**: ya no se envían `id_menu`, `id_sector` ni `id_responsable`. Se envía `responsable` (`{person_id}` o `{dni, nombre, apellido}`). Si llegan los campos viejos, se ignoran. Más de `MAX_PERSONAS_POR_ENTREGA` personas da `400`.
4. **`GET /deliveries`**: el **Sector Comedor ve solo las entregas que registró él**; Servicio de Alimentación ve todas. Las anuladas no se listan salvo `incluir_anuladas=true`.
5. **Resumen de entregas** (`/deliveries/summary`): las entregadas se cuentan **desde las solicitudes** que tienen `id_entrega`, por persona. Una entrega anulada deja de contar (las solicitudes vuelven a quedar sin entregar).
6. **Sesión del Sector Comedor: 12 h** (token y cookies). Los demás roles siguen en 1 h. `expira_en` del login informa la duración real.
7. **"Hoy" en hora local (Buenos Aires)** en entregas, en `GET /authorized-meals/{person_id}` y en `sectores-pendientes`. Ver §5: el resto del proyecto todavía no lo usa.
8. **Fechas que devuelve `Entrega.to_dict()`** (`fecha`, `anulada_en`) y `entregada_en` salen en hora local con offset (`2026-11-19T08:01:48-03:00`), no en UTC.
9. **Tabla `entregas_personas` eliminada**: las personas de una entrega salen de las solicitudes (`Entrega.solicitudes`).

## 3. Utilidades nuevas

### Backend

| Dónde | Qué hace |
|---|---|
| `core/utils/hora_local.py` | `ahora_local()`, `hoy_local()`, `a_hora_local(momento)`, `ZONA_LOCAL` / `NOMBRE_ZONA_LOCAL`. **Usar en lugar de `date.today()` / `datetime.now()`**, que dependen de la zona del servidor (en Docker suele ser UTC). |
| `ComidasService.buscar_solicitudes(estados, ...)` | Búsqueda general de solicitudes en cualquier estado. `buscar_autorizadas` ahora la llama con `("autorizado",)`. |
| `ComidasService.pendientes_por_sector(fecha, tipo_comida)` | Cuenta comidas autorizadas sin entregar por sector. |
| `consultas_comidas.formatear_comida(solicitud, personal)` | Arma cada comida de los listados; la usan `authorized-meals` y `meal-requests` para responder igual. |
| `auth.duracion_de_sesion(usuario)` | Duración del token según el rol (la usa `crear_token`). |
| `validador_entregas.con_personas_afectadas(error, afectadas)` | Adjunta a un 400/409 las personas afectadas; `responder_error` las informa en `errores_por_persona`. |
| `Entrega.personas_actuales()` | Personas de la entrega, en formato simple (sirve para guardar en JSON). |
| `servicio_entregas.anular_entrega(entrega, id_usuario)` | Anula con `UPDATE` condicional y libera las solicitudes, en una transacción. |
| `api_entregas.ve_todas_las_entregas()` | Ahora lee el rol del usuario del token (antes leía la sesión y nunca se usaba). |

### Portal

| Dónde | Qué hace |
|---|---|
| `utils/formatos.js` | `formatoDni` (`40.111.222`), `iniciales`, `normalizarTexto` (minúsculas y sin tildes). |
| `utils/comidas.js` | `comidaConCantidad("Almuerzo", 2)` → `"almuerzos"`. |
| `utils/fechas.js` | `ZONA_HORARIA`, `hoyLocal()` (hoy según el hospital, `AAAA-MM-DD`) y `horaLocal(iso)` (hora de Buenos Aires). `hoy()` y `fechaHora()` **no se tocaron** y siguen usando la zona del dispositivo. |
| `components/IconoLinea.vue` | Íconos nuevos: `check`, `cerrar`, `menos`, `mas`, `alerta`, `caja`, `sector`, `numeral`, `texto`, `usuario-mas`, `flecha-izq`, `sin-conexion`, `hoja`, `sin-tacc`. |
| `api/cliente.js` | El error que reciben las vistas suma `errores` (lista de mensajes) y `erroresPorPersona` (`[{person_id, mensaje}]`), ambos `null` si no hay. Es aditivo. |
| `recursos/estilos/base.css` | Regla global `prefers-reduced-motion` (la pide `GUIA-CSS.md`): apaga animaciones y transiciones para quien lo tenga activado. |
| `router/index.js` | Se suma `rutasEntregas` en el primer nivel (el kiosco tiene su propio layout, fuera de `LayoutPrincipal`). |

## 4. Campos nuevos o cambiados en las respuestas

| Endpoint | Campos |
|---|---|
| `GET /authorized-meals/` (cada comida) | **Nuevos:** `menu` `{id, nombre}`, `sector_id`, `persona.id` (el `person_id`). Sigue devolviendo solo autorizadas. |
| `GET /authorized-meals/{person_id}` | **Nuevos:** `id_tipo_comida`, `ya_entregada`. |
| `GET /meal-requests/` (**nuevo**) | Igual que `authorized-meals`, con `estado` real (`autorizado`, `confirmado`, `rechazado`) y `entregada_en` (ISO con hora, o `null`). Filtro `estado` (uno, varios con coma, o `todos`). |
| `Entrega` (POST, GET lista y GET detalle) | **Nuevos:** `anulada`, `anulada_en`. **Cambios:** `fecha` en hora local con offset; `personas[].dni` como texto; `personas[].sector_id` nuevo. |
| Errores `400`/`409` de entregas | **Nuevos:** `detalle`, `errores`, `errores_por_persona`. **Cambio:** `error` es el nombre del error. |
| `POST /auth/login` y `/auth/google` | `expira_en` refleja la duración real según el rol. |

### Endpoints nuevos

| Endpoint | Para qué |
|---|---|
| `POST /deliveries/{id}/cancel/` | Anular una entrega (solo quien la registró, el mismo día, una vez). No la borra: queda marcada y las comidas vuelven a quedar pendientes. |
| `GET /deliveries/config/` | Devuelve `{max_personas}`. |
| `GET /meal-requests/` | Solicitudes en cualquier estado (ver arriba). |
| `GET /authorized-meals/sectores-pendientes` | Sectores con comidas autorizadas sin entregar, de mayor a menor. |
| `GET /health` | Público. El kiosco lo consulta para detectar que se perdió la conexión. |

## 5. Para discutir con el equipo

### Decisiones de diseño
1. **Sesión de 12 h para el Sector Comedor.** El kiosco no tiene que pedir login en cada operación durante un turno, pero un token robado vale más tiempo. ¿Se acepta, o preferimos un mecanismo de renovación?
2. **Anulación de entregas.** Hoy: solo la anula quien la registró, el mismo día, una vez, sin motivo. ¿Alcanza? ¿Puede anular cualquier usuario del Comedor del turno? ¿Queremos un campo "motivo"?
3. **Qué ve cada rol.** El Comedor ve solo sus entregas (interpretamos "consultas propias" del enunciado). ¿Es lo que querían, o "las del turno" son todas las del Comedor?
4. **Estados en el kiosco.** Solo se dice "No autorizada" si hubo una solicitud rechazada. Si está pendiente de revisión se dice "Por autorizar", y si no hay solicitud, "Sin pedido".
5. **Resumen sin fecha.** `GET /deliveries/summary?tipo_comida_id=2` (sin `fecha`) cuenta **todos los días**; solo sin `fecha` ni `tipo_comida_id` usa hoy. Es lo que documenta el README, pero es fácil equivocarse. ¿Que use hoy siempre que no haya `fecha`?
6. **Tope de personas por entrega.** El servidor lo hace cumplir (`MAX_PERSONAS_POR_ENTREGA`). ¿Es 20 el valor correcto?

### Pendientes que dependen de otras partes
7. **`GET /api/configuration`** (horarios de comida, horario de corte, mantenimiento, registros por página) **no existe**. El archivo `web/api/configuraciones.py` no está registrado en `web/api/init.py`, su prefijo es `/api/configuracion` (el enunciado dice `/api/configuration`), tiene la clave `horarios__comidas` con doble guion bajo, y el chequeo de mantenimiento la exime por la ruta escrita a mano. Mientras tanto el kiosco usa los horarios fijos de `utils/comidas.js`. ¿Quién lo hace?
8. **Validación de horarios de comida** (consulta con el ayudante #13): que no se superpongan y que estén en orden, con mensaje claro. ¿Quién la implementa y dónde?
9. **Cuando exista el endpoint de configuración,** hay que leer de ahí los horarios y el tope de personas en el kiosco.
10. **Unificar la hora local en el resto del proyecto.** Solo el módulo de entregas usa `hoy_local()`. Siguen usando la zona del servidor (en Docker, UTC): `servicio_autorizacion.py:551`, `servicio_pedidos.py:326` y `:537`, `validador_autorizacion_pedidos.py:117`, `validador_pedido.py:46`, `validador_almuerzos_residentes.py:38`, `service_configuraciones.py:149` (`datetime.now().time()`), y el seed. Entre las 21:00 y las 24:00 hora argentina el servidor cree que ya es "mañana". `en_horario_de_corte` ya usa Buenos Aires.
11. **`utils/fechas.js: fechaHora()`** muestra la hora según el dispositivo; `horaLocal()` (nueva) usa siempre la de Buenos Aires. Si queremos el mismo criterio, basta agregar `timeZone: ZONA_HORARIA`.
12. **`Pedido.fecha_inicio`** es un `DateTime` sin zona con `default=func.now()`: conviene revisar qué día queda guardado cerca de medianoche.

### De la entrega
13. **Versionado:** falta el tag de la etapa 2 (`v2.x.x`, versionado semántico).
14. **Pruebas del portal.** Hay 11 tests del kiosco (flujo completo, anulación, hora local), pero están **fuera del repo**: el portal no tiene un runner de tests. ¿Agregamos `vitest` + `@vue/test-utils` al `package.json`?
15. **Prueba integrada.** El portal y la API **nunca se corrieron juntos**: el front se probó contra una API simulada y la API contra Postman. Antes de entregar conviene un recorrido completo con `docker compose up` (login como Comedor → buscar → entregar → anular) y mirar el kiosco en una tablet en horizontal y vertical.
16. **CSS repetido:** el color del ícono de cada comida (`.comida-desayuno :deep(svg)` y sus tres hermanas) se repite en cinco componentes del kiosco. Se resuelve con un componente `IconoComida` o una regla en `base.css`.

## 6. Problemas encontrados en el camino

### Ya corregidos
- **`ve_todas_las_entregas()`** existía pero no se usaba, y leía el rol de la sesión vieja en vez del token. Ahora se usa para el alcance del listado.
- **`cliente.js` perdía las listas de errores:** ante un `400`/`409` con lista, el usuario veía "Ocurrió un error inesperado". Ahora los mensajes llegan completos.
- **`strict_slashes`** se configuraba después de registrar los blueprints, así que no tenía efecto: una URL sin barra final daba un `308` con el host interno del proxy (`backend:5000`). Ya está antes del registro.
- **Esquema `ComidaAutorizadaSchema`** usaba `attribute="Solicitud.…"` y Marshmallow descartaba esos campos. Ya está corregido.
- **Tabla `entregas_personas`** era redundante con `Solicitud.id_entrega`: eliminada.
- **DNI como número** en `Entrega.to_dict()`: ahora texto.
- **README de Entregas desactualizado:** el `POST` seguía pidiendo `id_menu` e `id_sector`, el listado decía "máximo 100" (es 50) y devolvía un campo `pages` que no existe.
- **Entrega doble por concurrencia:** dos tablets podían entregar lo mismo a la vez. Ahora cada solicitud se marca con un `UPDATE` condicional (`id_entrega IS NULL`) y la segunda recibe `409`.
- **Una rama desactualizada revirtió los cambios** de la Etapa 1 al mergear. Se recuperó, pero conviene actualizar la rama antes de mergear.

### Sin resolver (ver §5)
- `GET /api/configuration` no registrado y con prefijo/clave erróneos (punto 7).
- `date.today()` / `datetime.now()` en el resto del proyecto (punto 10).
- Hora de `fechaHora()` según el dispositivo (punto 11).
- Una base nueva trae del **seed** solicitudes y entregas de hoy, que se mezclan con los datos de cualquier prueba (por ejemplo, chocan con el índice único de solicitudes). El fixture de Postman las limpia antes de correr.

## 7. Pruebas

| Qué | Resultado |
|---|---|
| Colección de Postman (`admin/pruebas/entregas/`) | 75 requests, **163 comprobaciones, 0 fallas**, contra Postgres 16 real. |
| Tests del kiosco (portal) | 11 pasan, también con el dispositivo configurado en otra zona horaria. |
| `vite build`, ESLint, oxlint, Prettier | Pasan. |
| **Sin probar** | El portal en un navegador real y en una tablet; la integración portal + API; el `POST /deliveries` desde el portal contra Postgres. |

Cómo correr la colección: ver `admin/pruebas/entregas/README.md` (hay que cargar los datos de prueba antes de cada corrida, porque la colección crea y anula entregas).
