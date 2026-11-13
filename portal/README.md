# organizacion del front

Todo el código va en `portal/src/`. Afuera solo queda config (`vite.config.js`, `package.json`, `Dockerfile`),

```
src/
├── main.js          # arranca la aplicaciion
├── App.vue          # componente raíz
├── api/             # ecliente HTTP (token, URL, errores) + endpoints que usan varios módulos
├── router/          # qué URL muestra qué pantalla y qué roles entran (en Vue: router)
├── stores/          # datos que comparte toda la app: sesión, configuración, mensajes (en Vue: stores)
├── layours/         # la aprte que no cambia: barra + menú, o kiosco (como el layout.html de Jinja)
├── componentes/     # cosas generales: tabla, paginador, carga, diálogo de confirmación
├── utils /          # funciones comunes sin Vue: fechas, validar DNI, constantes
├── recursos/        # imágenes y CSS global
├── views/           # partes sueltas: login, mantenimiento, 404 y asi
└── modules/
    ├── pedidos/       # Jefe de Servicio
    ├── autorizacion/  # Servicio de Alimentación
    ├── entregas/      # Sector Comedor (kiosco)
    └── reportes/      # Servicio de Alimentación
```

Cómo conectar un módulo con la API, la sesión y el layout: ver [GUIA-CLIENTE.md](GUIA-CLIENTE.md).

cada modulo se haria asi

```
modulos/pedidos/
├── rutas.js       # sus rutas, con los roles que pueden entrar
├── servicio.js    # sus llamadas a la API
├── vistas/        # sus pantallas
└── componentes/   # piezas que usa solo este módulo
