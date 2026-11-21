"""Genera la coleccion de Postman (v2.1) para probar la API de entregas."""
import json
import sys

BASE = "{{base_url}}/api"
JSON_HDR = {"key": "Content-Type", "value": "application/json"}
CSRF_HDR = {"key": "X-CSRF-TOKEN", "value": "{{csrf}}"}


def req(name, method, path, body=None, tests="", csrf=True, follow=True):
    headers = []
    if body is not None:
        headers.append(JSON_HDR)
    if method != "GET" and csrf:
        headers.append(CSRF_HDR)
    request = {"method": method, "header": headers, "url": BASE + path}
    if body is not None:
        request["body"] = {"mode": "raw", "raw": body if isinstance(body, str) else json.dumps(body, ensure_ascii=False, indent=2),
                           "options": {"raw": {"language": "json"}}}
    item = {"name": name, "request": request,
            "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": tests.strip().splitlines()}}]}
    if not follow:
        item["protocolProfileBehavior"] = {"followRedirects": False}
    return item


def folder(name, items):
    return {"name": name, "item": items}


def status(code):
    return f'pm.test("status {code}", () => pm.response.to.have.status({code}));\n'


def error_contiene(texto):
    return (f'pm.test("error menciona \\"{texto}\\"", () => '
            f'pm.expect(pm.response.json().detalle).to.include("{texto}"));\n')


LOGIN = """
pm.test("status 200", () => pm.response.to.have.status(200));
let csrf = pm.cookies.get("csrf_access_token");
if (!csrf) {
  const sc = pm.response.headers.filter(h => h.key.toLowerCase() === "set-cookie").map(h => h.value).join(";");
  const m = sc.match(/csrf_access_token=([^;]+)/);
  csrf = m && m[1];
}
pm.test("cookie csrf_access_token presente", () => pm.expect(csrf).to.be.a("string").and.not.empty);
pm.environment.set("csrf", csrf);
const d = new Date();
pm.environment.set("hoy", `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`);
"""

def login(name, email, segundos=None):
    tests = LOGIN
    if segundos:
        tests += f'pm.test("la sesion dura {segundos} s", () => pm.expect(pm.response.json().data.expira_en).to.eql({segundos}));\n'
    return req(name, "POST", "/auth/login", {"email": email, "password": "test1234"}, tests, csrf=False)


P = lambda i: f"{{{{p{i}_id}}}}"          # {{p0_id}}
NUM = lambda v: f"__NUM__{v}__"            # placeholder para ids numericos sin comillas


def body(d):
    raw = json.dumps(d, ensure_ascii=False, indent=2)
    # "__NUM__{{p0_id}}__" -> {{p0_id}} (numero en el JSON final)
    import re
    return re.sub(r'"__NUM__(.*?)__"', r"\1", raw)


ALM = NUM("{{almuerzo_id}}")
CENA = NUM("{{cena_id}}")
pid = lambda i: NUM(P(i))

DETALLE_ENTREGA = """
const d = pm.response.json().data;
pm.test("tiene responsable y personas", () => { pm.expect(d).to.have.property("responsable"); pm.expect(d.personas).to.be.an("array"); });
pm.test("ya no devuelve id_menu ni id_sector", () => { pm.expect(d).to.not.have.property("id_menu"); pm.expect(d).to.not.have.property("id_sector"); });
"""

items = []

items.append(folder("0 - Login", [login("Login Sector Comedor (comedor1): sesion de 12 h", "comedor1@test.com", 43200)]))

