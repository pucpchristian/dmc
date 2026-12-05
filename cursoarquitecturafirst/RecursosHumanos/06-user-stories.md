# Historias de Usuario Refinadas — Proyecto RH

> **Notas de uso**
> - **28 historias** para las funcionalidades Must (M-01 a M-05) y Should (S-01 a S-05): **9 en estado LISTA y 19 BLOQUEADAS**.
> - Como `05-preguntas-abiertas.md` no trae decisiones respondidas, todas las preguntas abiertas (PREG-XX) se tratan como **no resueltas**. Una historia queda BLOQUEADA cuando depende de una decisión humana pendiente; no debe entregarse a un agente de IA hasta que esa pregunta esté resuelta.
> - Los criterios de aceptación usan solo valores de las reglas de negocio. Los identificadores de los ejemplos se desambiguaron (`empresa_0001` para empresas y `empleado_0042` para empleados) para corregir el hallazgo H-050; todos los nombres y datos son ficticios.
> - Los valores que dependen de parámetros legales llevan la marca **⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009)**.
> - Las reglas transversales de formato, accesibilidad, cifrado en tránsito, logs y cobertura se verifican en la **Definición de Hecho** de cada épica y no tienen historia propia.

---

## Épica É-01: Empresas, usuarios y acceso

---
**HU-001** | Épica: É-01 Empresas, usuarios y acceso | Origen: M-01 | Prioridad: MUST | Estimación: 3 puntos | Estado: BLOQUEADA por PREG-04

Como administrador de RRHH, quiero crear usuarios y asignarles un rol, para que cada persona acceda solo a lo que le corresponde en mi empresa.

**Reglas de negocio:** RN-001, RN-002

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Ana Quispe es `administrador_rrhh` de `empresa_0001`, Cuando crea el usuario Luis Mendoza con el rol `empleado`, Entonces el sistema guarda el usuario con ese único rol.
- Escenario 2 (regla violada): Dado que Ana Quispe crea un usuario, Cuando intenta guardarlo sin rol o con los roles `contador` y `empleado` a la vez, Entonces el sistema rechaza la creación.
- Escenario 3 (aislamiento): Dado que Ana Quispe creó a Luis Mendoza en `empresa_0001`, Cuando un administrador de `empresa_0002` consulta la lista de usuarios, Entonces no ve a Luis Mendoza.

**Notas y dependencias:** el modelo de un solo rol por usuario contradice la necesidad de que un administrador o jefe directo también sea empleado (H-011); no implementar hasta resolver PREG-04.
---

---
**HU-002** | Épica: É-01 Empresas, usuarios y acceso | Origen: M-01 | Prioridad: MUST | Estimación: 3 puntos | Estado: BLOQUEADA por PREG-07

Como administrador de RRHH, quiero que mi cuenta se bloquee tras intentos fallidos de ingreso, para evitar accesos por fuerza bruta.

**Reglas de negocio:** RN-004

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Ana Quispe falla 3 intentos consecutivos, Cuando el tercer intento ocurre a las `10:00:00`, Entonces el sistema bloquea su acceso hasta las `10:15:00`.
- Escenario 2 (regla violada): Dado que la cuenta de Ana Quispe está bloqueada, Cuando intenta ingresar a las `10:01:00`, Entonces el sistema rechaza el intento.
- Escenario 3 (alcance del bloqueo): Dado que la cuenta de Ana Quispe está bloqueada, Cuando Luis Mendoza, de la misma empresa, ingresa con credenciales correctas, Entonces accede con normalidad.

**Notas y dependencias:** los valores de 3 intentos y 15 minutos son una propuesta de diseño aún no aprobada; el mecanismo de autenticación no está definido (H-001, H-023).
---

---
**HU-003** | Épica: É-01 Empresas, usuarios y acceso | Origen: M-01 | Prioridad: MUST | Estimación: 5 puntos | Estado: LISTA

Como administrador de RRHH, quiero que toda consulta se limite a los datos de mi empresa, para no ver información de otras empresas clientes.

**Reglas de negocio:** RN-002, RN-003

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Ana Quispe pertenece a `empresa_0001`, Cuando consulta la lista de empleados, Entonces el sistema ejecuta la consulta con la condición `empresa_id = 'empresa_0001'` y devuelve solo empleados de esa empresa.
- Escenario 2 (regla violada): Dado que el empleado con `id = 500` pertenece a `empresa_0002`, Cuando Ana Quispe solicita `GET /api/v1/empleados/500`, Entonces el sistema responde `404`.
- Escenario 3 (seguridad): Dado un token que contiene `empresa_0001`, Cuando la petición envía `empresa_0002` como parámetro, Entonces el sistema ignora ese valor y usa la empresa del token.

**Notas y dependencias:** el filtro debe extenderse a usuarios, auditorías, reportes e importaciones (corrección H-024).
---

---
**HU-004** | Épica: É-01 Empresas, usuarios y acceso | Origen: M-01 | Prioridad: MUST | Estimación: 2 puntos | Estado: LISTA

Como administrador de RRHH, quiero configurar el plazo de retención de documentos laborales de mi empresa, para cumplir la conservación mínima exigida.

