# Trazabilidad técnica del Proyecto N.º 11

La matriz se puede leer por requerimiento o buscar por caso de uso, clase, método, ruta y módulo de McCabe. Cuando una fila enumera varias clases, todas intervienen en la operación o en sus restricciones.

## Matriz

| Requerimiento | Caso de uso | Clase | Método | Archivo | Ruta | McCabe |
|---|---|---|---|---|---|---|
| RF1 | CU-01 | CL-01 Categoria | `listar()`, `guardar()` | [routes/categorias.py](../routes/categorias.py), [models/categoria.py](../models/categoria.py) | GET `/equipos/categorias/`, GET/POST `/equipos/categorias/nueva`, GET/POST `/equipos/categorias/<categoria_id>/editar` | — |
| RF1 | CU-01 | CL-02 Equipo, CL-01 Categoria | `guardar()` | [routes/equipos.py](../routes/equipos.py), [models/equipo.py](../models/equipo.py) | GET/POST `/equipos/nuevo`, GET/POST `/equipos/<equipo_id>/editar` | — |
| RF1, RNF2 | CU-01 | CL-02 Equipo, CL-04 Prestamo | `eliminar()`, `guardar()` | [routes/equipos.py](../routes/equipos.py) | POST `/equipos/<equipo_id>/eliminar`, POST `/equipos/<equipo_id>/editar` | — |
| RF1, RNF1 | CU-05 | CL-02 Equipo, CL-01 Categoria | `listar()` | [routes/equipos.py](../routes/equipos.py) | GET `/equipos/` con `q`, `estado` y `categoria` | — |
| RF2, RNF1 | CU-02 | CL-03 Usuario | `listar()`, `guardar()`, `cambiar_estado()` | [routes/usuarios.py](../routes/usuarios.py), [models/usuario.py](../models/usuario.py) | GET `/usuarios/`, GET/POST `/usuarios/nuevo`, GET/POST `/usuarios/<usuario_id>/editar`, POST `/usuarios/<usuario_id>/estado` | — |
| RF2, RNF1 | CU-06 | CL-03 Usuario, CL-04 Prestamo, CL-05 Devolucion | `historial()` | [routes/usuarios.py](../routes/usuarios.py) | GET `/usuarios/<usuario_id>/historial` | — |
| RF3, RNF2 | CU-03 | CL-06 PrestamoService, CL-03 Usuario, CL-02 Equipo, CL-04 Prestamo | `registrar()` → `registrar_prestamo()` | [routes/prestamos.py](../routes/prestamos.py), [services/prestamo_service.py](../services/prestamo_service.py), [models/prestamo.py](../models/prestamo.py) | POST `/prestamos/nuevo` | MC-01 |
| RF3, RNF1 | CU-06 | CL-04 Prestamo, CL-05 Devolucion | `listar()`, `detalle()`, `esta_vencido()` | [routes/prestamos.py](../routes/prestamos.py), [models/prestamo.py](../models/prestamo.py) | GET `/prestamos/` con `vista` y `q`, GET `/prestamos/<prestamo_id>` | — |
| RF4, RNF2 | CU-04 | CL-07 DevolucionService, CL-04 Prestamo, CL-05 Devolucion, CL-02 Equipo | `registrar()` → `registrar_devolucion()` | [routes/devoluciones.py](../routes/devoluciones.py), [services/devolucion_service.py](../services/devolucion_service.py), [models/devolucion.py](../models/devolucion.py) | POST `/devoluciones/nueva` | MC-02 |
| RF4, RNF1 | CU-06 | CL-05 Devolucion, CL-04 Prestamo | `listar()`, `detalle()` | [routes/devoluciones.py](../routes/devoluciones.py), [routes/prestamos.py](../routes/prestamos.py) | GET `/devoluciones/` con `q` y `condicion`, GET `/prestamos/<prestamo_id>` | — |
| RF5, RNF2 | CU-07 | CL-08 Laboratorio | `guardar()` | [routes/laboratorios.py](../routes/laboratorios.py), [models/laboratorio.py](../models/laboratorio.py) | GET/POST `/laboratorios/nuevo`, GET/POST `/laboratorios/<laboratorio_id>/editar` | — |
| RF5, RNF1, RNF2 | CU-08 | CL-08 Laboratorio, CL-09 ReservaLaboratorio, CL-10 ReservaLaboratorioService, CL-03 Usuario | `agenda()`, `reservar()`, `cancelar()` | [routes/laboratorios.py](../routes/laboratorios.py), [services/reserva_laboratorio_service.py](../services/reserva_laboratorio_service.py) | GET `/laboratorios/reservas/`, GET/POST `/laboratorios/reservas/nueva`, POST `/laboratorios/reservas/<reserva_id>/cancelar` | — |
| RNF1 | CU-05, CU-06 | CL-02 Equipo, CL-03 Usuario, CL-04 Prestamo, CL-05 Devolucion | `inicio()`, `error_base_datos()` | [routes/dashboard.py](../routes/dashboard.py), [app.py](../app.py) | GET `/`, manejador de errores de base de datos | — |
| RNF2 | CU-01, CU-02, CU-03, CU-04 | CL-01 Categoria, CL-02 Equipo, CL-03 Usuario, CL-04 Prestamo, CL-05 Devolucion | `create_app()`, `texto()`, `opcion()`, `identificador()`, `fecha()` | [app.py](../app.py), [routes/formularios.py](../routes/formularios.py), [models/](../models/) | Formularios POST de categorías, equipos, usuarios, préstamos y devoluciones | — |

