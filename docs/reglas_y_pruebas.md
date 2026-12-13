# Reglas y pruebas de caja negra

El sistema usa la fecha y hora de La Paz (`America/La_Paz`). Los formularios muestran la fecha mínima y el servidor vuelve a comprobar las fechas, los plazos y la disponibilidad al registrar la operación.

## Reglas

| ID | Operación | Regla |
|---|---|---|
| RN-13 | Préstamo de equipo | La fecha de entrega es hoy o un día posterior. La devolución prevista es posterior a la entrega. |
| RN-14 | Préstamo de equipo | La entrega y la devolución prevista caen de lunes a viernes. Sábados y domingos aportan cero horas al plazo. |
| RN-15 | Préstamo de equipo | El plazo máximo es de 48 horas contadas de lunes a viernes, con el límite incluido. Por ejemplo, viernes a las 10:00 a lunes a las 10:00 suma 24 horas. Viernes a las 10:00 a martes a las 10:00 suma 48. |
| RN-16 | Alta y edición de usuarios | Nombres y apellidos son obligatorios y admiten letras, tildes, espacios, guiones y apóstrofos entre palabras. Los dígitos y otros signos se rechazan. |
| RN-17 | Alta y edición de laboratorios | Cada aula tiene código único, nombre, ubicación y una cantidad entera positiva de computadoras. |
| RN-18 | Reserva de aula | El solicitante es un usuario activo. Se selecciona un aula existente y se registra un motivo. El inicio es a partir de la hora actual y el fin cae el mismo día. La duración va de 2 a 4 horas, con ambos límites incluidos. |
| RN-19 | Disponibilidad del aula | Se rechaza el cruce de dos reservas vigentes para la misma aula. Una reserva puede comenzar exactamente cuando acaba otra. |
| RN-20 | Cancelación | Una reserva programada se puede cancelar antes de su inicio. La cancelación libera la franja y conserva el registro en el historial. |

Al registrar un préstamo de equipo, ese equipo queda asignado hasta su devolución, incluso si se indicó una entrega futura. La agenda de aulas gestiona intervalos por separado. Los equipos que pertenecen al inventario se siguen administrando en **Equipos**.

## Casos de caja negra

Las pruebas envían formularios HTTP con datos válidos e inválidos. Comprueban el estado de respuesta, los mensajes y los cambios que se ven en los listados. Los escenarios se preparan mediante las rutas públicas de la aplicación y se ejecutan en una base PostgreSQL independiente.

| Caso | Entrada | Resultado esperado |
|---|---|---|
| CN-01 | Equipo del viernes a las 10:00 al lunes a las 10:00 | Se registra con 24 horas hábiles. |
| CN-02 | Equipo del viernes a las 10:00 al martes a las 10:00 | Se registra en el límite de 48 horas hábiles. |
| CN-03 | Mismo viernes al martes a las 10:01, tres días hábiles o un año | Se rechaza el plazo y no aparece el préstamo. |
| CN-04 | Entrega de equipo ayer, inicio en sábado o devolución prevista en domingo | Se rechaza la fecha con su mensaje correspondiente. |
| CN-05 | Entrega y devolución del equipo con la misma fecha y hora | Se exige una devolución prevista posterior. |
| CN-06 | Aula por 119, 120, 240 y 241 minutos | Se aceptan 120 y 240. Se rechazan 119 y 241. |
| CN-07 | Aula en fecha pasada, con fecha inexistente o con fin igual al inicio | El formulario informa el error. |
| CN-08 | Aula de 22:00 a 00:00 del día siguiente | Se exige que inicio y fin caigan el mismo día. |
| CN-09 | Reserva que se cruza con otra o que comienza al terminar la anterior | El cruce se rechaza y el horario contiguo se acepta. |
| CN-10 | Dos solicitantes envían a la vez el mismo horario y aula | Solo una solicitud queda registrada. |
| CN-11 | Cancelar una reserva futura y registrar otra en su horario | La cancelada aparece en el historial y la nueva reserva se acepta. |
| CN-12 | Usuario inactivo intenta reservar un aula | Se rechaza la solicitud. |
| CN-13 | Nombres `María José` y apellidos `D’Ávila-Rojas` | Se registra el usuario. |
| CN-14 | Nombres `Juan3`, apellidos `Quispe42`, nombres `Ana@` o apellidos vacíos | Se señala el campo inválido y no se registra el usuario. |
| CN-15 | Aula con cero computadoras | Se exige una cantidad positiva. |

```powershell
python -m pytest -q tests/test_caja_negra.py
```

Los escenarios de la tabla están implementados en [tests/test_caja_negra.py](../tests/test_caja_negra.py).

En la verificación local del 13 de diciembre de 2026 pasaron los 26 casos de caja negra y las 44 pruebas de la suite completa.
