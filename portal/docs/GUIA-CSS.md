# Guía visual del Sistema de Alimentación (para pasarle a Claude)

> **Para el equipo.** Cada vez que le pidas a Claude CSS o maquetado, del portal (Vue) o de la app privada (Flask), pasale este archivo. Por ejemplo: *"Leé `GUIA-CSS.md` y maquetá la pantalla Pedidos del día siguiendo la guía"*. Si podés, adjuntale también la página del PDF de esa pantalla (el índice está en la sección 15). Si ves algo del dummy que no figura acá, agregalo a la guía para que la próxima vez salga bien.

---

## 0. Instrucciones para Claude

1. **Esta guía es la especificación visual.** Sale de `propuestas-diseno/Sistema_de_Alimentacion_dummy.html` (prototipo navegable v3) y de `propuestas-diseno/Maquetas_v3_Sistema_de_Alimentacion-1.pdf`. Si el código existente no coincide con esta guía, manda la guía. Si la guía no coincide con el dummy, manda el dummy, y en particular la capa *"v3 · rework"* del final de su `<style>`, que pisa a todo lo anterior.
2. **Del dummy no copies** el riel marino lateral (`.rail`, `.topbar`): la v3 los oculta y los reemplaza por la barra celeste de arriba. Tampoco copies lo que es solo del prototipo: `.demo-fab`, `.demo-panel`, `.proto-tag`, `.demo-users` y `.dni-try`.
3. **Antes de escribir CSS, leé** `code/portal/src/recursos/estilos/base.css` (portal) o `code/admin/static/estilos.css` (app privada). Reutilizá las clases y variables que ya existen y no las dupliques.
4. **Todo color, sombra y radio sale de una variable** (`var(--…)`). En los componentes no se escriben valores hex: cada color de esta guía tiene su variable en la sección 3. La única excepción es la portada del login, que es fija y trae su propio fondo.
5. **Los nombres de clases y variables van en español**, como el resto del proyecto (`.boton-primario`, `--texto-suave`). La sección 14 da equivalencias para las clases del dummy.
6. **Lo global va en `base.css`** (botones, campos, pastillas, tarjetas, tablas, avisos). Lo que es propio de una pantalla va en el `<style scoped>` de su `.vue`. Los componentes no redefinen tokens.
7. **No agregues frameworks CSS** (ni Bootstrap ni Tailwind) **ni librerías de íconos.** Los íconos son de trazo y están en `componentes/IconoLinea.vue`.
8. Al terminar, recorré el **checklist de la sección 13**.

---

## 1. La idea en una frase

Es la app privada que el personal ya conoce (barra celeste con el logo, azul marino, fondo agua y estados como pastilla) llevada a un sistema con **profundidad**: tarjetas blancas con sombra en dos capas, encabezados con un ícono en un cuadrado y título expandido, tablas con encabezado marino, **un color por comida** y el **halo** del logo como indicador de cupos.

## 2. Qué significa cada color

| Color | Se usa para | No se usa para |
|---|---|---|
| **Celeste de la barra** `#61ADC1` | La barra superior, el kiosco y la portada del login | Texto: el blanco sobre celeste no llega al contraste mínimo (2,5:1) |
| **Marino / tinta** `#1E3A5F` / `#0D2A47` | Botón principal, encabezados de tabla, elementos seleccionados, texto | Decoración |
| **Datos** `#16789E` | Progreso, cupos (el halo), enlaces, el estado "Por revisar", el foco | Botones de acción |
| **Ámbar** `#D9861A` | **Solo** excepciones (lo que supera el cupo), el horario de corte y los contadores | Advertencias genéricas |
| **Verde y rojo** | **Solo** estados: autorizado/entregado y rechazado/error | Botones de "Guardar" o decoración |
| **Color de comida** (desayuno, almuerzo, merienda, cena) | Identificar la comida: su ícono y el fondo suave de su tarjeta | Estados |
| **Vegetariano (verde) y celíaco (violeta)** | Etiqueta del menú, siempre con ícono y palabra | Cualquier otra cosa |

---

## 3. Tokens

Este bloque es el `:root` completo. Respeta los nombres que ya tiene `base.css` (`--barra`, `--marino`, `--texto-suave`, `--radio-chico`, `--revisar`…), corrige sus valores según el dummy y agrega los que faltan. En la app privada se copia igual al principio de `admin/static/estilos.css`.

```css
:root {
  /* ---------- base institucional (igual en los dos temas) ---------- */
  --barra: #61adc1;
  --barra-2: #4c9db4;            /* fin del degradé de la barra */
  --barra-texto: #0d2a47;        /* todo lo que va sobre la barra */
  --barra-texto-suave: #4a6572;  /* texto secundario en los chips blancos de la barra */
  --marino: #1e3a5f;
  --tinta: #0d2a47;
  --agua: #e7f2f3;
  --celeste: #5db2ca;            /* disco del logo: indicador de pestaña, barra de los avisos, línea de tiempo */

  /* ---------- superficies ---------- */
  --fondo: var(--agua);
  --fondo-hero: #cbe6ee;         /* arriba de la banda del encabezado */
  --superficie: #ffffff;
  --superficie-suave: #f6f9fa;   /* pies de tarjeta, encabezado de planilla, teclas de función */
  --hundido: #e6eef1;            /* fondo del segmentado, pista del halo, esqueletos */
  --borde: #d9e4e9;
  --borde-fuerte: #c3d4db;       /* campos, botones secundarios, casillas */
  --velo: rgb(9 27 45 / 46%);    /* detrás de diálogos y paneles */

  /* ---------- texto ---------- */
  --texto: var(--tinta);
  --texto-suave: #3b566b;        /* bajadas, etiquetas: 7,7:1 sobre blanco */
  --texto-tenue: #5e7788;        /* datos secundarios: 4,7:1 sobre blanco; solo sobre --superficie */
  --enlace: var(--datos);

  /* ---------- datos, progreso y selección ---------- */
  --datos: #16789e;
  --datos-fondo: #d2e9f2;
  --celeste-fondo: #dff0f6;
  --activo: #0d2a47;             /* relleno de lo seleccionado: día, casilla, celda marcada */
  --sobre-activo: #ffffff;
  --foco-borde: #16789e;
  --foco: 0 0 0 4px color-mix(in srgb, var(--datos) 18%, transparent);

  /* ---------- estados: color (texto e ícono), -fondo (pastilla) y -solido (rellenos) ---------- */
  --revisar: var(--datos);
  --revisar-fondo: var(--datos-fondo);
  --autorizado: #0f5e3b;  --autorizado-fondo: #ddf2e7;  --autorizado-solido: #1d8757;
  --rechazado: #9b2620;   --rechazado-fondo: #fbe5e3;   --rechazado-solido: #c7372f;
  --excepcion: #8a4d00;   --excepcion-fondo: #fcefd9;   --excepcion-solido: #d9861a;

  /* ---------- un color por comida ---------- */
  --desayuno: #e2713f;  --desayuno-fondo: #fdeadf;
  --almuerzo: #1a86ae;  --almuerzo-fondo: #dceff7;
  --merienda: #4e9532;  --merienda-fondo: #e4f2da;
  --cena: #5457c2;      --cena-fondo: #e6e6fa;

  /* ---------- menús ---------- */
  --vegetariano: #3a8a3a;  --vegetariano-fondo: #e2f1df;
  --celiaco: #8a3da2;      --celiaco-fondo: #f2e5f7;
  /* el menú general usa --hundido y --texto-suave */

  /* ---------- tablas y gráficos ---------- */
  --encabezado-tabla: var(--marino);
  --encabezado-tabla-texto: #eaf4f8;
  --graf-pedidas: #b8d6e3;
  --graf-autorizadas: #3e9bc0;
  --graf-entregadas: #0d2a47;

  /* ---------- degradés (van en `background`, no en `background-color`) ---------- */
  --primario: linear-gradient(180deg, #24496f, #0d2a47);
  --primario-hover: linear-gradient(180deg, #2c5682, #133658);
  --contador: linear-gradient(180deg, #f2a33a, #d9861a);   /* números de las pestañas */
  --sobre-contador: #1d1202;                               /* texto o ícono sobre ámbar */
  --degrade-icono: linear-gradient(140deg, #6fbbcf 0%, #2f86a2 55%, #1e3a5f 130%);  /* cuadro del encabezado */
  --degrade-hoy: linear-gradient(150deg, #5db2ca, #1e3a5f);   /* caja de fecha de hoy, paso actual del kiosco */
  --degrade-avatar: linear-gradient(135deg, #61adc1, #2d7f9a); /* avatar del chip de usuario */

  /* ---------- forma ---------- */
  --radio-control: 10px;   /* campos */
  --radio-chico: 12px;     /* botones, avisos, celdas */
  --radio: 18px;           /* tarjetas chicas: indicadores, comidas, cupos */
  --radio-hoja: 20px;      /* tarjeta principal de la pantalla y diálogos */
  --radio-grande: 24px;    /* tarjeta del login y bandeja del kiosco */

  /* ---------- profundidad ---------- */
  --sombra-suave: 0 1px 2px rgb(13 42 71 / 6%);
  --sombra: 0 1px 2px rgb(22 61 80 / 7%), 0 10px 28px -14px rgb(22 61 80 / 32%);
  --sombra-alta: 0 2px 4px rgb(22 61 80 / 8%), 0 22px 44px -18px rgb(22 61 80 / 42%);
  --sombra-flotante: 0 14px 34px -14px rgb(13 42 71 / 30%), 0 2px 6px rgb(13 42 71 / 5%);
  --sombra-modal: 0 40px 90px -24px rgb(9 27 45 / 50%);
  --sombra-boton: 0 10px 20px -12px rgb(13 42 71 / 85%), inset 0 1px 0 rgb(255 255 255 / 14%);
  --sombra-boton-sec: 0 2px 6px -4px rgb(22 61 80 / 40%);

  /* ---------- tipografía y movimiento ---------- */
  --fuente: 'Encode Sans', ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, Arial, sans-serif;
  --suave: cubic-bezier(0.2, 0.7, 0.2, 1);
  --resorte: cubic-bezier(0.34, 1.4, 0.64, 1);

  color-scheme: light;
}

/* Modo oscuro: lo activa data-tema="oscuro" en <html> (ya lo hace index.html). */
:root[data-tema='oscuro'] {
  --fondo: #0b1a28;
  --fondo-hero: #123a4c;
  --superficie: #102236;
  --superficie-suave: #0e1f31;
  --hundido: #0b1b2b;
  --borde: #1e3650;
  --borde-fuerte: #2a4865;
  --velo: rgb(0 0 0 / 60%);

  --texto: #e4eef3;
  --texto-suave: #a7beca;
  --texto-tenue: #82a0b0;

  --datos: #63bcde;
  --datos-fondo: #153a4d;
  --celeste-fondo: #133a4e;
  --activo: #8ed3ea;
  --sobre-activo: #062033;
  --foco-borde: #8ed3ea;

  --autorizado: #8fe2bc;  --autorizado-fondo: #11362a;  --autorizado-solido: #47c28b;
  --rechazado: #f7a49d;   --rechazado-fondo: #3e1a1a;   --rechazado-solido: #f06a5f;
  --excepcion: #f6c67e;   --excepcion-fondo: #3a2a12;   --excepcion-solido: #f0a53a;

  --desayuno: #f2996d;  --desayuno-fondo: #3a2318;
  --almuerzo: #5dbbe0;  --almuerzo-fondo: #123447;
  --merienda: #86c76a;  --merienda-fondo: #1b3317;
  --cena: #9a9df0;      --cena-fondo: #24244a;

  --vegetariano: #73c873;  --vegetariano-fondo: #16361a;
  --celiaco: #cc92e4;      --celiaco-fondo: #2f1a3a;

  --encabezado-tabla: #17324e;
  --encabezado-tabla-texto: #dcebf2;
  --graf-pedidas: #2c4d66;
  --graf-entregadas: #a9e0f2;

  --sombra: 0 1px 2px rgb(0 0 0 / 40%), 0 12px 30px -14px rgb(0 0 0 / 70%);
  --sombra-alta: 0 2px 4px rgb(0 0 0 / 40%), 0 22px 44px -18px rgb(0 0 0 / 80%);

  color-scheme: dark;
}
```

