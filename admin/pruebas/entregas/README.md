# Pruebas de la API de entregas

Colección de Postman (`API_Entregas.postman_collection.json`) con 75 requests y 163 comprobaciones sobre:
entregas (responsable, errores con todas las personas, entregas dobles), anulación, alcance por rol
(Sector Comedor ve solo las propias, Servicio de Alimentación ve todas), resumen autorizadas/entregadas,
y las consultas que usa el kiosco (`meal-requests`, `authorized-meals`, `sectores-pendientes`, `health`).

## Cómo correrla

1. Levantar la aplicación con una base **limpia** (recién creada: `flask reset-db`).
2. Cargar los datos de prueba de hoy y generar el environment con los ids:

   ```bash
   cd admin
   PYTHONPATH=. python pruebas/entregas/fixture_entregas.py pruebas/entregas/entregas_test.postman_environment.json
   ```

   (En PowerShell: `$env:PYTHONPATH="."` antes del comando. Hace falta para que encuentre el paquete `src`.)

   El script borra las entregas y marca como borradas las solicitudes de hoy y de días futuros que deja el seed, y crea las suyas
   (así los totales de las pruebas son exactos). **Usarlo solo en una base de pruebas.**
3. Importar la colección y el environment en Postman, o correrlos con Newman. Por defecto apuntan a
   `http://127.0.0.1:5055` (`base_url` del environment; se cambia ahí si la app corre en otro puerto):

   ```bash
   npx newman run pruebas/entregas/API_Entregas.postman_collection.json \
       -e pruebas/entregas/entregas_test.postman_environment.json
   ```

Hay que volver a correr el paso 2 antes de cada corrida: la colección crea y anula entregas.

`generar_coleccion.py` genera la colección (`python generar_coleccion.py salida.json`); se edita ahí y no el JSON.