# ---------- POST: validaciones (no crean nada) ----------
items.append(folder("1 - POST validaciones del responsable (400)", [
    req("Varias personas sin responsable", "POST", "/deliveries/",
        body({"personas": [pid(0), pid(1)], "id_tipo_comida": ALM}),
        status(400) + error_contiene("obligatorio")),
    req("Varias personas con responsable {} vacio", "POST", "/deliveries/",
        body({"personas": [pid(0), pid(1)], "id_tipo_comida": ALM, "responsable": {}}),
        status(400) + error_contiene("obligatorio")),
    req("Responsable person_id que no esta en personas", "POST", "/deliveries/",
        body({"personas": [pid(0), pid(1)], "id_tipo_comida": ALM, "responsable": {"person_id": pid(2)}}),
        status(400) + error_contiene("entre las personas")),
    req("Responsable con person_id y datos de tercero", "POST", "/deliveries/",
        body({"personas": [pid(0)], "id_tipo_comida": ALM,
              "responsable": {"person_id": pid(0), "dni": "30123456", "nombre": "Ana", "apellido": "Perez"}}),
        status(400) + error_contiene("no ambos")),
    req("Responsable que no es objeto", "POST", "/deliveries/",
        body({"personas": [pid(0)], "id_tipo_comida": ALM, "responsable": "Ana"}),
        status(400) + error_contiene("objeto")),
    req("Responsable objeto sin campos validos", "POST", "/deliveries/",
        body({"personas": [pid(0)], "id_tipo_comida": ALM, "responsable": {"otro": 1}}),
        status(400) + error_contiene("person_id")),
    req("Tercero con DNI con letras", "POST", "/deliveries/",
        body({"personas": [pid(4)], "id_tipo_comida": ALM, "responsable": {"dni": "12ab5678", "nombre": "Ana", "apellido": "Perez"}}),
        status(400) + error_contiene("DNI inválido")),
    req("Tercero con DNI de 6 digitos", "POST", "/deliveries/",
        body({"personas": [pid(4)], "id_tipo_comida": ALM, "responsable": {"dni": "123456", "nombre": "Ana", "apellido": "Perez"}}),
        status(400) + error_contiene("DNI inválido")),
    req("Tercero sin apellido", "POST", "/deliveries/",
        body({"personas": [pid(4)], "id_tipo_comida": ALM, "responsable": {"dni": "30123456", "nombre": "Ana"}}),
        status(400) + error_contiene("obligatorios")),
]))

items.append(folder("2 - POST validaciones de campos (422)", [
    req("Personas vacia", "POST", "/deliveries/",
        body({"personas": [], "id_tipo_comida": ALM}), status(422)),
    req("Personas con objetos en lugar de ids", "POST", "/deliveries/",
        body({"personas": [{"id": 1}], "id_tipo_comida": ALM}), status(422) + error_contiene("enteros")),
    req("Personas repetidas", "POST", "/deliveries/",
        body({"personas": [pid(0), pid(0)], "id_tipo_comida": ALM, "responsable": {"person_id": pid(0)}}),
        status(422) + error_contiene("repetidos")),
    req("Persona inexistente", "POST", "/deliveries/",
        body({"personas": [99999], "id_tipo_comida": ALM}), status(422) + error_contiene("99999")),
    req("Tipo de comida inexistente", "POST", "/deliveries/",
        body({"personas": [pid(0)], "id_tipo_comida": 999}), status(422) + error_contiene("999")),
]))

items.append(folder("3 - POST autorizaciones (400 con todas las personas)", [
    req("Rechazada + sin solicitud: informa las 2 personas y la comida", "POST", "/deliveries/",
        body({"personas": [pid(3), pid(6)], "id_tipo_comida": ALM, "responsable": {"person_id": pid(3)}}),
        status(400) + """
const err = pm.response.json().errores;
pm.test("devuelve una lista con las 2 personas", () => { pm.expect(err).to.be.an("array").with.lengthOf(2); });
pm.test("menciona ambos DNI", () => { const t = JSON.stringify(err); pm.expect(t).to.include(pm.environment.get("p3_dni")); pm.expect(t).to.include(pm.environment.get("p6_dni")); });
pm.test("informa errores_por_persona con el person_id de cada una", () => {
  const ids = pm.response.json().errores_por_persona.map(e => e.person_id).sort();
  pm.expect(ids).to.eql([Number(pm.environment.get("p3_id")), Number(pm.environment.get("p6_id"))].sort());
});
pm.test("menciona la comida (Almuerzo) y no un objeto", () => { const t = JSON.stringify(err); pm.expect(t).to.include("Almuerzo"); pm.expect(t).to.not.include("<TipoDeComida"); });
"""),
    req("Persona con cena pendiente (Confirmado) no autorizada", "POST", "/deliveries/",
        body({"personas": [pid(6)], "id_tipo_comida": CENA}),
        status(400) + error_contiene("Cena")),
]))