## Casos de uso

| ID | Caso de uso | Entrada en la interfaz |
|---|---|---|
| CU-01 | Registrar equipo | Equipos → Nuevo equipo |
| CU-02 | Registrar usuario | Usuarios → Nuevo usuario |
| CU-03 | Registrar préstamo | Préstamos → Nuevo préstamo |
| CU-04 | Registrar devolución | Devoluciones → Nueva devolución |
| CU-05 | Consultar disponibilidad | Inicio → Disponibilidad de equipos, Equipos → Estado |
| CU-06 | Consultar historial de préstamos y devoluciones | Préstamos → Finalizados, Devoluciones, Usuarios → Historial |
| CU-07 | Registrar un aula de computación | Laboratorios → Nuevo laboratorio |
| CU-08 | Reservar un aula y consultar su agenda | Laboratorios → Agenda → Nueva reserva |

## Mecanismos no funcionales

| Identificador | Implementación | Evidencia en el código |
|---|---|---|
| RNF1 · Disponibilidad de la información | Los listados consultan PostgreSQL en cada solicitud. Los formularios guardados redirigen a una consulta actualizada. Los datos persisten al volver a iniciar Flask. Los listados ofrecen búsqueda, filtros o paginación según el módulo. | [routes/](../routes/), [conexion.py](../database/conexion.py), [test_catalogos.py](../tests/test_catalogos.py) |
| RNF1 · Errores comprensibles | Los formularios indican campos inválidos y rechazos de negocio. Los errores de consulta muestran una página 503 con un mensaje en español. | [routes/formularios.py](../routes/formularios.py), [app.py](../app.py), [templates/error.html](../templates/error.html) |
| RNF2 · Restricciones | Las migraciones crean las tablas del inventario y las reservas con claves foráneas, campos obligatorios y restricciones. El índice `ux_prestamo_equipo_activo` impide préstamos activos duplicados. El servicio de reservas bloquea la fila del aula antes de verificar cruces de horario y registrar la reserva. | [models/](../models/), [revisiones](../database/migration/versions/), [servicio de reservas](../services/reserva_laboratorio_service.py) |
| RNF2 · Atomicidad y concurrencia | Cada servicio abre una transacción con `db.session.begin()`. Se bloquean filas con `FOR UPDATE` y se realiza `flush()` antes de salir. El contexto confirma si termina con éxito y revierte ante una excepción. | [MC-01](../services/prestamo_service.py), [MC-02](../services/devolucion_service.py), [test_movimientos.py](../tests/test_movimientos.py) |
| RNF2 · Validación y protección de formularios | Validación de campos en el servidor, reglas de dominio en los servicios, consultas parametrizadas del ORM y CSRF global de Flask-WTF. | [routes/formularios.py](../routes/formularios.py), [app.py](../app.py), [componentes.html](../templates/componentes.html), [test_catalogos.py](../tests/test_catalogos.py) |

## Reglas de negocio

| Regla | Descripción | Punto de control |
|---|---|---|
| RN-01 | El código de equipo es único. | CL-02 `equipos.codigo UNIQUE`, `equipos.guardar()` |
| RN-02 | El carnet de identidad es único. | CL-03 `usuarios.ci UNIQUE`, `usuarios.guardar()` |
| RN-03 | Solo se presta a usuarios activos. | MC-01 verifica existencia y actividad bajo bloqueo de fila. |
| RN-04 | Solo se prestan equipos disponibles. | MC-01 verifica existencia y estado bajo bloqueo de fila. |
| RN-05 | Cada equipo tiene como máximo un préstamo activo. | MC-01 consulta préstamos activos, y CL-04 impone el índice único parcial. |
| RN-06 | La fecha prevista es posterior al préstamo. | MC-01 compara fechas, y CL-04 impone `ck_prestamo_fechas`. |
| RN-07 | Solo se devuelven préstamos activos. | MC-02 verifica el estado del préstamo bajo bloqueo de fila. |
| RN-08 | Cada préstamo admite una devolución. | MC-02 consulta la devolución previa, y CL-05 impone `devoluciones.prestamo_id UNIQUE`. |
| RN-09 | El buen estado restablece la disponibilidad. | MC-02 asigna `DISPONIBLE` cuando la condición es `BUENO`. |
| RN-10 | Un equipo dañado pasa a mantenimiento. | MC-02 asigna `MANTENIMIENTO` cuando la condición es `DANADO`. |
| RN-11 | El historial se conserva. | Las rutas de préstamos y devoluciones conservan los movimientos, `equipos.eliminar()` impide borrar equipos con historial y las claves foráneas restringen borrados de registros relacionados. |
| RN-12 | La devolución es simultánea o posterior al préstamo. | MC-02 valida la fecha efectiva respecto a `fecha_prestamo`. |

Estas reglas corresponden al proyecto académico de Ingeniería de Software.

Las reglas RN-13 a RN-20 describen los horarios, la validación de nombres y las reservas de aulas. [Reglas y pruebas de caja negra](reglas_y_pruebas.md)
