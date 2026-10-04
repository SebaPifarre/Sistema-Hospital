# Grupo 27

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