# ---------- POST: casos exitosos ----------
items.append(folder("4 - POST entregas exitosas (201)", [
    req("Individual sin responsable; manda id_menu e id_sector (se ignoran)", "POST", "/deliveries/",
        body({"personas": [pid(2)], "id_tipo_comida": ALM, "id_menu": 1, "id_sector": 99}),
        status(201) + """
const d = pm.response.json().data;
pm.environment.set("entrega_individual", d.id);
pm.test("responsable por defecto = la unica persona", () => { pm.expect(d.responsable.tipo).to.eql("personal"); pm.expect(d.responsable.person_id).to.eql(Number(pm.environment.get("p2_id"))); });
pm.test("responsable trae dni, nombre y apellido", () => { pm.expect(d.responsable.dni).to.eql(pm.environment.get("p2_dni")); pm.expect(d.responsable.nombre).to.be.a("string"); pm.expect(d.responsable.apellido).to.be.a("string"); });
pm.test("menu tomado de la solicitud (Celiaco), no del id_menu enviado", () => { pm.expect(d.personas).to.have.lengthOf(1); pm.expect(d.personas[0].menu.id).to.eql(Number(pm.environment.get("menu_celiaco"))); });
pm.test("no devuelve id_menu ni id_sector", () => { pm.expect(d).to.not.have.property("id_menu"); pm.expect(d).to.not.have.property("id_sector"); });
"""),
    req("Grupal (2 personas) con responsable person_id", "POST", "/deliveries/",
        body({"personas": [pid(0), pid(1)], "id_tipo_comida": ALM, "responsable": {"person_id": pid(1)}}),
        status(201) + """
const d = pm.response.json().data;
pm.environment.set("entrega_grupal", d.id);
pm.test("responsable = persona 1", () => pm.expect(d.responsable.person_id).to.eql(Number(pm.environment.get("p1_id"))));
pm.test("2 personas con su menu (General y Vegetariano)", () => {
  pm.expect(d.personas).to.have.lengthOf(2);
  const menus = d.personas.map(p => p.menu.id).sort();
  pm.expect(menus).to.eql([Number(pm.environment.get("menu_general")), Number(pm.environment.get("menu_vegetariano"))].sort());
});
pm.test("cada persona trae person_id, dni, nombre, apellido y menu.nombre", () => d.personas.forEach(p => {
  pm.expect(p).to.include.all.keys("person_id", "dni", "nombre", "apellido", "menu"); pm.expect(p.menu.nombre).to.be.a("string");
}));
"""),
    req("Con tercero (DNI con cero adelante, nombre con espacios)", "POST", "/deliveries/",
        body({"personas": [pid(4)], "id_tipo_comida": ALM,
              "responsable": {"dni": "01234567", "nombre": "  Ana ", "apellido": "Pérez"}}),
        status(201) + """
const d = pm.response.json().data;
pm.environment.set("entrega_tercero", d.id);
pm.test("responsable tipo tercero", () => pm.expect(d.responsable.tipo).to.eql("tercero"));
pm.test("DNI conserva el cero adelante (string)", () => pm.expect(d.responsable.dni).to.eql("01234567"));
pm.test("nombre sin espacios sobrantes", () => pm.expect(d.responsable.nombre).to.eql("Ana"));
pm.test("persona con menu Vegetariano", () => pm.expect(d.personas[0].menu.id).to.eql(Number(pm.environment.get("menu_vegetariano"))));
"""),
    req("Misma persona, otra comida (Cena)", "POST", "/deliveries/",
        body({"personas": [pid(0)], "id_tipo_comida": CENA}),
        status(201) + 'pm.environment.set("entrega_cena", pm.response.json().data.id);\n'),
]))