**Reglas de negocio:** RN-005, RN-002

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Ana Quispe configura la retención de `empresa_0001`, Cuando ingresa `5` años, Entonces el sistema guarda el plazo.
- Escenario 2 (regla violada): Dado que Ana Quispe configura la retención, Cuando ingresa `3` años, Entonces el sistema rechaza el valor.
- Escenario 3 (aislamiento): Dado que Ana Quispe configura `7` años para `empresa_0001`, Cuando se consulta el plazo de `empresa_0002`, Entonces el valor de `empresa_0002` no cambia.

**Notas y dependencias:** el alcance no incluye esta configuración en ninguna funcionalidad (H-018); la regla para el vencimiento del plazo queda pendiente (PREG-03).
---

**Definición de Hecho (É-01):**
- Un test unitario por cada regla citada (RN-001, RN-002, RN-003, RN-004, RN-005) y cobertura de al menos `80%` en reglas de negocio y `60%` general (PRINCIPIO-009, RN-039).
- Test de integración de aislamiento: un usuario de `empresa_0001` recibe `404` al pedir recursos de `empresa_0002`.
- axe-core sin errores AA en las pantallas nuevas y contraste mínimo `4.5:1` (RN-038).
- Sin números de documento ni teléfonos en los logs (RN-021) y conexiones solo por TLS 1.3 (RN-022).

---

## Épica É-02: Legajo digital del empleado

---
**HU-005** | Épica: É-02 Legajo digital del empleado | Origen: M-02 | Prioridad: MUST | Estimación: 3 puntos | Estado: LISTA

Como administrador de RRHH, quiero registrar un empleado con su DNI validado, para mantener su legajo con datos correctos.

**Reglas de negocio:** RN-006, RN-002

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Ana Quispe registra un empleado con tipo de documento DNI, Cuando ingresa `71234567`, Entonces el sistema crea el legajo de Luis Mendoza.
- Escenario 2 (regla violada): Dado que Ana Quispe registra un empleado con tipo de documento DNI, Cuando ingresa `7123456` o `7123456A`, Entonces el sistema rechaza el registro.
- Escenario 3 (aislamiento): Dado que Ana Quispe registró a Luis Mendoza en `empresa_0001`, Cuando un administrador de `empresa_0002` consulta empleados, Entonces no ve a Luis Mendoza.

**Notas y dependencias:** la historia cubre solo el tipo DNI; otros tipos de documento y la unicidad de empleados quedan pendientes (PREG-14).
---

---
**HU-006** | Épica: É-02 Legajo digital del empleado | Origen: M-02 | Prioridad: MUST | Estimación: 5 puntos | Estado: BLOQUEADA por PREG-13

Como administrador de RRHH, quiero que el número de documento de cada empleado se guarde cifrado, para proteger sus datos personales.

**Reglas de negocio:** RN-007, RN-003

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Ana Quispe registra a Luis Mendoza con DNI `71234567`, Cuando se guarda el legajo, Entonces la columna `numero_documento` contiene un valor `bytea` cifrado con AES-256.
- Escenario 2 (regla violada): Dado el legajo guardado, Cuando se revisa un volcado de la base de datos, Entonces el valor `71234567` no aparece en texto plano.
- Escenario 3 (aislamiento): Dado que el legajo pertenece a `empresa_0001`, Cuando un usuario de `empresa_0002` lo solicita, Entonces el sistema responde `404` sin devolver el documento.

**Notas y dependencias:** falta definir la gestión de claves y el cifrado de nombre, teléfono, dirección e ingresos (H-022, PREG-13).
---

---
**HU-007** | Épica: É-02 Legajo digital del empleado | Origen: M-02 | Prioridad: MUST | Estimación: 2 puntos | Estado: BLOQUEADA por PREG-02

Como administrador de RRHH, quiero asociar un régimen laboral a cada empleado, para que se le apliquen las reglas que le corresponden.

**Reglas de negocio:** RN-008, RN-003

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Ana Quispe registra a Luis Mendoza, Cuando selecciona el régimen `Régimen General`, Entonces el sistema guarda el legajo con ese régimen.
- Escenario 2 (regla violada): Dado que Ana Quispe registra a un empleado, Cuando intenta guardarlo sin régimen laboral, Entonces el sistema rechaza el registro.
- Escenario 3 (aislamiento): Dado que el legajo de Luis Mendoza pertenece a `empresa_0001`, Cuando un usuario de `empresa_0002` consulta su régimen, Entonces el sistema responde `404`.

**Notas y dependencias:** no está decidido qué regímenes puede seleccionar el sistema ni qué ocurre con un régimen sin reglas certificadas (H-013, PREG-02).
---

---
**HU-008** | Épica: É-02 Legajo digital del empleado | Origen: M-02 | Prioridad: MUST | Estimación: 2 puntos | Estado: LISTA

Como administrador de RRHH, quiero registrar la remuneración mensual de un empleado, para que sirva de base en la planilla.

**Reglas de negocio:** RN-009, RN-035, RN-003

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Ana Quispe edita el legajo de Luis Mendoza, Cuando ingresa `S/ 2,500.00`, Entonces el sistema guarda y muestra `S/ 2,500.00`.
- Escenario 2 (regla violada): Dado que Ana Quispe edita el legajo, Cuando ingresa `S/ 0.00` o `S/ -100.00`, Entonces el sistema rechaza el valor.
- Escenario 3 (aislamiento): Dado que Luis Mendoza pertenece a `empresa_0001`, Cuando un usuario de `empresa_0002` solicita su remuneración, Entonces el sistema responde `404`.

