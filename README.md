# Sistema de Préstamo de Equipos de Laboratorio

**Proyecto N.º 11 · Ingeniería de Software**  
Universidad Mayor de San Andrés (UMSA) · Facultad de Ciencias Puras y Naturales · Carrera de Informática

Aplicación académica de uso local para la persona responsable del laboratorio. Permite mantener inventario y categorías, gestionar prestatarios, registrar préstamos y devoluciones, y reservar aulas de computación.

## Instalación

Se requiere Python 3.11 o superior y un servidor local de PostgreSQL. La aplicación usa Flask, Flask-SQLAlchemy y psycopg 3. Las vistas Jinja2 cargan Bootstrap 5 y Bootstrap Icons desde el proyecto, por lo que las pantallas funcionan sin conexión a Internet una vez instaladas las dependencias.

### 1. Crear el entorno virtual

Windows con PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Si PowerShell bloquea la activación, ejecuta los comandos de Python con `.\.venv\Scripts\python.exe`.

Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Preparar PostgreSQL

En este equipo se usa la base `BDINGSOFT3` del PostgreSQL local. Si necesitas crearla en otra instalación, ejecuta este comando en **SQL Shell (psql)** con el usuario administrador. Las comillas conservan el nombre en mayúsculas.

```sql
CREATE DATABASE "BDINGSOFT3";
```

Copia [.env.example](.env.example) a `.env` mediante `Copy-Item .env.example .env` en Windows o `cp .env.example .env` en Linux. Escribe la contraseña del usuario de PostgreSQL en `DB_PASSWORD`.

```dotenv
DATABASE_ENABLED=false
DB_HOST=localhost
DB_PORT=5432
DB_DATABASE=BDINGSOFT3
DB_USERNAME=postgres
DB_PASSWORD=
DB_SCHEMA=public
```

[config/env.py](config/env.py) carga el `.env` de la raíz y valida el puerto, el esquema y `DATABASE_ENABLED`. Flask expone ese indicador como valor booleano y usa las variables `DB_*` al consultar la base o ejecutar una migración.

Genera la clave de sesión y guarda el valor en `SECRET_KEY` en `.env`. Este archivo queda excluido del control de versiones.

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Inicializar y ejecutar

Desde la carpeta del proyecto y con el entorno virtual activo

```bash
python -m flask --app app db upgrade
python -m database.seed.demo
python app.py
```

La revisión `0001` crea las cinco tablas del inventario y los préstamos. La revisión `0002` agrega `laboratorios` y `reservas_laboratorio`. Flask-Migrate guarda la revisión aplicada en la tabla técnica `alembic_version`. Puedes consultarla con `python -m flask --app app db current`.