# ---------- POST: ya entregadas ----------
items.append(folder("5 - POST ya entregadas (409 con todas las personas)", [
    req("Repite la entrega individual", "POST", "/deliveries/",
        body({"personas": [pid(2)], "id_tipo_comida": ALM}),
        status(409) + """
const err = pm.response.json().errores;
pm.test("lista con 1 error", () => pm.expect(err).to.be.an("array").with.lengthOf(1));
pm.test("menciona DNI y Almuerzo", () => { pm.expect(err[0]).to.include(pm.environment.get("p2_dni")); pm.expect(err[0]).to.include("Almuerzo"); });
pm.test("errores_por_persona trae el person_id y el mensaje", () => {
  const e = pm.response.json().errores_por_persona; pm.expect(e).to.have.lengthOf(1);
  pm.expect(e[0].person_id).to.eql(Number(pm.environment.get("p2_id"))); pm.expect(e[0].mensaje).to.include("Almuerzo");
});
pm.test("formato { error, detalle }", () => { const r = pm.response.json(); pm.expect(r.error).to.eql("Conflict"); pm.expect(r.detalle).to.be.a("string"); });
pm.test("mensaje sin doble espacio (typo corregido)", () => pm.expect(err[0]).to.include("retiró su comida para"));
"""),
    req("Repite la grupal: informa las 2 personas", "POST", "/deliveries/",
        body({"personas": [pid(0), pid(1)], "id_tipo_comida": ALM, "responsable": {"person_id": pid(0)}}),
        status(409) + 'pm.test("lista con 2 errores", () => pm.expect(pm.response.json().errores).to.have.lengthOf(2));\n'),
    req("Mezcla entregada + pendiente: no registra nada", "POST", "/deliveries/",
        body({"personas": [pid(0), pid(5)], "id_tipo_comida": ALM, "responsable": {"person_id": pid(5)}}),
        status(409) + 'pm.test("solo informa la persona ya entregada", () => pm.expect(pm.response.json().errores).to.have.lengthOf(1));\n'),
]))

# ---------- GET detalle ----------
items.append(folder("6 - GET /deliveries/{id}", [
    req("Detalle de la grupal", "GET", "/deliveries/{{entrega_grupal}}/", None,
        status(200) + DETALLE_ENTREGA + 'pm.test("2 personas", () => pm.expect(pm.response.json().data.personas).to.have.lengthOf(2));\n'),
    req("Detalle de la entrega con tercero", "GET", "/deliveries/{{entrega_tercero}}/", None,
        status(200) + DETALLE_ENTREGA + 'pm.test("responsable tercero con DNI 01234567", () => pm.expect(pm.response.json().data.responsable.dni).to.eql("01234567"));\n'),
    req("Entrega inexistente", "GET", "/deliveries/99999/", None, status(404)),
    req("Sin barra final (como en el enunciado), sin seguir redirecciones", "GET", "/deliveries/{{entrega_grupal}}", None,
        'pm.test("responde 200 sin redirigir", () => pm.response.to.have.status(200));\n', follow=False),
]))

# ---------- GET listado ----------
LISTA = """
const r = pm.response.json();
pm.test("cada entrega trae responsable y personas con menu", () => r.entregas.forEach(e => {
  pm.expect(e).to.have.property("responsable"); pm.expect(e.personas).to.be.an("array").that.is.not.empty;
  e.personas.forEach(p => pm.expect(p.menu).to.have.property("nombre"));
}));
"""
total = lambda n: f'pm.test("total = {n}", () => pm.expect(pm.response.json().total).to.eql({n}));\n'
items.append(folder("7 - GET /deliveries (listado)", [
    req("Hoy (sin filtros)", "GET", "/deliveries/", None, status(200) + total(4) + LISTA),
    req("Filtro tipo_comida_id = Cena", "GET", "/deliveries/?tipo_comida_id={{cena_id}}", None, status(200) + total(1)),
    req("Filtro id_sector = Laboratorio", "GET", "/deliveries/?id_sector={{p0_sector}}", None, status(200) + total(4)),
    req("Filtro id_sector = Quirofano (sin entregas)", "GET", "/deliveries/?id_sector={{p6_sector}}", None, status(200) + total(0)),
    req("Fecha sin entregas", "GET", "/deliveries/?fecha=2000-01-01", None, status(200) + total(0)),
    req("Fecha con formato invalido", "GET", "/deliveries/?fecha=17-11-2026", None, status(400)),
    req("Paginacion por_pagina=2", "GET", "/deliveries/?por_pagina=2&page=2", None,
        status(200) + total(4) + 'pm.test("2 entregas en la pagina 2", () => pm.expect(pm.response.json().entregas).to.have.lengthOf(2));\n'),
    req("Sin barra final", "GET", "/deliveries", None,
        'pm.test("responde 200 sin redirigir", () => pm.response.to.have.status(200));\n', follow=False),
]))