**Notas y dependencias:** la historia cubre solo la remuneración mensual; otras modalidades y la validación contra el mínimo legal están pendientes (H-008, PREG-01).
---

---
**HU-009** | Épica: É-02 Legajo digital del empleado | Origen: M-02 | Prioridad: MUST | Estimación: 3 puntos | Estado: BLOQUEADA por PREG-03

Como administrador de RRHH, quiero confirmar de forma explícita antes de eliminar un legajo, para evitar eliminaciones accidentales.

**Reglas de negocio:** RN-010, RN-005, RN-003

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Ana Quispe solicita eliminar el legajo de Luis Mendoza, Cuando el sistema muestra "¿Confirma eliminar el legajo de Luis Mendoza? Esta acción quedará auditada" y ella pulsa "Confirmar", Entonces el sistema ejecuta la eliminación.
- Escenario 2 (regla violada): Dado que se invoca la eliminación del legajo, Cuando no se muestra ni se acepta el mensaje de confirmación, Entonces el sistema no elimina el legajo.
- Escenario 3 (aislamiento): Dado que el legajo pertenece a `empresa_0001`, Cuando un usuario de `empresa_0002` intenta eliminarlo, Entonces el sistema responde `404`.

**Notas y dependencias:** RN-010 contradice la retención mínima de 5 años (RN-005, H-010); no implementar hasta resolver PREG-03.
---

**Definición de Hecho (É-02):**
- Un test unitario por cada regla citada (RN-006, RN-007, RN-008, RN-009, RN-010) y cobertura de al menos `80%` en reglas de negocio y `60%` general (PRINCIPIO-009, RN-039).
- Test de integración de aislamiento entre `empresa_0001` y `empresa_0002` en cada endpoint del legajo.
- axe-core sin errores AA y navegación completa por teclado en los formularios (RN-038).
- Montos con formato `S/ 1,250.50` (RN-035) y sin datos personales en logs (RN-021).

---

## Épica É-03: Planilla mensual

---
**HU-010** | Épica: É-03 Planilla mensual | Origen: M-03 | Prioridad: MUST | Estimación: 8 puntos | Estado: BLOQUEADA por PREG-01

Como administrador de RRHH, quiero calcular la planilla del mes, para obtener la remuneración neta de cada empleado.

**Reglas de negocio:** RN-011, RN-035, RN-002

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado un empleado con remuneración bruta de `S/ 2,500.00` y descuentos de `S/ 325.00`, Cuando Ana Quispe calcula la planilla, Entonces la remuneración neta es `S/ 2,175.00`.
- Escenario 2 (regla violada): Dado el mismo empleado, Cuando se calcula la planilla, Entonces la remuneración neta no es `S/ 2,825.00`.
- Escenario 3 (aislamiento): Dado que Ana Quispe pertenece a `empresa_0001`, Cuando calcula la planilla, Entonces el cálculo incluye solo empleados de `empresa_0001`.

**Notas y dependencias:** ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009). Los conceptos del bruto, los descuentos, el prorrateo y el redondeo no están definidos (H-021); la historia deberá dividirse al resolver PREG-01.
---

---
**HU-011** | Épica: É-03 Planilla mensual | Origen: M-03 | Prioridad: MUST | Estimación: 5 puntos | Estado: LISTA

Como administrador de RRHH, quiero confirmar de forma explícita el cierre de la planilla, para que ningún proceso la cierre sin mi decisión.

**Reglas de negocio:** RN-012, RN-024, RN-037

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que la planilla 10/2026 está calculada, Cuando Ana Quispe pulsa "Confirmar cierre", Entonces el estado cambia a `cerrada` y se crea un registro en `auditoria_decisiones` con su `usuario_id`, el `timestamp` en `America/Lima` y la `justificacion`.
- Escenario 2 (regla violada): Dado que la planilla 10/2026 está calculada, Cuando un proceso programado intenta cerrarla el `31/10/2026` sin intervención humana, Entonces el sistema no la cierra.
- Escenario 3 (permisos): Dado un usuario con rol `empleado`, Cuando intenta confirmar el cierre de la planilla 10/2026, Entonces el sistema no cierra la planilla.

**Notas y dependencias:** depende de HU-010 para contar con una planilla calculada; usar planillas de prueba. La corrección de planillas cerradas está pendiente (PREG-09).
---

---
**HU-012** | Épica: É-03 Planilla mensual | Origen: M-03 | Prioridad: MUST | Estimación: 3 puntos | Estado: BLOQUEADA por PREG-01

Como administrador de RRHH, quiero que el cálculo se detenga cuando una remuneración neta resulte negativa, para corregir el dato antes de continuar.

**Reglas de negocio:** RN-013, RN-002

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que el cálculo del empleado `empleado_0042` arroja `S/ -50.00`, Cuando se procesa la planilla, Entonces el sistema detiene el cálculo y abre una alerta con el identificador `empleado_0042`.
- Escenario 2 (regla violada): Dado el mismo resultado, Cuando termina el proceso, Entonces el sistema no guarda la remuneración neta de `S/ -50.00`.
- Escenario 3 (aislamiento): Dado que la alerta pertenece a `empresa_0001`, Cuando un usuario de `empresa_0002` consulta alertas, Entonces no la ve.