La barra celeste, `--barra-texto`, `--tinta` y el degradé `--primario` **no cambian** en modo oscuro.

---

## 4. Tipografía

**Encode Sans variable**, con ejes de ancho (`wdth` 75–125 %) y de peso (100–900). Sin el eje de ancho, `font-stretch` no hace nada y los títulos no se ven expandidos, así que conviene revisar que la fuente cargada lo tenga. Hoy `portal/index.html` la trae de Google Fonts con `wdth,wght@75..125,100..900`. Para no depender de la red del hospital se puede alojar como `.woff2` en `recursos/`.

| Uso | Tamaño | Peso | Ancho (`font-stretch`) | Otros |
|---|---|---|---|---|
| Texto base (`body`) | 15,5 px (15 en celular) | 400 | 100 % | `line-height: 1.5`, `-webkit-font-smoothing: antialiased` |
| Título de pantalla (h1) | 34 px (26 en celular) | 780 | 125 % | `line-height: 1.08`, `letter-spacing: -0.022em`, `text-wrap: balance` |
| Título de sección (h2) | 20 px | 740 | 118 % | `line-height: 1.2` |
| Subtítulo (h3, título de tarjeta) | 17 px | 720 | 115 % | `line-height: 1.25` |
| Bajada debajo del título | 16 px | 400 | — | `--texto-suave`, `max-width: 70ch` |
| Etiqueta de campo | 13,5 px | 620 | — | `--texto-suave` |
| Encabezado de tabla | 12,5 px | 650 | 108 % | `letter-spacing: 0.03em` |
| Texto chico / mínimo | 13,5 / 12,5 px | — | — | |
| Número grande (indicadores) | 34 px | 750 | 120 % | tabular |
| Botón | 15 px | 620 | — | |

- **Números tabulares** (`font-variant-numeric: tabular-nums`, la clase `.numeros` del proyecto) en todo DNI, hora, total, cupo y fecha.
- **Formatos:** DNI con puntos (`40.111.222`), horas en 24 h (`12:41`), miles con punto (`1.848`), fechas `dd/mm/aaaa` y días como `miércoles 28/10/2026`.
- Los pesos van de 560 a 780. No uses menos de 500, salvo en los placeholders.
- El ancho expandido (110–125 %) se reserva para títulos, números grandes y la marca. El texto corrido va siempre al 100 %.

## 5. Espaciado, sombras y movimiento

- **Espaciado** en múltiplos de 2 y 4. Los valores que más se repiten son 6, 8, 10, 12, 14, 16, 18, 22 y 26 px. Entre bloques de una pantalla van **26 px** (`gap` de `.contenido`), y el relleno interior de las tarjetas es de **22 px** a los costados.
- **Sombras:** usá `--sombra` para tarjetas y hojas, `--sombra-alta` para la tarjeta del login, `--sombra-flotante` para menús, calendario y tooltips, y `--sombra-modal` para diálogos, paneles y avisos flotantes. **Siempre en dos capas** (una corta y nítida y otra larga y difusa).
- **Bordes de tarjetas:** `1px solid color-mix(in srgb, var(--borde) 60%, transparent)`, casi invisibles. La profundidad la da la sombra, no el borde.
- **Movimiento:**
  - Hover y color: `.15s`.
  - Entradas: `.25–.42s` con `--resorte` para lo que "aparece" (diálogos, avisos, casillas) y `--suave` para el resto.
  - Botón al presionar: `transform: scale(.97)`.
  - Cambio de pantalla: `opacity` de 0 a 1 y `translateY(10px)` a 0 en `.3s`.
  - **Todo se desactiva con `prefers-reduced-motion: reduce`**:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .001ms !important; animation-delay: 0s !important; transition-duration: .001ms !important; }
}
```

## 6. Íconos

- De trazo: `viewBox="0 0 24 24"`, `fill: none`, `stroke: currentColor`, `stroke-width: 1.9`, puntas y uniones redondeadas.
- Miden **20 px** por defecto, 17 en botones chicos, 16 en etiquetas y 26–30 en el kiosco. Van alineados al medio y con `flex: none`.
- **Íconos propios de comidas y menús**, siempre acompañados de la palabra:
  - Desayuno: taza (`coffee`). Almuerzo: cubiertos (`utensils`). Merienda: mate (`mate`). Cena: luna (`moon`).
  - Vegetariano: hoja (`leaf`). Celíaco: espiga tachada (`wheat-off`), con el texto «sin TACC».
- El ícono de una comida lleva el color de esa comida (`color: var(--almuerzo)`). Dentro de algo seleccionado (fondo `--activo`) toma `color: inherit`.
- Si `IconoLinea.vue` no tiene el mate o la espiga tachada, estos son los trazos del dummy:

```html
<!-- mate -->
<path d="M6.6 9.5h10.8c1 1.7 1.6 3.3 1.6 5.2a7 7 0 0 1-14 0c0-1.9.6-3.5 1.6-5.2Z"/><path d="M5.5 9.5h13"/><path d="m13.5 9.5 3.8-7"/><path d="M16.2 2.5h2.8"/>
<!-- sin TACC -->
<path d="M12 21.5V8.5"/><path d="M12 12.5c-2.4 0-4-1.5-4.4-4 2.4 0 4 1.5 4.4 4Z"/><path d="M12 12.5c2.4 0 4-1.5 4.4-4-2.4 0-4 1.5-4.4 4Z"/><path d="M12 17c-2.4 0-4-1.5-4.4-4 2.4 0 4 1.5 4.4 4Z"/><path d="M12 17c2.4 0 4-1.5 4.4-4-2.4 0-4 1.5-4.4 4Z"/><path d="M12 8.5c-1.2-1.1-1.2-3 0-4.5 1.2 1.5 1.2 3.4 0 4.5Z"/><path d="m3.5 3.5 17 17"/>
```

---

## 7. Estructura de las pantallas con sesión (`LayoutPrincipal`)

```
┌──────────────────────── barra celeste (78 px, sticky) ────────────────────────┐
│ [logo] │ Alimentación      [ Pedidos | Personal | Cupos ]   [fecha] [usuario ▾] │
│        │ Portal del personal                                                   │
└───────────────────────────────────────────────────────────────────────────────┘
  banda de encabezado (300 px, degradé + anillos del logo arriba a la derecha)
   ← Pedidos › Nuevo pedido                          (migas, solo en subpantallas)
   [ícono]  Título expandido                                  [Botón principal]
            Bajada en una línea
   ┌─ tarjeta ─────────────────────────────────────────────────────────────────┐
   │  …                                                                         │
   └────────────────────────────────────────────────────────────────────────────┘
   (barra de acción pegada abajo, si la pantalla tiene un "Enviar"/"Confirmar")