# ---------- GET resumen ----------
RESUMEN = """
const r = pm.response.json().data;
const fila = (comida, menu) => r.resumen.find(x => x.tipo_comida_id === Number(pm.environment.get(comida)) && x.tipo_menu_id === Number(pm.environment.get(menu))) || {autorizadas: 0, entregadas: 0};
const espera = (comida, menu, aut, ent) => pm.test(`${comida}/${menu}: autorizadas ${aut}, entregadas ${ent}`, () => {
  const f = fila(comida, menu); pm.expect([f.autorizadas, f.entregadas]).to.eql([aut, ent]);
});
"""
items.append(folder("8 - GET /deliveries/summary", [
    req("Resumen de hoy (por comida y menu)", "GET", "/deliveries/summary/", None, status(200) + RESUMEN + """
espera("almuerzo_id", "menu_general", 1, 1);
espera("almuerzo_id", "menu_vegetariano", 2, 2);
espera("almuerzo_id", "menu_celiaco", 2, 1);
espera("cena_id", "menu_general", 1, 1);
pm.test("totales: 6 autorizadas, 5 entregadas", () => pm.expect([r.total_autorizadas, r.total_entregadas]).to.eql([6, 5]));
"""),
    req("Resumen filtrado por Almuerzo", "GET", "/deliveries/summary/?fecha={{hoy}}&tipo_comida_id={{almuerzo_id}}", None, status(200) + RESUMEN + """
pm.test("totales: 5 autorizadas, 4 entregadas", () => pm.expect([r.total_autorizadas, r.total_entregadas]).to.eql([5, 4]));
"""),
    req("Resumen filtrado por sector Quirofano", "GET", "/deliveries/summary/?id_sector={{p6_sector}}", None, status(200) + RESUMEN + """
pm.test("totales: 0 autorizadas, 0 entregadas", () => pm.expect([r.total_autorizadas, r.total_entregadas]).to.eql([0, 0]));
"""),
    req("Sin barra final", "GET", "/deliveries/summary", None,
        'pm.test("responde 200 sin redirigir", () => pm.response.to.have.status(200));\n', follow=False),
]))

# ---------- anulacion ----------
items.append(folder("9 - Anular una entrega (comedor1)", [
    req("Anula la entrega de la cena", "POST", "/deliveries/{{entrega_cena}}/cancel/", None, status(200) + """
const d = pm.response.json().data;
pm.test("queda anulada, con fecha de anulacion", () => { pm.expect(d.anulada).to.eql(true); pm.expect(d.anulada_en).to.be.a("string"); });
pm.test("conserva a la persona que tenia", () => { pm.expect(d.personas).to.have.lengthOf(1); pm.expect(d.personas[0].person_id).to.eql(Number(pm.environment.get("p0_id"))); });
"""),
    req("Anularla otra vez da 409", "POST", "/deliveries/{{entrega_cena}}/cancel/", None, status(409)),
    req("Anular una que no existe da 404", "POST", "/deliveries/99999/cancel/", None, status(404)),
    req("El listado ya no la incluye (3 entregas)", "GET", "/deliveries/", None, status(200) + total(3)),
    req("...salvo con incluir_anuladas=true (4)", "GET", "/deliveries/?incluir_anuladas=true", None, status(200) + total(4)),
    req("El detalle de la anulada sigue disponible", "GET", "/deliveries/{{entrega_cena}}/", None,
        status(200) + 'pm.test("anulada", () => pm.expect(pm.response.json().data.anulada).to.eql(true));\n'),
    req("El resumen ya no cuenta la cena como entregada", "GET", "/deliveries/summary/", None, status(200) + RESUMEN + """
espera("cena_id", "menu_general", 1, 0);
pm.test("totales: 6 autorizadas, 4 entregadas", () => pm.expect([r.total_autorizadas, r.total_entregadas]).to.eql([6, 4]));
"""),
    req("La comida anulada se puede volver a entregar", "POST", "/deliveries/",
        body({"personas": [pid(0)], "id_tipo_comida": CENA}), status(201)),
]))