**Notas y dependencias:** depende de HU-010; falta precisar si se detiene toda la planilla o solo al empleado afectado y quién recibe la alerta (H-007).
---

---
**HU-013** | Épica: É-03 Planilla mensual | Origen: M-03 | Prioridad: MUST | Estimación: 2 puntos | Estado: LISTA

Como administrador de RRHH, quiero que una planilla cerrada no se pueda modificar, para garantizar la integridad de los montos pagados.

**Reglas de negocio:** RN-014, RN-003

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que la planilla 10/2026 está en estado `cerrada`, Cuando Ana Quispe la consulta, Entonces ve los montos en modo de solo lectura.
- Escenario 2 (regla violada): Dado que la planilla 10/2026 está en estado `cerrada`, Cuando alguien intenta cambiar un descuento o la remuneración neta de un empleado, Entonces el sistema rechaza el cambio.
- Escenario 3 (aislamiento): Dado que la planilla 10/2026 pertenece a `empresa_0001`, Cuando un usuario de `empresa_0002` intenta modificarla, Entonces el sistema responde `404`.

**Notas y dependencias:** el mecanismo de corrección de planillas cerradas y la unicidad de planilla por período están pendientes (H-026, PREG-09).
---

**Definición de Hecho (É-03):**
- Un test unitario por cada regla citada (RN-011, RN-012, RN-013, RN-014, RN-024) con casos de planilla certificados por un contador (PRINCIPIO-009).
- Cobertura de al menos `80%` en reglas de negocio y `60%` general (RN-039).
- Test de integración de aislamiento por empresa y verificación de que no se guardan montos negativos.
- axe-core sin errores AA y contraste mínimo `4.5:1` en el botón de cierre (RN-038); montos y fechas con el formato peruano (RN-035, RN-036, RN-037).

---

## Épica É-04: Boletas de pago

---
**HU-014** | Épica: É-04 Boletas de pago | Origen: M-04 | Prioridad: MUST | Estimación: 5 puntos | Estado: BLOQUEADA por PREG-18

Como administrador de RRHH, quiero que al cerrar la planilla se genere la boleta de cada empleado, para entregar a todos su comprobante de pago.

**Reglas de negocio:** RN-015, RN-035, RN-036, RN-002

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que la planilla 10/2026 incluye 12 empleados, Cuando Ana Quispe confirma el cierre, Entonces el sistema genera 12 boletas.
- Escenario 2 (regla violada): Dado el mismo cierre, Cuando termina la generación, Entonces el sistema no deja a ningún empleado sin boleta.
- Escenario 3 (aislamiento): Dado que las boletas pertenecen a `empresa_0001`, Cuando un administrador de `empresa_0002` consulta boletas, Entonces no las ve.

**Notas y dependencias:** depende de HU-011; el contenido mínimo de la boleta y el acceso de empleados cesados no están definidos (H-037, PREG-18).
---

---
**HU-015** | Épica: É-04 Boletas de pago | Origen: M-04 | Prioridad: MUST | Estimación: 3 puntos | Estado: LISTA

Como empleado, quiero consultar mis boletas de pago, para conocer mi remuneración sin pedirla a RRHH.

**Reglas de negocio:** RN-016, RN-003

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Luis Mendoza ingresa con el rol `empleado`, Cuando consulta su boleta 10/2026, Entonces el sistema responde `200` con sus datos.
- Escenario 2 (regla violada): Dado que Luis Mendoza ingresa con el rol `empleado`, Cuando solicita la boleta 10/2026 de Ana Quispe, Entonces el sistema responde `403`.
- Escenario 3 (aislamiento): Dado que Luis Mendoza pertenece a `empresa_0001`, Cuando solicita una boleta de `empresa_0002`, Entonces el sistema responde `404`.

**Notas y dependencias:** probar con boletas de prueba, ya que HU-014 está bloqueada; los permisos del jefe directo y del contador sobre boletas no están definidos (H-025, PREG-04).
---

**Definición de Hecho (É-04):**
- Un test unitario por cada regla citada (RN-015, RN-016) y cobertura de al menos `80%` en reglas de negocio y `60%` general (RN-039).
- Test de integración que verifica `403` entre empleados y `404` entre empresas.
- axe-core sin errores AA y navegación completa por teclado en la pantalla de boletas (RN-038).
- Montos con formato `S/ 1,250.50` y fechas `DD/MM/AAAA` (RN-035, RN-036).

---

## Épica É-05: Archivos planos para SUNAT

---
**HU-016** | Épica: É-05 Archivos planos para SUNAT | Origen: M-05 | Prioridad: MUST | Estimación: 8 puntos | Estado: BLOQUEADA por PREG-10

Como administrador de RRHH, quiero generar el archivo plano de T-Registro con el layout vigente de SUNAT, para presentarlo sin rehacerlo a mano.