```

**Barra superior (`.barra`)**
- `position: sticky; top: 0; z-index: 20`.
- Fondo `linear-gradient(100deg, var(--barra) 0%, var(--barra-2) 100%)` con sombra `0 1px 0 rgb(13 42 71 / 12%), 0 10px 24px -16px rgb(13 42 71 / 55%)`.
- Interior con `max-width: 1400px`, centrado, `height: 78px`, `padding: 0 28px` y `gap: 22px`.
- **Marca:** el logo del hospital directamente sobre el celeste (56 px de alto, sin caja blanca), un separador vertical de 1,5 px `rgb(13 42 71 / 25%)` y dos líneas: «Alimentación» (16 px, 760, ancho 118 %) y «Portal del personal» (12 px, opacidad .75). En la app privada son «Administración» y «App privada». Todo en `--barra-texto`.
- **Pestañas:** contenedor con fondo `rgb(13 42 71 / 12%)`, `border-radius: 16px`, `padding: 5px` y `gap: 4px`.
  - Cada pestaña mide 44 px de alto, con `padding: 0 16px`, radio 12, 15 px, peso 650, color `--barra-texto` e ícono de 20 px a la izquierda.
  - Hover: fondo `rgb(255 255 255 / 35%)`.
  - **Activa:** fondo blanco, texto `--barra-texto`, sombra `0 6px 16px -8px rgb(13 42 71 / 60%)` e ícono en `--barra-2`.
  - Si hay pendientes, lleva el contador ámbar (sección 8.6).
- **A la derecha:**
  - Chip de fecha: «miércoles 28/10/2026 · 12:41», fondo `rgb(255 255 255 / 22%)`, alto 38, radio 10, 13,5 px, peso 620.
  - Chip de usuario: píldora blanca con `padding: 5px 10px 5px 5px` y sombra `0 6px 16px -10px rgb(13 42 71 / 60%)`. Lleva el avatar de 38 px con fondo `--degrade-avatar` e iniciales blancas, el nombre (14,5 px, 650), el rol y el sector (12,5 px, `--barra-texto-suave`) y un chevron.
  - Al hacer clic, el chip abre un menú flotante (sección 8.13).

**Banda del encabezado (`.banda`)**
- Va en `position: absolute`, justo debajo de la barra, a todo el ancho, con 300 px de alto, `z-index: 0` y `pointer-events: none`.
- Retoma el halo del logo. El contenido va arriba con `position: relative; z-index: 1`.

```css
background:
  url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='560' height='560'%3E%3Cg fill='none' stroke='%2361ADC1'%3E%3Ccircle cx='280' cy='280' r='96' stroke-width='30' stroke-opacity='.22'/%3E%3Ccircle cx='280' cy='280' r='160' stroke-width='2' stroke-opacity='.4'/%3E%3Ccircle cx='280' cy='280' r='215' stroke-width='1.2' stroke-opacity='.32'/%3E%3Ccircle cx='280' cy='280' r='262' stroke-width='1' stroke-opacity='.22'/%3E%3C/g%3E%3C/svg%3E") right -120px top -230px / 560px no-repeat,
  linear-gradient(180deg, var(--fondo-hero) 0%, var(--fondo) 100%);