# ---------- consultas del kiosco ----------
RANGO = "fecha_desde={{hoy}}&fecha_hasta={{hoy}}"
por_tipo = 'const por = Object.fromEntries(pm.response.json().comidas.map(c => [c.tipo_comida, c]));\n'
items.append(folder("10 - Consultas del kiosco (comedor1)", [
    req("GET /deliveries/config: tope de personas", "GET", "/deliveries/config/", None, status(200) + """
pm.test("max_personas = 20", () => pm.expect(pm.response.json().max_personas).to.eql(20));
"""),
    req("POST con 21 personas supera el tope (400)", "POST", "/deliveries/",
        body({"personas": [NUM(i) for i in range(1, 22)], "id_tipo_comida": ALM}),
        status(400) + error_contiene("hasta 20")),
    req("meal-requests: comida RECHAZADA (p3)", "GET", "/meal-requests/?dni={{p3_dni}}&" + RANGO, None,
        status(200) + por_tipo + """
pm.test("el almuerzo figura como rechazado", () => { const c = por[Number(pm.environment.get("almuerzo_id"))]; pm.expect(c.estado).to.eql("rechazado"); pm.expect(c.ya_entregada).to.eql(false); });
"""),
    req("meal-requests: comida POR AUTORIZAR (p6)", "GET", "/meal-requests/?dni={{p6_dni}}&" + RANGO, None,
        status(200) + por_tipo + """
pm.test("la cena figura como confirmado y no hay almuerzo", () => { pm.expect(por[Number(pm.environment.get("cena_id"))].estado).to.eql("confirmado"); pm.expect(por).to.not.have.property(pm.environment.get("almuerzo_id")); });
"""),
    req("meal-requests: comida ENTREGADA con su hora (p0)", "GET", "/meal-requests/?dni={{p0_dni}}&" + RANGO, None,
        status(200) + por_tipo + """
pm.test("el almuerzo esta entregado y trae entregada_en", () => { const c = por[Number(pm.environment.get("almuerzo_id"))]; pm.expect(c.ya_entregada).to.eql(true); pm.expect(c.entregada_en).to.be.a("string"); });
pm.test("trae person_id, menu y sector", () => { const c = Object.values(por)[0]; pm.expect(c.persona.id).to.be.a("number"); pm.expect(c.menu.nombre).to.be.a("string"); pm.expect(c.sector_id).to.be.a("number"); });
"""),
    req("meal-requests: filtro estado=rechazado", "GET", "/meal-requests/?estado=rechazado&" + RANGO, None,
        status(200) + 'pm.test("solo rechazadas", () => pm.response.json().comidas.forEach(c => pm.expect(c.estado).to.eql("rechazado")));\n'),
    req("meal-requests: estado invalido (400)", "GET", "/meal-requests/?estado=pendiente&" + RANGO, None, status(400)),
    req("meal-requests: sin filtros (400)", "GET", "/meal-requests/", None, status(400)),
    req("authorized-meals sigue devolviendo solo autorizadas (p3 no aparece)", "GET", "/authorized-meals/?dni={{p3_dni}}&" + RANGO, None,
        status(200) + 'pm.test("sin resultados para la rechazada", () => pm.expect(pm.response.json().comidas).to.have.lengthOf(0));\n'),
    req("authorized-meals: trae person_id, menu y sector (p1)", "GET", "/authorized-meals/?dni={{p1_dni}}&" + RANGO, None,
        status(200) + """
const c = pm.response.json().comidas[0];
pm.test("estado autorizado con persona.id, menu y sector_id", () => { pm.expect(c.estado).to.eql("autorizado"); pm.expect(c.persona.id).to.eql(Number(pm.environment.get("p1_id"))); pm.expect(c.menu.nombre).to.be.a("string"); pm.expect(c.sector_id).to.be.a("number"); });
pm.test("no trae entregada_en (solo meal-requests)", () => pm.expect(c).to.not.have.property("entregada_en"));
"""),
    req("authorized-meals/{id}: trae id_tipo_comida y ya_entregada", "GET", "/authorized-meals/{{p0_id}}?fecha={{hoy}}", None,
        status(200) + 'pm.test("campos nuevos", () => pm.response.json().forEach(c => { pm.expect(c.id_tipo_comida).to.be.a("number"); pm.expect(c.ya_entregada).to.be.a("boolean"); }));\n'),
    req("sectores-pendientes de almuerzo (queda solo p5)", "GET", "/authorized-meals/sectores-pendientes?tipo_comida={{almuerzo_id}}&fecha={{hoy}}", None,
        status(200) + """
const s = pm.response.json().find(x => x.id === Number(pm.environment.get("p0_sector")));
pm.test("el sector tiene 1 pendiente", () => pm.expect(s.pendientes).to.eql(1));
"""),
    req("sectores-pendientes sin tipo de comida (400)", "GET", "/authorized-meals/sectores-pendientes", None, status(400)),
    req("GET /personal por DNI (lo usa el kiosco para quien no tiene pedidos)", "GET", "/personal?dni={{p6_dni}}&estado=activo", None,
        status(200) + 'pm.test("encuentra a la persona", () => pm.expect(pm.response.json().data.some(p => String(p.dni) === pm.environment.get("p6_dni"))).to.eql(true));\n'),
    req("health (publico)", "GET", "/health", None, status(200) + 'pm.test("estado ok", () => pm.expect(pm.response.json().estado).to.eql("ok"));\n'),
]))