**Reglas de negocio:** RN-017, RN-002

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Ana Quispe solicita el archivo el `05/11/2026`, Cuando el sistema lo genera, Entonces usa el layout que SUNAT tiene vigente en esa fecha.
- Escenario 2 (regla violada): Dado el mismo pedido, Cuando se genera el archivo, Entonces no usa un layout de una versión anterior ya reemplazada.
- Escenario 3 (aislamiento): Dado que Ana Quispe pertenece a `empresa_0001`, Cuando genera el archivo, Entonces incluye solo trabajadores de `empresa_0001`.

**Notas y dependencias:** ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009). Falta definir cómo se registra y verifica el layout vigente (H-002) y si la exportación de T-Registro exige aprobación humana (H-015).
---

---
**HU-017** | Épica: É-05 Archivos planos para SUNAT | Origen: M-05 | Prioridad: MUST | Estimación: 5 puntos | Estado: BLOQUEADA por PREG-08, PREG-10

Como administrador de RRHH, quiero aprobar de forma explícita la exportación del archivo PLAME, para que nadie exporte datos de planilla sin mi decisión.

**Reglas de negocio:** RN-018, RN-024, RN-002

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que existe la solicitud de exportación del PLAME 10/2026, Cuando Ana Quispe la aprueba, Entonces el sistema genera el archivo y registra la decisión en `auditoria_decisiones`.
- Escenario 2 (regla violada): Dado que existe la solicitud de exportación, Cuando nadie la aprueba, Entonces el sistema no genera ni descarga el archivo.
- Escenario 3 (aislamiento): Dado que la planilla pertenece a `empresa_0001`, Cuando un usuario de `empresa_0002` solicita la exportación, Entonces el sistema no genera ningún archivo con datos de `empresa_0001`.

**Notas y dependencias:** ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009). Falta definir si quien solicita puede aprobar su propia exportación (H-004) y las reglas del layout de PLAME (H-027).
---

---
**HU-018** | Épica: É-05 Archivos planos para SUNAT | Origen: M-05 | Prioridad: MUST | Estimación: 3 puntos | Estado: LISTA

Como administrador de RRHH, quiero que el sistema bloquee la generación del archivo cuando un trabajador no tiene documento válido, para no presentar información incompleta a SUNAT.

**Reglas de negocio:** RN-019, RN-006

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que todos los trabajadores de la planilla tienen DNI de 8 dígitos, Cuando Ana Quispe solicita el archivo, Entonces el sistema no bloquea la generación por documentos.
- Escenario 2 (regla violada): Dado que el trabajador Carlos Rojas no tiene DNI, Cuando Ana Quispe solicita el archivo, Entonces el sistema bloquea la generación, muestra "Carlos Rojas" y no genera el archivo con el campo vacío.
- Escenario 3 (aislamiento): Dado que Ana Quispe pertenece a `empresa_0001`, Cuando el sistema lista a los trabajadores afectados, Entonces la lista incluye solo trabajadores de `empresa_0001`.

**Notas y dependencias:** la validación es independiente del layout, por lo que puede implementarse antes de resolver PREG-10.
---

**Definición de Hecho (É-05):**
- Un test unitario por cada regla citada (RN-017, RN-018, RN-019, RN-024) y cobertura de al menos `80%` en reglas de negocio y `60%` general (RN-039).
- Casos de prueba certificados por un contador para cada layout (PRINCIPIO-009).
- Test de integración de aislamiento y verificación de que ninguna exportación se genera sin la aprobación exigida (PRINCIPIO-008).
- axe-core sin errores AA (RN-038) y sin datos personales en logs (RN-021).

---

## Épica É-06: Vacaciones

---
**HU-019** | Épica: É-06 Vacaciones | Origen: S-01 | Prioridad: SHOULD | Estimación: 3 puntos | Estado: BLOQUEADA por PREG-12

Como empleado del régimen general, quiero consultar mi saldo de vacaciones, para planificar mis días de descanso.

**Reglas de negocio:** RN-026, RN-003

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Luis Mendoza tiene un año completo de servicios y 10 días gozados, Cuando consulta su saldo, Entonces el sistema muestra `20` días.
- Escenario 2 (regla violada): Dado el mismo empleado, Cuando consulta su saldo, Entonces el sistema no muestra `30` días.
- Escenario 3 (aislamiento): Dado que `empleado_0042` pertenece a `empresa_0001`, Cuando un usuario de `empresa_0002` consulta su saldo, Entonces el sistema responde `404`.

**Notas y dependencias:** ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009). El cómputo de "año completo", las vacaciones truncas y la acumulación no están definidos (H-006).
---

---
**HU-020** | Épica: É-06 Vacaciones | Origen: S-01 | Prioridad: SHOULD | Estimación: 5 puntos | Estado: BLOQUEADA por PREG-05, PREG-12

Como empleado, quiero enviar una solicitud de vacaciones, para que se decida si puedo tomarlas.

**Reglas de negocio:** RN-027, RN-003

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Luis Mendoza tiene un saldo de `20` días, Cuando solicita `8` días, Entonces la solicitud queda `pendiente`.
- Escenario 2 (regla violada): Dado que Luis Mendoza tiene un saldo de `20` días, Cuando solicita `25` días, Entonces el sistema la marca con la alerta "excede saldo", la deriva a Ana Quispe y no la rechaza automáticamente.
- Escenario 3 (aislamiento): Dado que la solicitud pertenece a `empresa_0001`, Cuando un administrador de `empresa_0002` consulta solicitudes, Entonces no la ve.