```

**Contenido (`.contenido`):** `max-width: 1340px`, centrado, `padding: 26px 32px 72px`, `display: flex; flex-direction: column; gap: 26px`.

**Migas:** 14 px. El enlace va en `--datos` con peso 650 y ícono `chev-l` de 16 px. La pantalla actual va en `--texto-suave` con peso 600. Van con `margin-bottom: -10px` para quedar pegadas al título.

**Encabezado de pantalla (`EncabezadoPagina`)**
- **Cuadro del ícono:** 60 × 60 px, radio 18, `background: var(--degrade-icono)` y ícono blanco de 28 px con trazo 2. Sombra `0 14px 26px -12px rgb(30 58 95 / 70%), inset 0 1px 0 rgb(255 255 255 / 35%)`. En celular mide 48 × 48, con radio 14.
- Título h1 (sección 4) y debajo la bajada, con `margin-top: 6px`.
- Las acciones (normalmente **un solo** botón principal, como «+ Nuevo pedido») van a la derecha, centradas en vertical.
- `gap: 18px`, `padding: 6px 0 4px`.

**Barra inferior (≤ 900 px)**
- Las pestañas desaparecen de la barra superior y bajan a una barra fija abajo: fondo `--superficie`, borde superior `--borde`, sombra `0 -10px 24px -18px rgb(13 42 71 / 50%)` y respeto de `env(safe-area-inset-bottom)`.
- Cada botón mide 56 px de alto y lleva el ícono arriba y el texto de 12 px con peso 640 abajo, en `--texto-tenue`.
- **Activo:** fondo `--celeste-fondo`, texto `--texto`, ícono `--barra-2` y radio 12.
- El contenido suma `padding-bottom: 72px` para que la barra no lo tape.

---

## 8. Componentes

### 8.1 Botón (`.boton`)

| Variante | Clase | Cómo es |
|---|---|---|
| Base / secundario | `.boton .boton-secundario` | 42 px de alto, `padding: 0 16px`, radio 12, borde `1.5px solid var(--borde-fuerte)`, fondo `--superficie`, texto `--texto` 15 px/620, `gap: 8px`, sombra `--sombra-boton-sec`. Hover: borde `--texto-tenue` |
| **Principal** | `.boton-primario` | Fondo `--primario`, borde `--tinta`, texto blanco, sombra `--sombra-boton`. Hover: `--primario-hover`. **Uno solo por pantalla o diálogo** |
| Fantasma | `.boton-fantasma` | Sin borde ni fondo. Hover: fondo `--hundido` |
| Enlace | `.boton-enlace` | Sin borde, alto automático, `padding: 0 4px`, color `--datos`, 650. Hover: subrayado |
| Peligro | `.boton-peligro` | Texto `--rechazado`, borde `color-mix(in srgb, var(--rechazado-solido) 55%, transparent)`. Hover: fondo `--rechazado-fondo` |
| Peligro lleno | `.boton-peligro-lleno` | Fondo `--rechazado-solido`, texto blanco. Solo para confirmar un rechazo o una baja dentro de un diálogo |
| Tamaños | `.boton-chico` / `.boton-grande` / `.boton-kiosco` | 34 px (padding 12, 14 px, radio 8, ícono 17) / 52 px (padding 22, 16,5 px) / 64 px (padding 26, 19 px, radio 14, ancho 108 %) |
| Solo ícono | `.boton-icono` | Cuadrado de 42 × 42 (o 34 × 34 si es chico), siempre con `aria-label` |

- Al presionar: `transform: scale(.97)`. Deshabilitado: `opacity: .45; pointer-events: none`.
- **Mientras envía:** el botón queda deshabilitado y muestra un spinner de 18 px (`border: 2.5px solid currentColor; border-right-color: transparent`, girando en `.7s`), así no hay envíos dobles.
- El texto del botón es un verbo con su objeto («Autorizar 12 solicitudes», «Revisar y entregar 2 almuerzos»). Si el botón tiene ícono, va a la izquierda.

### 8.2 Campos (`.campo`, `.control`)

- `.campo`: columna con `gap: 6px`. La etiqueta va en 13,5 px/620, `--texto-suave`. Si el campo es obligatorio, lleva un `*` en `--rechazado-solido`.
- `.control`:
  - 44 px de alto, `padding: 0 13px`, radio 10, borde `1.5px solid var(--borde-fuerte)`, fondo `--superficie`.
  - Hover: borde `--texto-tenue`.
  - **Foco:** borde `--datos` y `box-shadow: var(--foco)`.
- Con ícono a la izquierda (buscar, email, llave): ícono de 19 px en `--texto-tenue` a 12 px del borde y texto con `padding-left: 40px`.
- **Error:** borde `--rechazado-solido`, fondo `color-mix(in srgb, var(--rechazado-fondo) 45%, var(--superficie))` y, debajo, `.error-campo` (13,5 px/560, `--rechazado`, con ícono de alerta de 16 px). El texto del error es el que manda la API.
- Ayuda: 13 px, `--texto-tenue`.
- `textarea`: `min-height: 110px`, `padding: 11px 13px`, `resize: vertical`. Si tiene contador de caracteres, va abajo a la derecha.
- `select`: con `appearance: none` y una flecha propia en `--texto-tenue`.
- En las barras de filtros, los campos miden 40 px de alto.
- **Fechas:** siempre con el selector propio (sección 8.15), nunca con el `<input type="date">` del navegador.

### 8.3 Casilla, interruptor y radio

- **Casilla:** 22 × 22, radio 6, borde 1,8 px `--borde-fuerte` y fondo `--superficie`.
  - **Marcada:** fondo y borde `--activo`, con un tilde de 15 px (trazo 3, color `--sobre-activo`) que entra con `scale(.4)` a 1 usando `--resorte`.
  - **Mixta:** mismo fondo, con una raya horizontal de 10 × 2,5 px.
  - La casilla de una excepción mantiene el tilde en marino (el blanco sobre ámbar no llega a 3:1).
- **Interruptor:** 46 × 28, radio total. Apagado: `--borde-fuerte`. **Encendido:** `--autorizado-solido`. La perilla es blanca, de 22 px, y se mueve 18 px con `--resorte`.
- **Radio:** círculo de 20 px con borde 2 px `--borde-fuerte`. Marcado: borde `--activo` y punto interior de 10 px.

### 8.4 Pastilla de estado (`.pastilla`)

- `inline-flex`, 28 px de alto, `padding: 0 11px 0 10px`, radio total, 13,5 px/640, `gap: 7px`.
- `::before`: un punto de 7 px en `currentColor`.
- Borde interior sutil: `box-shadow: inset 0 0 0 1px color-mix(in srgb, currentColor 18%, transparent)`.
- Versión chica (`.pastilla-chica`): 23 px de alto, 12,5 px y punto de 6.

| Estado (lo que ve el usuario) | Clase | Color / fondo |
|---|---|---|
| Por revisar (el jefe lo ve como «En revisión») | `.pastilla-revisar` | `--revisar` / `--revisar-fondo` |
| Autorizado, Activo, Entregado | `.pastilla-autorizado` | `--autorizado` / `--autorizado-fondo` |
| Rechazado, Bloqueado | `.pastilla-rechazado` | `--rechazado` / `--rechazado-fondo` |
| Excepción | `.pastilla-excepcion` | `--excepcion` / `--excepcion-fondo` |
| Inactivo, Sin pedido | `.pastilla-inactivo` | `--texto-tenue` / `--hundido` |

### 8.5 Etiquetas: menú, R/E

- **Etiqueta de menú (`.etiqueta-menu`):** ícono de 16 px más la palabra, 13,5 px/560, `gap: 5px`, sin fondo.
  - General: ícono en `--texto-tenue` y texto en `--texto-suave`.
  - Vegetariano: color `--vegetariano`.
  - Celíaco: color `--celiaco`, peso 650, texto «Celíaco · sin TACC».
  - **Versión destacada** (`.etiqueta-menu.fuerte`, en la ficha del kiosco y en las tarjetas de menú): 30 px de alto, `padding: 0 11px`, radio 8, 14,5 px y fondo `--vegetariano-fondo` / `--celiaco-fondo` / `--hundido`.
- **Sellos R / E** (regular y excepción, por persona y comida): 20 px de alto, `padding: 0 7px`, radio 5, 11,5 px/700–720, `letter-spacing: .02em`. La E va en `--excepcion` / `--excepcion-fondo` y la R en `--datos` / `--datos-fondo`.

### 8.6 Contador y avatar

- **Contador (pendientes en pestañas y segmentados):** `min-width: 22px`, 21 px de alto, radio total, 12 px/720, fondo `--contador`, texto `--sobre-contador` y sombra `0 3px 8px -4px rgb(217 134 26 / 90%)`.
- **Avatar:** círculo de 38 px con las iniciales en 13,5 px/700, fondo `--celeste-fondo` y texto `--texto`. Hay una versión de 64 px con 21 px (ficha del kiosco) y otra de 30 px con 11,5 px (filas de la planilla).

### 8.7 Segmentado y chips de filtro

- **Segmentado** (Próximos/Anteriores, Todos/En revisión/…, Diaria/Semanal/Mensual, DNI/Nombre/Sector):
  - Contenedor con `padding: 4px`, `gap: 2px`, radio 12 y fondo `color-mix(in srgb, var(--hundido) 80%, var(--celeste-fondo))`.
  - Botones de 36 px, `padding: 0 14px`, radio 9, 14,5 px/620, `--texto-suave`.
  - **Activo:** fondo `--superficie`, texto `--texto` y sombra `0 4px 12px -6px rgb(13 42 71 / 45%)`.
  - Versión grande: 44 px.
- **Chip de filtro:** 36 px, `padding: 0 12px`, radio total, borde 1,5 px `--borde-fuerte`, 14 px/600. **Activo:** fondo `--primario` y texto blanco.

### 8.8 Tarjeta (hoja de trabajo)

- `.tarjeta`: fondo `--superficie`, borde casi invisible (sección 5), **radio 20** y `--sombra`.
- Encabezado: `display: flex; gap: 12px; padding: 18px 22px 14px` (título h3 a la izquierda y acciones a la derecha).
- Cuerpo: `padding: 0 22px 22px`. Separador: 1 px `--borde`.
- **Una sola tarjeta grande por pantalla.** No pongas cada bloque en su propia caja. Dentro de la tarjeta se separa con aire y con líneas de 1 px.
- Las tarjetas chicas (indicadores, comidas, cupos, horario de corte) usan **radio 18** y el mismo borde y la misma sombra.

### 8.9 Tabla (`.tabla`)

- `width: 100%; border-collapse: separate; border-spacing: 0; font-size: 15px`.
- **Encabezado marino**, como en la app privada:
  - `th` con fondo `--encabezado-tabla`, texto `--encabezado-tabla-texto`, 12,5 px/650, ancho 108 %, `letter-spacing: .03em`, `padding: 12px 14px`, `white-space: nowrap` y `position: sticky; top: 0`.
  - El primer y el último `th` llevan radio 15 en su esquina superior y 22 px de relleno lateral.
- `td`: `padding: 13px 14px`, `border-bottom: 1px solid var(--borde)`, alineado al medio. La primera y la última celda llevan 22 px a los costados. La última fila va sin borde.
- **Fila clickeable:** `cursor: pointer`. Hover: `color-mix(in srgb, var(--celeste-fondo) 55%, var(--superficie))`. Al final lleva un `chev-r` en `--texto-tenue`.
- Números alineados a la derecha y tabulares.
- **Columna ordenable:** botón dentro del `th` con flecha de 14 px. Si está activa, va subrayada (`text-underline-offset: 4px`).
- **Fila recién creada:** fondo `color-mix(in srgb, var(--celeste) 26%, transparent)` que se desvanece en 2,4 s.
- **Celular (≤ 767 px):** la tabla pasa a tarjetas. El `thead` se oculta y cada `tr` es `display: grid; grid-template-columns: 1fr auto; gap: 4px 12px; padding: 14px 16px`. Las planillas grandes, en cambio, se desplazan en horizontal dentro de su tarjeta y la página no se mueve.

### 8.10 Halo de cupo (`Halo`)

Es el disco del logo convertido en indicador. Se usa en la cabecera de cada comida de la planilla, en la franja de cupos y en la revisión.

- SVG de `size` × `size` (52 por defecto) rotado `-90deg`, para que empiece arriba.
  - **Pista:** círculo con trazo `--hundido`.
  - **Valor:** trazo `--datos` (6 px, `stroke-linecap: round`), que se completa con `stroke-dashoffset` en `.9s var(--suave)`.
  - **Exceso:** si lo pedido supera el cupo, el anillo interior se achica 2,5 px y aparece un anillo exterior fino (`r = size/2 − 1.5`) en `--excepcion-solido` que muestra `(valor − cupo) / cupo`.
- Centro: el número en peso 720, ancho 110 % y tabular. Debajo puede ir un texto de 10,5 px en `--texto-tenue`.
- `role="img"` con `aria-label="5 de 3"` (o «5, sin cupo»).

### 8.11 Avisos dentro de la página (`.aviso`)

- `display: flex; gap: 12px; padding: 14px 16px; border-radius: 12px; font-size: 14.5px`, con el ícono a la izquierda. **Sin borde.**

| Tipo | Fondo | Ícono |
|---|---|---|
| Info (`.aviso-info`) | `--celeste-fondo` | `--datos` |
| Alerta (`.aviso-alerta`) | `--excepcion-fondo` | `--excepcion` |
| Error (`.aviso-error`) | `--rechazado-fondo` | `--rechazado` |
| Éxito (`.aviso-ok`) | `--autorizado-fondo` | `--autorizado` |

- El texto va en `--texto` y la parte importante en `<b>` (peso 680).
- **Conflicto (409, «El pedido cambió mientras lo revisabas»):** banda con fondo `--excepcion-fondo`, borde `1px solid color-mix(in srgb, var(--excepcion-solido) 40%, transparent)`, `padding: 14px 18px`, radio 14 y botón «Recargar» a la derecha. Mientras se muestra, deshabilita «Autorizar».

### 8.12 Avisos flotantes (`AvisosFlotantes`)

- Se apilan abajo a la derecha (20 px del borde, respetando el área segura), con un ancho de `min(420px, 100vw − 32px)` y `gap: 10px`.
- **Cada aviso:**
  - Fondo `--texto` y texto `--superficie`. Está invertido a propósito: en el modo oscuro también contrasta.
  - Radio 14, `padding: 14px 14px 14px 16px`, `--sombra-modal`.
  - Ícono en un círculo de 30 px: `--autorizado-solido` para éxito, `--excepcion-solido` (con ícono `--sobre-contador`) para alerta y `--rechazado-solido` para error.
  - Título de 15 px/650 que **repite el verbo del botón** («Enviaste 5 pedidos», «Entrega registrada») y detalle de 13,5 px con opacidad .78.
  - Botón ✕ con opacidad .6.
- **Barra de tiempo:** 3 px abajo, en `--celeste`, que se achica de `scaleX(1)` a 0 en 5,2 s.
- Entra desde `translateY(18px) scale(.96)` con `--resorte` en `.42s`. Sale hacia `translateX(30px)`.

### 8.13 Diálogo, panel lateral y menú

- **Velo:** `position: fixed; inset: 0; background: var(--velo)`, centrado y con `padding: 20px`.
- **Diálogo:**
  - `width: min(560px, 100%)` (760 en la versión ancha), radio 20, `--sombra-modal`, `padding: 26px 28px 24px` y `gap: 18px`.
  - **Encabezado:** cuadro de 44 px con radio 12 (fondo `--celeste-fondo` e ícono `--datos`; para peligro, `--rechazado-fondo` / `--rechazado`; para éxito, `--autorizado-fondo` / `--autorizado`), título h2 y una línea de texto.
  - **Pie:** botones a la derecha con `gap: 10px`. El de cancelar va primero.
  - Entra desde `translateY(14px) scale(.96)` con `--resorte`.
- **Panel lateral** (detalle, turno del kiosco):
  - Se abre desde la derecha con `width: min(560px, 100vw)` (880 en el ancho) y entra desde `translateX(40px)`.
  - Encabezado con `padding: 22px 26px 16px` y borde inferior. Cuerpo con scroll, `padding: 22px 26px` y `gap: 20px`. Pie con `padding: 16px 26px`, borde superior y fondo `--superficie-suave`.
- **Menú desplegable** (usuario, acciones):
  - Mide `min-width: 240px`, con radio 14, `--sombra-flotante` y `padding: 8px`.
  - Ítems de 42 px con radio 9 y hover `--hundido`. El ítem peligroso va en `--rechazado`.
  - Entra con `scale(.94) translateY(-4px)` y `--resorte`.

### 8.14 Carga, vacío y error

- **Cargando:** nunca una pantalla en blanco ni un spinner solo. Se muestran **filas grises con la forma del contenido** (`.esqueleto`): radio 8 y degradé `--hundido` → `color-mix(in srgb, var(--hundido) 40%, var(--superficie))` → `--hundido`, con `background-size: 300% 100%` en movimiento cada 1,3 s. Las filas llevan `padding: 16px 22px` y borde inferior.
- **Vacío:**
  - Columna centrada con `padding: 48px 24px` y `gap: 10px`.
  - Arriba, un círculo de 76 px en `--celeste-fondo` con un ícono de 32 px en `--datos`.
  - Después, el título h3 y un texto en `--texto-suave` (`max-width: 46ch`) que dice qué va a aparecer ahí.
  - Al final, el botón para empezar («Nuevo pedido»).
- **Error de carga:** qué no se pudo cargar y un botón «Reintentar».

### 8.15 Selector de fecha (calendario propio)

- **Botón-campo:** ícono de calendario, la fecha en `dd/mm/aaaa` (tabular) y un chevron. La versión grande (`.grande`) va en 17 px/680, ancho 110 %, con la primera letra en mayúscula («Miércoles 28/10/2026»).
- **Panel:** 296 px, radio 14, `--sombra-flotante`, `padding: 12px` y grilla de 7 columnas.
  - Días de la semana en 11,5 px/700, `--texto-tenue`.
  - Cada día: 36 px de alto, radio 9, 14 px/600.
  - **Hoy:** `box-shadow: inset 0 0 0 1.5px var(--datos)`.
  - **Elegido:** fondo `--activo` y texto `--sobre-activo`.
  - **Sin pedidos:** `opacity: .3` y no se puede elegir.
  - Los días con pedidos llevan un punto de 5 px abajo, en `--datos`, `--autorizado-solido` o `--rechazado-solido` según el estado.
- No depende del idioma del navegador.

### 8.16 Barras de acción

- **Barra de acción de la pantalla** (Enviar pedido, Confirmar):
  - `position: sticky; bottom: 0` a todo el ancho del contenido, con fondo `color-mix(in srgb, var(--superficie) 92%, transparent)` y `backdrop-filter: blur(12px)`, borde superior `--borde` y `padding: 14px 32px`.
  - A la izquierda va el resumen («**55 solicitudes en 5 días.** 20 son excepción.») y a la derecha «Cancelar» y el botón principal.
  - En celular los botones ocupan `flex: 1` y la barra queda arriba de la barra inferior.
- **Barra de selección** (autorización masiva):
  - Flota abajo al centro (`bottom: 24px`), con fondo `--texto`, texto `--superficie`, radio 18, `padding: 10px 10px 10px 20px` y `--sombra-modal`.
  - Los botones van transparentes, con borde `rgb(255 255 255 / 25%)`. El principal va en `--celeste` con texto `--tinta`.

### 8.17 Otros controles

- **Contador − / +** (cupos):
  - Caja con borde 1,5 px `--borde-fuerte` y radio 10.
  - Botones de 34 × 38 con fondo `--superficie-suave` y campo central de 46 px de ancho, en negrita y tabular.
  - Con un valor inválido, el borde pasa a `--rechazado-solido`.
- **Paginador** (25 por página):
  - Botones de 36 px con radio 9 y peso 640, en números tabulares. Hover: `--hundido`.
  - El activo lleva borde `--texto`.
  - Va en una fila con `padding: 14px 22px` y borde superior.
- **Línea de tiempo** (historial del pedido):
  - Puntos de 22 px: `--celeste-fondo` con anillo `--celeste`; para autorizado, `--autorizado-solido`; para rechazado, `--rechazado-solido`.
  - Los une una línea de 2 px en `--borde`.
  - Título de 14,5 px/650 y debajo «usuario · 28/10 12:41» en 13 px `--texto-tenue`.

---

## 9. Patrones por rol

### 9.1 Jefe de Servicio

**Pedidos del sector (inicio).** Arriba, en dos columnas (`1.1fr 1fr`, que se apilan a partir de 1024 px):
- **Tarjeta de corte:**
  - Fondo `linear-gradient(150deg, var(--superficie) 55%, var(--excepcion-fondo) 150%)`, radio 18 y `padding: 12px 16px`.
  - Un círculo de 46 px en `--excepcion-solido` con un reloj blanco y sombra ámbar.
  - El texto: «**Podés modificar el pedido del jueves 29/10 hasta hoy a las 18:00.** Faltan 5 h 19 min».
  - El botón «Abrir».
- **Franja de cupos:**
  - Grilla de 4 columnas (2 en celular) con `padding: 14px 18px` y fondo `linear-gradient(150deg, var(--superficie) 55%, var(--celeste-fondo) 150%)`.
  - Cada comida lleva su halo chico, el nombre (14,5 px/680) y «por día» (12,5 px, `--texto-tenue`).

Debajo va la tarjeta con los segmentados (Próximos/Anteriores y Todos/En revisión/Autorizados/Rechazados), los filtros y los pedidos **agrupados por semana**:
- **Encabezado de semana:** h3 con un punto previo de 8 px en `--barra` y un anillo de 4 px en `--celeste-fondo`, más el rango «26/10 al 01/11» en `--texto-tenue`.
- **Fila de pedido:**
  - `grid-template-columns: 74px minmax(0,1.3fr) minmax(0,1fr) minmax(0,1fr) auto; gap: 18px; padding: 14px 22px; border-top: 1px solid var(--borde)`.
  - **Caja de fecha** de 62 × 62: radio 14, fondo `--superficie`, borde 1,5 px y sombra `0 6px 14px -10px rgb(22 61 80 / 50%)`. Arriba lleva el día abreviado (11,5 px/700, mayúsculas, `letter-spacing: .06em`, `--texto-tenue`) y abajo el número (24 px/740, ancho 112 %). **Hoy** va con fondo `--degrade-hoy` y texto blanco.
  - Fecha larga, pastilla de estado y «Editable hasta hoy 18:00».
  - Por comida, el ícono de color y la cantidad (14 px, tabular). Las comidas en cero van con opacidad .4.
  - «10 de 11 autorizadas», con una barra fina en `--autorizado-solido`, o «9 solicitudes» con el sello «2 exc.».
  - Al final, el chevron.
  - Si fue rechazado, el motivo va en 13,5 px `--rechazado`.
  - En celular la fila pasa a `62px 1fr auto` y se ocultan las columnas secundarias.

**Nuevo pedido (planilla).** El diseño va en dos columnas: la planilla (`1fr`) y el **resumen por día** (`320px`, `position: sticky; top: 88px`). Las columnas se apilan a partir de 1180 px.
- **Elegir los días:**
  - Segmentado Diaria/Semanal/Mensual, navegación de semana (‹ [fecha] ›) y chips de día de 62 px.
  - Cada chip tiene el día abreviado en 11,5 px/650 y el número en 19 px/720, ancho 110 %, radio 12 y borde 1,5 px. En la vista mensual los chips miden 44 px.
  - Estados de los chips:
    - Se carga: fondo `--activo` y texto `--sobre-activo`.
    - Excluido: `--superficie-suave`, con borde punteado y el número tachado.
    - Cerrado por corte: `--hundido`, en `--texto-tenue` y `cursor: not-allowed`.
    - Ya tiene pedido: borde, fondo y texto en ámbar, con una marca de 18 px en la esquina.
  - Debajo va la leyenda de esos cuatro estados.
- **Encabezado de columna:**
  - Ícono y nombre de la comida en su color (14,5 px, ancho 108 %), el halo, «cupo 3» y el enlace «Marcar todos» (12,5 px/640, `--datos`).
  - Fondo `linear-gradient(180deg, color-mix(in srgb, var(--celeste-fondo) 70%, var(--superficie)), var(--superficie))`.
  - Queda pegado debajo de la barra con `position: sticky; top: 78px`.
- **Fila:** avatar chico, nombre (15,5 px/650), etiqueta de menú y el enlace «Todas» para marcar la fila completa.
- **Celda** (`.celda-planilla`): `max-width: 132px`, 52 px de alto, radio 12, borde 1,5 px `--borde-fuerte`, centrada. Estados:
  - **Marcada regular:** fondo `--activo` y tilde de 20 px (trazo 2,6). Al marcarla hace un pequeño rebote (`scale(.88)` a 1 con `--resorte`).
  - **Marcada excepción:** fondo `--excepcion-fondo`, borde `--excepcion-solido`, texto `--excepcion` y la palabra «Excepción».
  - **Bloqueada (residente):** rayas a 45° alternando `--superficie-suave` y `--hundido` cada 6 px, borde punteado, texto de 11,5 px y `not-allowed`.
  - El orden de carga va arriba a la derecha (10,5 px, opacidad .7).
- **Fila de totales:** fondo `--superficie-suave`.
- La pantalla termina con la barra de acción: «Cancelar» y «Revisar 5 pedidos».

**Detalle de pedido:** dos columnas (`1fr` y `320px`).
- **Tarjetas por comida:** 4 columnas, 2 en tablet.
  - Radio 18, `padding: 14px 16px` y fondo `linear-gradient(160deg, var(--superficie) 50%, var(--X-fondo) 140%)`, donde `X` es la comida.
  - El ícono va en un cuadro de 30 px (`padding: 6px`, radio 10, fondo `--X-fondo`, color `--X`).
  - El número va en 30 px/740 con ancho 112 %, con «pedidas → autorizadas» en esa forma.
- Historial en una línea de tiempo y motivo de rechazo arriba de todo (aviso de error).

**Personal y Cupos (lectura):** tabla y halos, con los mismos componentes.

### 9.2 Servicio de Alimentación

**Pedidos del día (inicio).**
- **Navegación de fecha:** botones ‹ › y la fecha en 18 px/700 con ancho 112 % (`min-width: 210px`, centrada) que abre el calendario.
- **Tira de 14 días:**
  - `grid-template-columns: repeat(14, 1fr); gap: 6px`. A partir de 1024 px muestra 7.
  - Cada día lleva radio 12, borde 1,5 px, el día abreviado en 11 px/700 y el número en 17 px/720, con puntos de estado de 6 px.
  - Estados del día:
    - Elegido: fondo `--activo`.
    - Hoy: borde `--datos`.
    - Semana en vista: `--celeste-fondo`.
    - Sin pedidos: borde punteado y transparente.
- **Totales del día:** 4 tarjetas de comida (iguales a las del detalle), cada una con su desglose por menú (12,5 px, `--texto-tenue`, con íconos de 13 px).
- Tarjeta con 5 filtros, la tabla de pedidos y «Exportar CSV» (botón secundario con ícono de descarga).

**Semana completa (matriz).**
- Tabla con `table-layout: fixed`, encabezado marino y la primera columna de 220 px (130 en celular).
- **Hoy:** el `th` va en `color-mix(in srgb, var(--encabezado-tabla) 70%, var(--barra))` y las celdas de su columna en `--celeste-fondo` al 50 %.
- **Celda:** 58 px de alto, radio 11, `padding: 0 10px` y sombra `0 4px 10px -8px rgb(22 61 80 / 50%)`. Al pasar el mouse sube 1 px y toma `--sombra-flotante`. Colores según el estado:
  - Por revisar: `--datos-fondo`, con borde `--datos` al 40 %.
  - Autorizado: `--autorizado-fondo`.
  - Rechazado: `--rechazado-fondo`.
  - Sin pedido: transparente con borde punteado.
- Dentro de la celda va el número (15,5 px/720, `--texto`) y una línea de 11,5 px con el estado. Las excepciones van en `--excepcion`.

**Revisar un pedido.**
- **Herramientas:** «Solo regulares», «Todo», «Nada», el filtro «Solo con excepciones» y los chips de menú.
- Una columna por comida, con el halo y «autorizadas / cupo».
- **Celda de autorización:** `max-width: 150px`, `min-height: 52px`, radio 12, borde 1,5 px. Estados:
  - **Autorizada:** `--autorizado-fondo`, borde `--autorizado-solido` al 55 % y tilde.
  - **No autorizada:** borde punteado y texto `--rechazado`.
  - La excepción suma el sello E.
- **Confirmar:** diálogo ancho con «pedidas contra autorizadas» por comida y por menú. La diferencia se escribe «3 (−2)».
- **Rechazar:** diálogo de peligro con motivo obligatorio. Los motivos frecuentes van como chips de un toque, más un textarea con contador y el error junto al campo.

**Cupos:** tabla con encabezado marino y filas de 64 px. Cada valor se edita con el contador − / +. El cero o vacío va en 14 px/500, `--texto-tenue`. Los sectores inactivos no se pueden tocar.

**Residentes:** lista en grilla (`repeat(auto-fill, minmax(250px, 1fr))`, `gap: 8px`) de ítems con radio 12 y borde 1,5 px. Hay dos estados especiales:
- **Excluido:** `--superficie-suave`, con borde punteado y el nombre tachado.
- **Omitido:** `--excepcion-fondo`, con el motivo.

**Reportes.**
- **Indicadores:** 5 columnas (3 a partir de 1180 px, 2 en celular).
  - Radio 18, `padding: 16px 18px` y fondo `linear-gradient(155deg, var(--superficie) 45%, color-mix(in srgb, var(--k) 16%, var(--superficie)) 130%)`, donde `--k` es el color de la serie.
  - Un anillo decorativo de 92 px (borde de 12 px de `--k` al 16 %) asoma por la esquina superior derecha.
  - Etiqueta de 13 px/640 con un cuadradito de 10 px del color de la serie, valor de 34 px/750 con ancho 120 % y detalle de 13 px.
- **Gráficos:**
  - SVG en dos columnas (`1.55fr 1fr`, que se apilan a partir de 1180 px).
  - Textos de 11,5 px en `--texto-tenue`, grilla `--borde` y eje `--borde-fuerte`.
  - Series: **pedidas `--graf-pedidas`, autorizadas `--graf-autorizadas` y entregadas `--graf-entregadas`**. La distribución por menú va con los colores de menú.
  - Las barras crecen desde abajo en `.8s` y las líneas se dibujan en 1,4 s.
  - Leyenda con cuadraditos de 11 px y radio 3.
  - Tooltip: fondo `--texto`, texto `--superficie`, radio 10 y 13 px.
  - «Ver como tabla» al lado.
- **Vista previa del CSV:** monoespaciada, en 12,5 px, con fondo `--superficie-suave`, borde, radio 12 y `max-height: 300px`.

### 9.3 Sector Comedor: kiosco (`LayoutKiosco`)

Ocupa toda la pantalla y **no lleva las pestañas del portal**. Está pensado para una tablet horizontal y también funciona en vertical. Todas las áreas táctiles miden 48 px o más.

**Estructura:** `height: 100vh; display: grid; grid-template-rows: auto auto 1fr; overflow: hidden; background: var(--fondo)`.

- **Barra del kiosco:**
  - Lleva el mismo degradé celeste, con `min-height: 86px`, `padding: 12px 24px` y `gap: 18px`.
  - **A la izquierda**, el logo y «Comedor / Atiende Marta Giménez».
  - **Al centro, la comida en curso:**
    - Píldora blanca con radio 16, `min-height: 64px`, `padding: 6px 18px 6px 8px` y sombra `0 8px 18px -10px rgb(13 42 71 / 60%)`.
    - Adentro, el **arco del día** (un SVG pequeño con el sol y una parada por comida), el nombre de la comida (21 px/760, ancho 118 %) y «hasta las 14:30» (13,5 px, `--barra-texto-suave`).
    - Si se eligió a mano, se aclara en `--excepcion`.
  - **A la derecha:**
    - Una píldora blanca de conexión: punto de 9 px en `--autorizado-solido` con un pulso de 2,2 s y «En línea».
    - El reloj, en 30 px/760, ancho 112 %, tabular y `--tinta`.
    - El botón de la esquina, de 52 × 52 con radio 14, fondo blanco al 90 % e ícono `more`, que abre el turno.
- **Sin conexión:** una banda a todo el ancho en `--rechazado-solido`, con texto blanco de peso 600, el ícono `wifi-off` y `padding: 12px 24px`. Mientras se muestra, los botones quedan deshabilitados.
- **Pasos («1 Buscar — 2 Revisar el retiro — 3 Entregar»):**
  - Círculos de 26 px con el número en 13 px/760, unidos por líneas de 34 × 2 px en `--borde-fuerte`.
  - Pendiente: `--hundido`. Actual: `--degrade-hoy` con número blanco. Hecho: `--celeste` con número `--tinta`.
- **Cuerpo:** `grid-template-columns: minmax(0, 460px) 1fr; gap: 20px; padding: 14px 24px 22px`.

**Columna izquierda: buscar**
- Segmentado **DNI | Nombre | Sector** a todo el ancho, con botones de 46 px.
- **Visor del DNI:**
  - 92 px de alto, radio 18, borde 2 px `--borde-fuerte`, fondo `--superficie` y `--sombra`.
  - Los dígitos van centrados en 46 px/740, ancho 112 %, tabulares y con puntos.
  - El cursor es una barra de 3 × 46 px en `--datos` que parpadea.
  - El contador «7/8» va abajo a la derecha, en 12,5 px.
  - **Con foco:** borde `--datos` y anillo de 5 px de `--datos` al 16 %.
  - **DNI inexistente:** borde `--rechazado-solido` y un temblor de `.42s`.
  - Debajo va una ayuda centrada: «Teclado numérico o lector: Enter busca».
- **Teclado:**
  - Grilla de 3 columnas con `gap: 10px`.
  - Cada tecla mide 74 px de alto, con radio 16, sin borde, fondo `--superficie`, 30 px/660 y ancho 108 %. Sombra `0 3px 0 var(--borde-fuerte), 0 8px 16px -12px rgb(22 61 80 / 50%)`.
  - Al tocarla baja 2 px, pierde la sombra, se pone en `--celeste-fondo` y suelta una onda.
  - **Limpiar** y **⌫** van en 15,5 px con `--texto-suave` y fondo `--superficie-suave`.
  - **Buscar** ocupa la fila entera: 66 px, fondo `--primario`, texto blanco de 19 px e ícono de lupa.
- **Teclado por nombre:** de letras, con Ñ, y teclas de 52 px (`max-width: 44px`, 18 px, radio 10). Nunca abre el teclado del sistema.
- **Por sector:** grilla de 2 columnas de tarjetas.
  - Cada una con `min-height: 64px`, radio 14 y borde 1,5 px.
  - El nombre va en 15,5 px/660 y, a la derecha, la cantidad pendiente **en grande** (20 px/760, `--datos`).
  - Se ordenan por pendientes.
- **Resultados:** filas de 68 px con radio 14 y borde 1,5 px. La elegida lleva borde `--datos` y fondo `--celeste-fondo`.

**Columna derecha: el retiro en curso**
- **Bandeja:** radio 24, `--superficie`, `--sombra` y sin borde.
  - Encabezado con `padding: 18px 22px 12px`.
  - Cuerpo con scroll, `padding: 4px 22px 16px` y `gap: 12px`.
  - **Pie** con `padding: 14px 22px 18px`, fondo `--superficie-suave` y borde superior. Ahí van quién retira (con «Cambiar»), el botón principal **de 64 px** que dice exactamente qué entrega («Revisar y entregar 2 almuerzos») y la barra de inactividad: 4 px en `--texto-tenue`, que se vacía en 60 s.
- **Bandeja vacía:** un plato ilustrado (círculo de 150 px en `--celeste-fondo` con cubiertos), «Buscá a la primera persona» (h3) y una explicación en `--texto-suave`.
- **Ficha de persona:**
  - Radio 18, borde 1,5 px, `padding: 16px 18px`, `gap: 14px` y sombra `0 6px 16px -12px rgb(22 61 80 / 45%)`.
  - **Arriba:** el avatar grande, el nombre (23 px/720, ancho 112 %), «DNI · sector» (14,5 px, `--texto-suave`), el botón para quitarla (44 × 44, radio 12) y la etiqueta de menú destacada.
  - **Sus cuatro comidas:** grilla de 4 (2 en celular) con `gap: 8px`. Cada mosaico tiene `min-height: 84px`, radio 14, borde 1,5 px, el ícono de color de 20 px con el nombre (13,5 px/680) y el estado con ícono (13,5 px/640). Estados:
    - **Autorizada (pendiente):** texto `--datos`.
    - **Entregada:** fondo `linear-gradient(160deg, var(--autorizado-fondo), var(--superficie) 160%)`, «Entregada 12:20» en `--autorizado`.
    - **No autorizada:** `--superficie-suave`, con borde punteado y `--texto-tenue`.
    - **Comida en curso:** borde de 2 px. Si está pendiente, lleva borde `--datos` y fondo `linear-gradient(160deg, var(--celeste-fondo), var(--superficie))`, se puede tocar y muestra una casilla de 24 px arriba a la derecha.
    - **Elegida:** fondo `--primario` y todo el texto blanco.
    - **Es la única que se toca:** las otras tres solo informan.
  - **Mensajes en la ficha:** bloque de radio 12, `padding: 11px 13px` y 14,5 px/560, en ámbar o rojo. Por ejemplo «Ya retiró su almuerzo hoy a las 12:20» (409, ficha bloqueada con fondo `--superficie-suave`) o «No tiene esta comida autorizada hoy. Sí tiene: desayuno» (400).
- **«¿Quién retira?»:** bloque con fondo `--superficie-suave`, radio 16 y borde. Las opciones son botones de 48 px con radio 12; la elegida va con fondo `--activo`. Si retira un tercero, se le piden DNI y nombre.
- **Resumen antes de confirmar:** personas, comida, menú de cada bandeja, totales por menú y quién retira. Mientras se registra, el botón queda deshabilitado.
- **Entrega registrada** (pantalla completa):
  - Fondo `color-mix(in srgb, var(--fondo) 92%, transparent)` con `backdrop-filter: blur(8px)`.
  - Al centro, la marca de éxito de 168 px: un anillo en `--autorizado-solido` que se dibuja en `.9s`, un tilde que se dibuja después y un destello `--celeste`.
  - El título «Entrega registrada» en **40 px**.
  - Chips blancos con cada «persona · menú» (radio total, `padding: 8px 13px`, 15 px/600).
  - Una cuenta regresiva circular de 5 s y el botón «Siguiente persona».
- **Turno** (panel lateral desde la esquina):
  - Las entregas del turno (hora, personas, sector, menús y quién retiró).
  - Los totales por comida, con una barra de 12 px y radio 8 segmentada por menú.
  - **Cambiar comida:** grilla de 2 botones de `min-height: 110px`, radio 18 y borde 2 px, con el ícono de 30 px en el color de la comida, el nombre en 20 px/720 y el horario. El elegido lleva borde `--activo` y fondo `--celeste-fondo`.
  - «Cerrar sesión», que pide confirmación.
- **Vertical** (≤ 900 px en vertical o ≤ 760 px): todo en una columna, con el teclado arriba y la bandeja abajo (`min-height: 360px`). La comida en curso ocupa todo el ancho de la barra. Las teclas bajan a 62–66 px y el visor a 80 px con 38 px de texto.

### 9.4 Comunes

**Ingresar.**
- `display: grid; grid-template-columns: 1.05fr 1fr; min-height: 100vh`. A partir de 1024 px va en una columna.
- **Portada (izquierda):**
  - `padding: 44px 52px` y fondo:

    ```css
    background:
      url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='760' height='760'%3E%3Cg fill='none' stroke='%23fff'%3E%3Ccircle cx='380' cy='380' r='130' stroke-width='44' stroke-opacity='.16'/%3E%3Ccircle cx='380' cy='380' r='220' stroke-width='2' stroke-opacity='.35'/%3E%3Ccircle cx='380' cy='380' r='295' stroke-width='1.5' stroke-opacity='.25'/%3E%3Ccircle cx='380' cy='380' r='365' stroke-width='1' stroke-opacity='.18'/%3E%3C/g%3E%3C/svg%3E") right -260px bottom -300px / 760px no-repeat,
      linear-gradient(155deg, #86C8D8 0%, #61ADC1 45%, #3F8FAA 100%);
    ```

  - Arriba, el logo con «Alimentación / Portal del personal».
  - Al medio, el arco del día con las cuatro comidas.
  - Abajo, el título «Las comidas del personal, del pedido a la bandeja.» en **44 px**, ancho 125 %, color `--tinta` y `max-width: 15ch`, más una bajada de 17 px en `#123B55`.
  - Al final, tres pasos («1 Jefes de Servicio piden», «2 Alimentación autoriza», «3 Comedor entrega») en píldoras con fondo `rgb(255 255 255 / 55%)` y el número en un círculo marino.
- **Formulario (derecha):**
  - Fondo `radial-gradient(circle at 80% 10%, var(--celeste-fondo), transparent 50%), var(--fondo)`.
  - Tarjeta de `width: min(470px, 100%)`, radio **24**, `--sombra-alta`, `padding: 30px 32px 24px` y `gap: 16px`.
  - Contenido: «Portal del personal» en chico, «Ingresá al portal» (h1), una bajada, los campos de email y contraseña (con «Mostrar»), «Ingresar» como botón principal a todo el ancho y un separador «o» (líneas de 1 px a los lados).
  - «Iniciar sesión con Google» va como botón secundario de 48 px a todo el ancho.
  - Al pie, el enlace «¿Sos administrador? Ingresá a la app privada».
- **En celular:** la portada se achica y solo quedan el logo y el título (28 px), sin arco ni pasos.

**Mantenimiento (503), 403 y 404.**
- Pantalla centrada (`min-height: 100vh`, `max-width: 560px`, texto centrado, `gap: 16px`), **sin pestañas**.
- **Mantenimiento:**
  - Un orbe de 140 px con dos anillos que giran en sentidos opuestos: el exterior en `--celeste-fondo` con su parte superior en `--celeste` (2,8 s) y el interior en `--borde` con su parte inferior en `--datos` (4,2 s).
  - Al centro, un círculo blanco de 72 px con un ícono de 30 px en `--datos`.
  - El título en 34 px y el mensaje que configuró el administrador.
- **404 y 403:** el código en 88 px/800, ancho 125 % y `--celeste`, qué pasó y un botón para volver al inicio del rol.

### 9.5 App privada (Flask + Jinja)

**Tiene la misma identidad que el portal.** Hoy usa Verdana y CSS sueltos por pantalla. Al rehacerla:
- Copiá los tokens de la sección 3 y los componentes globales (secciones 8.1 a 8.14) a `admin/static/estilos.css`, y cargá Encode Sans en `layout.html`.
- Sacá Bootstrap de `mantenimiento.html`.
- Usá la misma **barra celeste**, con «Administración / App privada» y las pestañas Usuarios, Sectores, Personal, Tipos de menú y Ajustes.
- Cada pantalla repite el patrón del portal: encabezado con ícono, título y botón principal («+ Nuevo usuario»), una tarjeta con filtros, la tabla de encabezado marino y el paginador.

Componentes propios de la app privada:
- **Barra de filtros:**
  - `display: flex; flex-wrap: wrap; gap: 10px; align-items: flex-end; padding: 16px 22px; border-bottom: 1px solid var(--borde)`.
  - Los campos miden `min-width: 150px` y el buscador ocupa `flex: 1; min-width: 220px`. Todos los controles miden 40 px de alto.
- **Acciones de cada fila:** «Editar» (botón chico secundario con lápiz), bloquear o desbloquear (solo ícono, con candado) y eliminar (solo ícono, de peligro). Si una acción no se puede hacer, se deshabilita y se explica en un `title` o un aviso.
- **Formulario por secciones:**
  - Cada sección es una grilla de `240px 1fr` con `gap: 28px`, `padding: 24px` y un borde entre secciones. A la izquierda van el h3 y una descripción de 14 px en `--texto-tenue`; a la derecha, los campos en `grid-template-columns: repeat(2, 1fr); gap: 18px 20px`.
  - A partir de 1024 px, cada sección pasa a una columna.
  - Los errores van arriba, en un aviso de error, y también junto a cada campo.
- **Tarjetas de rol:** grilla de 2 columnas con `gap: 10px`. Cada tarjeta tiene radio 14, borde 1,5 px y un botón de opción de 20 px a la izquierda. La elegida lleva borde `--activo`, fondo `--celeste-fondo` y `box-shadow: 0 0 0 1px var(--activo)`.
- **Importar CSV:**
  - La zona para soltar el archivo lleva borde punteado de 2 px en `--borde-fuerte`, radio 16, `padding: 28px`, fondo `--superficie-suave` y un ícono de 34 px en `--datos`.
  - El resultado va en 3 tarjetas (procesadas, importadas y rechazadas) con el número en 26 px/740, seguidas de la tabla de errores fila por fila.
- **Tipos de menú:** 3 tarjetas (`padding: 20px`, radio 16). Cada una tiene un cuadro de 48 px con radio 14 y el color del menú.
- **Ajustes:** filas de `260px 1fr` con `gap: 28px` y `padding: 22px 24px`. Los horarios van en una grilla de 2, cada uno con su ícono de comida y campos de hora de 68 × 36, centrados y tabulares, con error en rojo.

---

## 10. Responsive

| Ancho | Qué cambia |
|---|---|
| ≤ 1180 px | Se ocultan el chip de fecha y el texto de la marca, y las pestañas quedan con `padding: 0 12px`. Los indicadores pasan a 3 columnas. Los gráficos, la planilla y el detalle se apilan en una columna |
| ≤ 1024 px | Las grillas de 4 tarjetas pasan a 2, el login y los formularios por secciones a una columna y la tira de días muestra 7. El contenido baja a `padding: 24px 22px` |
| ≤ 900 px | **Las pestañas bajan a la barra inferior.** La barra superior queda en 66 px con el logo de 42 px y el contenido baja a `padding: 20px 18px` |
| ≤ 767 px | El texto base baja a 15 px y el título a 26 px. El encabezado de pantalla apila el botón a todo el ancho y el chip de usuario queda solo con el avatar. **Las tablas pasan a tarjetas**, los diálogos a `padding: 22px 20px` y los márgenes a 16 px por lado |

- Se diseña **mobile first** y nunca hay scroll horizontal de la página. Las planillas se desplazan **dentro** de su tarjeta.
- Respetá `env(safe-area-inset-*)` en las barras fijas (superior, inferior, de acción y avisos).

## 11. Modo oscuro

- Solo cambian los tokens (sección 3). Si algo se ve mal en oscuro, es que tiene un color fijo: reemplazalo por su variable.
- **Se mantienen** la barra celeste con su texto marino, los colores por comida (en su versión más clara) y el botón principal marino.
- Los avisos flotantes, la barra de selección y los tooltips usan `--texto` de fondo, así que se invierten solos.
- Para un estilo exclusivo del modo oscuro en un `.vue`, usá `:global([data-tema='oscuro']) .mi-clase { … }`.

## 12. Accesibilidad

- **Contraste AA** en todo el texto. `--texto-tenue` va solo sobre `--superficie`; sobre `--fondo` usá `--texto-suave`. Sobre la barra celeste, el texto es siempre `--barra-texto`, nunca blanco.
- **Foco visible:** `:focus-visible { outline: 2px solid var(--foco-borde); outline-offset: 2px; border-radius: 6px; }`. En los campos se usa el anillo `--foco`.
- **El color nunca va solo:** los estados llevan punto y palabra, los menús ícono y palabra, y las comidas ícono y nombre. La excepción dice «Excepción» además de ser ámbar.
- **Áreas táctiles** de 44 px o más en el portal y de 48 px o más en el kiosco (teclas de 74 y botón principal de 64).
- En el kiosco, el resultado de cada búsqueda se anuncia con `aria-live="polite"` y el foco vuelve al visor del DNI después de cada entrega.
- Los botones de solo ícono llevan `aria-label` y los halos `role="img"` con su `aria-label`.
- Las animaciones respetan `prefers-reduced-motion`.

---

## 13. Qué **no** hacer y checklist final

**No:**
- Colores hex sueltos en componentes, ni Bootstrap o Tailwind, ni sombras de una sola capa negras y duras.
- Texto blanco sobre la barra celeste, ámbar para algo que no sea excepción o corte, o rojo y verde fuera de los estados.
- Una caja con borde para cada bloque. Va una tarjeta por pantalla, con aire adentro.
- Leyendas que expliquen colores, ni subtítulos que repitan el título.
- Más de un botón principal por pantalla o diálogo.
- El `<input type="date">` nativo, ni el teclado del sistema en el kiosco.
- Pantallas en blanco mientras carga, ni errores técnicos a la vista.
- Fuentes que no sean Encode Sans, o Encode Sans sin el eje de ancho.
- Del dummy: el riel lateral marino ni lo que es de demostración.

**Checklist antes de terminar:**
- [ ] Todo color, sombra y radio sale de una variable de la sección 3.
- [ ] Se ve bien con `data-tema="oscuro"`.
- [ ] Se probó a 1280, 1024, 768 y 375 px de ancho, sin scroll horizontal de la página.
- [ ] Tiene estados de carga (esqueleto), vacío y error.
- [ ] Los botones de envío se deshabilitan mientras esperan la respuesta.
- [ ] Los números (DNI, horas, totales) son tabulares y con el formato de la sección 4.
- [ ] Hay foco visible al navegar con Tab.
- [ ] Los íconos de comida y menú van con su palabra y su color.
- [ ] El aviso de cada acción repite el verbo del botón.
- [ ] No hay estilos duplicados entre `base.css` y el `<style scoped>`.

---

## 14. Equivalencias: clase del dummy → clase del proyecto

Si la clase ya existe en `base.css` o en `LayoutPrincipal.vue`, usá la existente. Si no existe, usá el nombre sugerido.

| Dummy | Proyecto | | Dummy | Proyecto |
|---|---|---|---|---|
| `.btn` | `.boton .boton-secundario` | | `.sheet` | `.tarjeta` |
| `.btn.primary` | `.boton-primario` | | `.sheet-h` / `.sheet-b` | `.tarjeta-encabezado` / `.tarjeta-cuerpo` |
| `.btn.ghost` / `.link` | `.boton-fantasma` / `.boton-enlace` | | `.tbl` | `.tabla` |
| `.btn.danger` / `.danger-solid` | `.boton-peligro` / `.boton-peligro-lleno` | | `.note` | `.aviso` (+ `-info`, `-alerta`, `-error`, `-ok`) |
| `.field` / `.input` | `.campo` / `.control` | | `.toast` | `AvisosFlotantes.vue` |
| `.err` / `.hint` | `.error-campo` / `.ayuda-campo` | | `.dlg` / `.drawer` | `.dialogo` / `.panel-lateral` |
| `.box` / `.switch` / `.radio` | `.casilla` / `.interruptor` / `.radio` | | `.skel` / `.empty` | `.esqueleto` / `.vacio` |
| `.pill` (+ `.pend`, `.ok`, `.rej`, `.exc`, `.off`) | `.pastilla` (+ `-revisar`, `-autorizado`, `-rechazado`, `-excepcion`, `-inactivo`) | | `.halo` | `Halo.vue` |
| `.menu-tag` (+ `.G`, `.V`, `.C`) | `.etiqueta-menu` (+ `.general`, `.vegetariano`, `.celiaco`) | | `.actionbar` / `.bulkbar` | `.barra-accion` / `.barra-seleccion` |
| `.tag-r` / `.tag-e` | `.sello-r` / `.sello-e` | | `.appbar` / `.tabs` / `.tab` | `.barra` / `.pestanas` / `.pestana` |
| `.badge` | `.contador` | | `.bottom-nav` | `.barra-inferior` |
| `.seg` / `.chip` | `.segmentado` / `.chip-filtro` | | `.user-chip` / `.date-chip` | `.chip-usuario` / `.fecha` |
| `.page-head` / `.page-ic` | `EncabezadoPagina.vue` (`.encabezado` / `.cuadro`) | | `.hero-band` | `.banda` |
| `.crumbs` | `.migas` | | `.content` | `.contenido` |
| `.kpi` | `.indicador` | | `.cmp` / `.dt` | `.tarjeta-comida` |
| `.req-row` / `.datebox` | `.fila-pedido` / `.caja-fecha` | | `.corte` / `.quota-strip` | `.tarjeta-corte` / `.franja-cupos` |
| `.cell` (planilla) | `.celda-planilla` | | `.dchip` / `.sday` | `.chip-dia` / `.dia-tira` |
| `.mcell` (semana) | `.celda-semana` | | `.acell` (autorizar) | `.celda-autorizar` |
| `.stepper` / `.pager` | `.selector-numero` / `.paginador` | | `.tl` | `.linea-tiempo` |
| `.key` / `.keypad` / `.k-display` | `.tecla` / `.teclado` / `.visor-dni` | | `.k-tray` / `.pcard` / `.mtile` | `.bandeja` / `.ficha-persona` / `.mosaico-comida` |
| `.meal-desayuno` … | `.comida-desayuno` … (color de texto) | | `.m-desayuno` … | `.fondo-desayuno` … (define `--c` y `--c-fondo`) |

---

## 15. Dónde ver cada pantalla

**Dummy** (`propuestas-diseno/Sistema_de_Alimentacion_dummy.html`): se abre en el navegador y es navegable. El botón ámbar de abajo a la izquierda cambia de rol y de estado (solo existe en el prototipo).

**PDF** (`propuestas-diseno/Maquetas_v3_Sistema_de_Alimentacion-1.pdf`), por página:

| Página | Pantalla | Página | Pantalla |
|---|---|---|---|
| 03 | **Sistema visual** (colores, tipografía, componentes) | 29 | Pedidos del día (Alimentación) |
| 04 | Mapa por rol | 30 | Semana completa |
| 05 | Ingresar | 31 | Calendario con días marcados |
| 06 | Mantenimiento y estados de error | 32 | Autorización masiva |
| 08 | Kiosco: buscar por DNI | 33 | Revisar un pedido |
| 09–10 | Kiosco: retiro de varias personas y de un tercero | 34 | Confirmar la autorización |
| 11 | Kiosco: resumen antes de confirmar | 35 | Rechazar un pedido |
| 12 | Kiosco: entrega registrada | 36 | El pedido cambió (409) |
| 13 | Kiosco: errores (409, 400, DNI inexistente) | 37 | Cupos por sector |
| 14 | Kiosco: buscar por sector o por nombre | 38 | Almuerzos de residentes |
| 15–16 | Kiosco: turno y totales; sin conexión y cambio de comida | 39–41 | Reportes y CSV |
| 17 | Kiosco en tablet vertical | 43 | App privada: Usuarios |
| 19 | Pedidos del sector (Jefe) | 44 | App privada: validaciones del usuario |
| 20–21 | Nuevo pedido: planilla semanal y mensual | 45 | App privada: Sectores |
| 22–23 | Detalle por día y pedido enviado | 46 | App privada: Importar personal |
| 24 | Detalle de un pedido | 47 | App privada: Ajustes |
| 25–26 | Personal del sector y cupos (Jefe) | 48 | Modo oscuro |
| 27 | Jefe en el celular | | |