# ---------- alcance por rol ----------
items.append(folder("11 - Quien ve y quien anula", [
    login("Login Sector Comedor 2 (comedor2)", "comedor2@test.com", 43200),
    req("comedor2 no ve las entregas de comedor1", "GET", "/deliveries/", None, status(200) + total(0)),
    req("comedor2 no puede anular una entrega de comedor1 (403)", "POST", "/deliveries/{{entrega_grupal}}/cancel/", None, status(403)),
    login("Login Servicio Alimentacion", "alimentacion@test.com", 3600),
    req("Alimentacion ve todas las entregas de hoy (4)", "GET", "/deliveries/", None, status(200) + total(4)),
    req("...y con las anuladas (5)", "GET", "/deliveries/?incluir_anuladas=true", None, status(200) + total(5)),
    req("Alimentacion no puede anular (403 por permiso)", "POST", "/deliveries/{{entrega_grupal}}/cancel/", None, status(403)),
    req("Alimentacion no ve el tope (403: no registra entregas)", "GET", "/deliveries/config/", None, status(403)),
]))

# ---------- Seguridad ----------
items.append(folder("12 - Autenticacion y permisos", [
    req("POST sin header X-CSRF-TOKEN", "POST", "/deliveries/",
        body({"personas": [pid(5)], "id_tipo_comida": ALM}), status(401), csrf=False),
    login("Login Servicio Alimentacion (sin delivery_new)", "alimentacion@test.com"),
    req("POST con rol sin permiso delivery_new", "POST", "/deliveries/",
        body({"personas": [pid(5)], "id_tipo_comida": ALM}), status(403)),
    req("GET resumen con Servicio Alimentacion (tiene permiso)", "GET", "/deliveries/summary/", None, status(200)),
]))

coleccion = {
    "info": {"name": "API Entregas - pruebas de cambios", "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
    "item": items,
}
with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(coleccion, f, ensure_ascii=False, indent=2)
print("requests:", sum(len(f["item"]) for f in items))