**Notas y dependencias:** falta definir quién aprueba (jefe directo o RRHH, H-014), las solicitudes superpuestas, los períodos de cierre y el saldo negativo (H-036).
---

---
**HU-021** | Épica: É-06 Vacaciones | Origen: S-01 | Prioridad: SHOULD | Estimación: 3 puntos | Estado: BLOQUEADA por PREG-05, PREG-12

Como administrador de RRHH, quiero aprobar una solicitud de vacaciones y que se descuente el saldo, para mantener el saldo del empleado actualizado.

**Reglas de negocio:** RN-028, RN-024

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado un saldo de `20` días y una solicitud de `8` días, Cuando Ana Quispe la aprueba, Entonces el saldo pasa a `12` días y se registra la decisión en `auditoria_decisiones`.
- Escenario 2 (regla violada): Dado el mismo caso, Cuando Ana Quispe aprueba los `8` días, Entonces el saldo no se mantiene en `20` días.
- Escenario 3 (permisos): Dado un usuario con rol `empleado`, Cuando intenta aprobar la solicitud, Entonces el sistema no la aprueba.

**Notas y dependencias:** depende de HU-019 y HU-020; la cancelación posterior a la aprobación no está definida (H-036).
---

---
**HU-022** | Épica: É-06 Vacaciones | Origen: S-01 | Prioridad: SHOULD | Estimación: 3 puntos | Estado: LISTA

Como administrador de RRHH, quiero que un agente de IA solo pueda proponer el rechazo de una solicitud de vacaciones, para que la decisión final sea siempre humana.

**Reglas de negocio:** RN-025, RN-024

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que un agente propone "rechazar por superposición con período de cierre contable", Cuando la propuesta se registra, Entonces la solicitud permanece `pendiente` hasta que Ana Quispe decide.
- Escenario 2 (regla violada): Dado que existe la solicitud pendiente, Cuando el agente intenta cambiar su estado a `rechazada`, Entonces el sistema no lo permite.
- Escenario 3 (decisión registrada): Dado que Ana Quispe rechaza la solicitud con la justificación "Cierre contable del 28/11/2026 al 30/11/2026", Cuando confirma, Entonces el sistema crea un registro en `auditoria_decisiones` con su `usuario_id`, el `timestamp` y esa `justificacion`.

**Notas y dependencias:** PRINCIPIO-006 prohíbe también que un agente apruebe beneficios; falta una regla general (H-031).
---

**Definición de Hecho (É-06):**
- Un test unitario por cada regla citada (RN-024, RN-025, RN-026, RN-027, RN-028) y cobertura de al menos `80%` en reglas de negocio y `60%` general (RN-039).
- Casos de prueba de saldo certificados por un abogado laboral o contador (PRINCIPIO-009).
- Test de integración de aislamiento por empresa y de que ningún cambio de estado ocurre sin confirmación humana.
- axe-core sin errores AA (RN-038) y fechas con el formato `DD/MM/AAAA` (RN-036).

---

## Épica É-07: Gratificaciones y CTS

---
**HU-023** | Épica: É-07 Gratificaciones y CTS | Origen: S-02 | Prioridad: SHOULD | Estimación: 5 puntos | Estado: BLOQUEADA por PREG-11

Como administrador de RRHH, quiero calcular la gratificación de julio de un empleado del régimen general, para pagarla en el período que corresponde.

**Reglas de negocio:** RN-030, RN-002

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Luis Mendoza ingresó el `15/02/2026`, Cuando Ana Quispe solicita la gratificación de julio de 2026, Entonces el sistema considera `4` meses completos, de marzo a junio.
- Escenario 2 (regla violada): Dado el mismo empleado, Cuando se calcula la gratificación, Entonces el sistema no considera `5` meses ni incluye febrero.
- Escenario 3 (aislamiento): Dado que Ana Quispe pertenece a `empresa_0001`, Cuando calcula la gratificación, Entonces el cálculo incluye solo empleados de `empresa_0001`.

**Notas y dependencias:** ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009). Faltan el monto, la gratificación de diciembre y el efecto de faltas y licencias (H-005, H-029).
---

---
**HU-024** | Épica: É-07 Gratificaciones y CTS | Origen: S-02 | Prioridad: SHOULD | Estimación: 5 puntos | Estado: BLOQUEADA por PREG-11

Como administrador de RRHH, quiero calcular la CTS de noviembre de un empleado del régimen general, para depositarla dentro del plazo.

**Reglas de negocio:** RN-031, RN-036, RN-002

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Ana Quispe solicita la CTS de noviembre de 2026, Cuando el sistema calcula, Entonces toma el período del `01/05/2026` al `31/10/2026` y muestra `15/11/2026` como fecha límite de depósito.
- Escenario 2 (regla violada): Dado el mismo pedido, Cuando se calcula, Entonces el sistema no usa el período del `01/06/2026` al `30/11/2026` ni muestra `30/11/2026` como fecha límite.
- Escenario 3 (aislamiento): Dado que Ana Quispe pertenece a `empresa_0001`, Cuando calcula la CTS, Entonces el cálculo incluye solo empleados de `empresa_0001`.