Abre [el sistema en el navegador](http://127.0.0.1:5000/). Flask escucha en `127.0.0.1`. Los usuarios de la aplicación son prestatarios registrados por la persona encargada del laboratorio.

La carga con `python -m database.seed.demo` es opcional. En una base nueva, el script crea 5 categorías, 15 equipos, 2 aulas, 10 prestatarios ficticios, 7 préstamos y 3 devoluciones. Incluye 4 préstamos activos, 2 vencidos al momento de la carga y 3 equipos en mantenimiento. Las fechas de ejemplo se calculan al cargar el lote. Una segunda ejecución reutiliza los registros de demostración existentes.

### Restaurar la demostración desde el volcado

Como alternativa a la inicialización con datos ficticios, restaura el volcado en una base **vacía** con PostgreSQL 17 o superior y el cliente `psql` de esa versión. El volcado contiene las tablas, restricciones, índices y datos ficticios. [demo_postgresql.sql](database/seed/demo_postgresql.sql)

```bash
psql -h localhost -p 5432 -U postgres -W -d BDINGSOFT3 --single-transaction -v ON_ERROR_STOP=1 -f database/seed/demo_postgresql.sql
python -m flask --app app db stamp 0001
python -m flask --app app db upgrade
```

El volcado incluido ya contiene el esquema de la revisión `0001`. El comando `stamp` registra esa revisión en la base indicada por las variables `DB_*`. Si tienes una base creada con el inicializador anterior, verifica que su esquema coincida con la revisión inicial antes de registrarla. [Comandos de Flask-Migrate](https://flask-migrate.readthedocs.io/en/latest/)

Las fechas del volcado corresponden al momento en que se generó. Usa el script de carga para una demostración con fechas relativas al día de instalación.

## Uso

1. En **Equipos**, crea una categoría y registra el equipo. Los estados manuales son disponible y mantenimiento. El estado prestado se obtiene al registrar un préstamo.
2. En **Usuarios**, registra el prestatario. La matrícula puede capturarse cuando corresponda. La desactivación bloquea nuevos préstamos y conserva el historial.
3. En **Préstamos**, elige un usuario activo y un equipo disponible. La entrega es desde hoy y la devolución prevista es posterior. Ambas fechas son de lunes a viernes y el plazo máximo es de 48 horas hábiles. Los préstamos activos cuya fecha prevista ya pasó aparecen en **Vencidos**.
4. En **Devoluciones**, selecciona el préstamo activo e indica la fecha efectiva y la condición física. El equipo queda disponible si se devuelve en buen estado o en mantenimiento si tiene daños.
5. En **Inicio** consulta las cifras y los movimientos. El detalle de cada préstamo reúne sus datos y los de su devolución, y **Usuarios → Historial** agrupa los registros del prestatario.
6. En **Laboratorios**, registra el aula con su ubicación y cantidad de computadoras. En **Agenda**, consulta la disponibilidad por día, reserva entre 2 y 4 horas y cancela reservas futuras cuando corresponda.

Las fechas y horas se registran como hora civil de La Paz (`America/La_Paz`) y se almacenan en columnas PostgreSQL `timestamp without time zone`.

## Arquitectura y reglas

| Ruta | Responsabilidad |
|---|---|
| [config/env.py](config/env.py) | Carga y validación de variables de entorno |
| [config/fechas.py](config/fechas.py) | Zona horaria y fechas locales |
| [database/conexion.py](database/conexion.py) | Configuración de PostgreSQL, SQLAlchemy y Flask-Migrate |
| [database/migration/](database/migration/) | Configuración de Alembic y revisiones del esquema |
| [database/seed/](database/seed/) | Carga y volcado de datos ficticios |

Las rutas Flask gestionan las solicitudes y validan los formularios. Los modelos describen las siete tablas de aplicación. Las plantillas Jinja2 presentan datos y mensajes. La lógica de negocio transaccional está en los servicios. [MC-01 · Registrar préstamo](services/prestamo_service.py) · [MC-02 · Registrar devolución](services/devolucion_service.py) · [Reservas de aula](services/reserva_laboratorio_service.py)

```mermaid
erDiagram
    categorias ||--o{ equipos : agrupa
    usuarios ||--o{ prestamos : recibe
    equipos ||--o{ prestamos : participa
    prestamos ||--o| devoluciones : registra
    laboratorios ||--o{ reservas_laboratorio : agenda
    usuarios ||--o{ reservas_laboratorio : solicita
```

PostgreSQL aplica claves foráneas con `ON DELETE RESTRICT`, un índice único parcial para préstamos activos y `UNIQUE` en `devoluciones.prestamo_id`. Los servicios bloquean las filas relevantes con `FOR UPDATE` antes de validar y escriben cada operación en una transacción. El contexto de transacción ejecuta rollback ante una excepción. Flask-WTF valida el token CSRF en los formularios que modifican datos. [Índices parciales de PostgreSQL](https://www.postgresql.org/docs/17/indexes-partial.html) · [Bloqueos de filas](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-ROWS) · [Protección CSRF en Flask-WTF](https://flask-wtf.readthedocs.io/en/1.2.x/csrf/)

La matriz vincula los requerimientos con los casos de uso, las clases y los métodos reales. [Matriz de trazabilidad](docs/trazabilidad.md) · [Reglas y pruebas de caja negra](docs/reglas_y_pruebas.md)

## Pruebas

Las pruebas usan una base independiente con el sufijo `_test`. Para la configuración de ejemplo, créala con `CREATE DATABASE "BDINGSOFT3_test";`. Puedes seleccionar otra mediante `DB_TEST_DATABASE` en `.env`. El rol requiere permiso para crear esquemas en esa base. Cada prueba aplica las migraciones en un esquema temporal propio y lo elimina al finalizar.

```bash
python -m pytest -q
```

Las pruebas cubren el registro, la búsqueda, CSRF, la persistencia, los préstamos simultáneos, las restricciones de integridad y el rollback de ambos servicios. También verifican las dos condiciones de devolución y la carga repetida de datos ficticios.