**Notas y dependencias:** ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009). Falta la regla de la CTS de mayo y la del monto (H-029).
---

---
**HU-025** | Épica: É-07 Gratificaciones y CTS | Origen: S-02 | Prioridad: SHOULD | Estimación: 3 puntos | Estado: BLOQUEADA por PREG-11

Como administrador de RRHH, quiero confirmar de forma explícita el cálculo de la CTS, para que ningún proceso lo apruebe sin mi decisión.

**Reglas de negocio:** RN-032, RN-024

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que existe el cálculo de la CTS de noviembre 2026, Cuando Ana Quispe lo confirma, Entonces el sistema lo marca como aprobado y registra la decisión en `auditoria_decisiones`.
- Escenario 2 (regla violada): Dado que el cálculo no fue confirmado, Cuando llegan las `00:00` del `15/11/2026`, Entonces el sistema no lo marca como aprobado.
- Escenario 3 (permisos): Dado un usuario con rol `empleado`, Cuando intenta confirmar el cálculo, Entonces el sistema no lo aprueba.

**Notas y dependencias:** depende de HU-024; falta la regla equivalente para la confirmación de gratificaciones (H-028).
---

**Definición de Hecho (É-07):**
- Un test unitario por cada regla citada (RN-024, RN-030, RN-031, RN-032) con casos certificados por un contador (PRINCIPIO-009).
- Cobertura de al menos `80%` en reglas de negocio y `60%` general (RN-039).
- Test de integración de aislamiento por empresa y de que ningún cálculo se aprueba sin confirmación humana.
- Fechas con el formato `DD/MM/AAAA` y montos con el formato peruano (RN-035, RN-036); axe-core sin errores AA (RN-038).

---

## Épica É-08: Cobertura del régimen MYPE

---
**HU-026** | Épica: É-08 Cobertura del régimen MYPE | Origen: S-03 | Prioridad: SHOULD | Estimación: 2 puntos | Estado: BLOQUEADA por PREG-02, PREG-12

Como administrador de RRHH, quiero que los empleados del régimen MYPE reciban los días de vacaciones de ese régimen, para no aplicarles las reglas del régimen general.

**Reglas de negocio:** RN-029, RN-026

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Marta Salas está asociada al régimen MYPE y tiene un año completo de servicios, Cuando se calcula su saldo, Entonces gana `15` días.
- Escenario 2 (regla violada): Dado el mismo caso, Cuando se calcula su saldo, Entonces el sistema no le asigna `30` días.
- Escenario 3 (sin mezcla de regímenes): Dado que Luis Mendoza está en el `Régimen General` y tiene un año completo de servicios, Cuando se calcula su saldo, Entonces conserva `30` días.

**Notas y dependencias:** ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009). Solo existe una regla del régimen MYPE; faltan planilla, gratificaciones y CTS para ese régimen (H-013).
---

**Definición de Hecho (É-08):**
- Un test unitario por cada regla citada (RN-026, RN-029) y cobertura de al menos `80%` en reglas de negocio y `60%` general (RN-039).
- Casos de prueba certificados por un contador o abogado laboral para el régimen MYPE (PRINCIPIO-009).
- Test que verifica que ninguna regla de un régimen se aplica a empleados de otro.

---

## Épica É-09: Importación desde Excel

---
**HU-027** | Épica: É-09 Importación desde Excel | Origen: S-04 | Prioridad: SHOULD | Estimación: 5 puntos | Estado: BLOQUEADA por PREG-15

Como administrador de RRHH, quiero revisar una vista previa antes de importar empleados desde Excel, para no guardar datos con errores.

**Reglas de negocio:** RN-034, RN-006, RN-002

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Ana Quispe carga `personal_2026.xlsx` con 25 filas, Cuando revisa la vista previa y pulsa "Confirmar importación", Entonces el sistema guarda las 25 filas.
- Escenario 2 (regla violada): Dado que Ana Quispe carga `personal_2026.xlsx`, Cuando no pulsa "Confirmar importación", Entonces el sistema no guarda ninguna fila.
- Escenario 3 (aislamiento): Dado que Ana Quispe pertenece a `empresa_0001`, Cuando confirma la importación, Entonces todas las filas quedan asociadas a `empresa_0001`.

**Notas y dependencias:** falta definir la validación por fila, los límites, los duplicados y dónde se guarda el archivo cargado, que contiene datos personales en claro (H-032, PREG-15).
---

**Definición de Hecho (É-09):**
- Un test unitario por cada regla citada (RN-006, RN-034) y cobertura de al menos `80%` en reglas de negocio y `60%` general (RN-039).
- Test de integración de aislamiento por empresa y verificación de que el archivo cargado no queda en texto plano.
- axe-core sin errores AA (RN-038) y sin datos personales en logs (RN-021).

---

## Épica É-10: Asistencia y licencias

---
**HU-028** | Épica: É-10 Asistencia y licencias | Origen: S-05 | Prioridad: SHOULD | Estimación: 3 puntos | Estado: BLOQUEADA por PREG-17

Como administrador de RRHH, quiero confirmar de forma explícita una inasistencia injustificada, para que ningún proceso automático sancione a un empleado.

**Reglas de negocio:** RN-033, RN-024

**Criterios de aceptación:**
- Escenario 1 (camino feliz): Dado que Luis Mendoza no asistió el `04/11/2026`, Cuando Ana Quispe marca la inasistencia como injustificada con la justificación "Sin aviso ni certificado", Entonces el sistema la registra y crea el registro en `auditoria_decisiones`.
- Escenario 2 (regla violada): Dado que Luis Mendoza no asistió el `04/11/2026`, Cuando un proceso nocturno intenta marcarla como injustificada sin intervención humana, Entonces el sistema no la marca.
- Escenario 3 (aislamiento): Dado que Luis Mendoza pertenece a `empresa_0001`, Cuando un usuario de `empresa_0002` intenta marcar su inasistencia, Entonces el sistema responde `404`.

**Notas y dependencias:** el alcance de S-05 (registro de asistencia, tardanzas, licencias y su efecto en la planilla) no está decidido (H-035); la opción 3 de PREG-17 la moverá fuera de esta versión.
---

**Definición de Hecho (É-10):**
- Un test unitario por cada regla citada (RN-024, RN-033) y cobertura de al menos `80%` en reglas de negocio y `60%` general (RN-039).
- Test de integración que verifica que ningún proceso automático marca una inasistencia injustificada.
- axe-core sin errores AA (RN-038) y fechas con el formato `DD/MM/AAAA` (RN-036).

---

## Matriz de trazabilidad (RN → HU)

| Regla | Historias que la cubren |
| :--- | :--- |
| RN-001 | HU-001 |
| RN-002 | HU-001, HU-003, HU-004, HU-005, HU-010, HU-012, HU-014, HU-016, HU-017, HU-023, HU-024, HU-027 |
| RN-003 | HU-003, HU-006, HU-007, HU-008, HU-009, HU-013, HU-015, HU-019, HU-020 |
| RN-004 | HU-002 |
| RN-005 | HU-004, HU-009 |
| RN-006 | HU-005, HU-018, HU-027 |
| RN-007 | HU-006 |
| RN-008 | HU-007 |
| RN-009 | HU-008 |
| RN-010 | HU-009 |
| RN-011 | HU-010 |
| RN-012 | HU-011 |
| RN-013 | HU-012 |
| RN-014 | HU-013 |
| RN-015 | HU-014 |
| RN-016 | HU-015 |
| RN-017 | HU-016 |
| RN-018 | HU-017 |
| RN-019 | HU-018 |
| RN-020 | Sin historia |
| RN-021 | Definición de Hecho de todas las épicas |
| RN-022 | Definición de Hecho de É-01 |
| RN-023 | Sin historia |
| RN-024 | HU-011, HU-017, HU-021, HU-022, HU-025, HU-028 |
| RN-025 | HU-022 |
| RN-026 | HU-019, HU-026 |
| RN-027 | HU-020 |
| RN-028 | HU-021 |
| RN-029 | HU-026 |
| RN-030 | HU-023 |
| RN-031 | HU-024 |
| RN-032 | HU-025 |
| RN-033 | HU-028 |
| RN-034 | HU-027 |
| RN-035 | HU-008, HU-010, HU-014 y Definición de Hecho |
| RN-036 | HU-014, HU-024 y Definición de Hecho |
| RN-037 | HU-011 y Definición de Hecho de É-03 |
| RN-038 | Definición de Hecho de todas las épicas |
| RN-039 | Definición de Hecho de todas las épicas |

## Reglas sin historia

| Regla | Prioridad | Motivo |
| :--- | :--- | :--- |
| RN-020 | MUST | Protege la lectura de certificados médicos, funcionalidad C-01 (Could) que no se construye en esta versión; la prioridad MUST es una inconsistencia pendiente (H-016). |
| RN-023 | MUST | Es una prohibición transversal (PRINCIPIO-007) sin funcionalidad propia; se verifica revisando que ninguna historia envíe datos de empleados a terceros. |
| RN-021, RN-022, RN-038, RN-039 | MUST | Reglas transversales cubiertas en la Definición de Hecho de las épicas, sin historia propia. |

## Historias bloqueadas

| Historia | Preguntas abiertas que la bloquean |
| :--- | :--- |
| HU-001 | PREG-04 · modelo de roles |
| HU-002 | PREG-07 · credenciales y acceso |
| HU-006 | PREG-13 · cifrado y gestión de claves |
| HU-007 | PREG-02 · regímenes seleccionables |
| HU-009 | PREG-03 · eliminación frente a retención |
| HU-010, HU-012 | PREG-01 · conceptos y cálculo de la planilla |
| HU-014 | PREG-18 · contenido y acceso de la boleta |
| HU-016 | PREG-10 · alcance y formato de los archivos SUNAT |
| HU-017 | PREG-08 · decisiones y doble control; PREG-10 |
| HU-019 | PREG-12 · ciclo de vida de las vacaciones |
| HU-020, HU-021 | PREG-05 · quién aprueba; PREG-12 |
| HU-023, HU-024, HU-025 | PREG-11 · gratificaciones y CTS |
| HU-026 | PREG-02; PREG-12 |
| HU-027 | PREG-15 · archivos de importación |
| HU-028 | PREG-17 · asistencia y su efecto en la planilla |
