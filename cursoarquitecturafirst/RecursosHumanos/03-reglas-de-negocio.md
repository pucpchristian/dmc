# Catálogo de Reglas de Negocio — Proyecto RH

> **Notas de uso**
> - Todos los ejemplos usan datos ficticios (PRINCIPIO-007).
> - Las reglas marcadas con **⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009)** dependen de valores legales o tributarios. Los valores que aparecen en sus ejemplos son de ilustración y no sustituyen los certificados por un profesional.
> - Los valores de diseño (por ejemplo, 3 intentos y 15 minutos de bloqueo) son propuestas pendientes de aprobación del equipo humano.
> - Cada regla indica su **Origen** (funcionalidad del alcance y principio de la constitución) para facilitar la trazabilidad y el test unitario exigido por el PRINCIPIO-009.

---
**RN-001** | Categoría: Empresas y usuarios | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: M-01 · PRINCIPIO-011  

Cuando el administrador de RRHH cree un usuario, el sistema DEBE asignarle exactamente un rol de entre `administrador_rrhh`, `contador`, `jefe_directo` y `empleado`.  

✅ Ejemplo: Crear el usuario Ana Quispe con el rol `administrador_rrhh` en la empresa `emp_0001`.  
❌ Contraejemplo: Crear un usuario sin rol o con los roles `contador` y `empleado` a la vez.  
---

---
**RN-002** | Categoría: Empresas y usuarios | Prioridad: MUST  
Patrón EARS: Ubiquitous  
Origen: RT-01 · PRINCIPIO-011  

El sistema DEBE incluir la condición `empresa_id`, tomada del token JWT del usuario autenticado, en cada consulta SQL sobre datos de empleados, planillas y boletas.  

✅ Ejemplo: Ejecutar `SELECT * FROM empleados WHERE empresa_id = 'emp_0001'` para el usuario de la empresa `emp_0001`.  
❌ Contraejemplo: Ejecutar `SELECT * FROM empleados` y devolver empleados de las empresas `emp_0001` y `emp_0002`.  
---

---
**RN-003** | Categoría: Empresas y usuarios | Prioridad: MUST  
Patrón EARS: Unwanted  
Origen: RT-01 · PRINCIPIO-011  

Si un usuario de una empresa solicita un empleado que pertenece a otra empresa, el sistema DEBE responder con el código HTTP `404`.  

✅ Ejemplo: El usuario de `emp_0001` solicita `GET /api/v1/empleados/500`, que pertenece a `emp_0002`, y recibe `404`.  
❌ Contraejemplo: El mismo usuario recibe `200` con los datos del empleado `500` de la empresa `emp_0002`.  
---

---
**RN-004** | Categoría: Empresas y usuarios | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: M-01 · PRINCIPIO-004  

Cuando un usuario falle 3 intentos consecutivos de autenticación, el sistema DEBE bloquear el acceso de ese usuario durante 15 minutos.  

✅ Ejemplo: Tras el tercer intento fallido a las `10:00:00`, el sistema rechaza todo intento hasta las `10:15:00`.  
❌ Contraejemplo: El sistema permite un cuarto intento a las `10:01:00` tras tres fallos consecutivos.  
---

---
**RN-005** | Categoría: Empresas y usuarios | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: M-01 · PRINCIPIO-003  

Cuando el administrador de RRHH configure el plazo de retención de documentos laborales de la empresa, el sistema NO DEBE aceptar un valor menor a 5 años.  

✅ Ejemplo: Configurar un plazo de retención de `5` años para la empresa `emp_0001`.  
❌ Contraejemplo: Guardar un plazo de retención de `3` años.  
---

---
**RN-006** | Categoría: Legajo | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: M-02 · PRINCIPIO-004  

Cuando el administrador de RRHH registre un empleado con tipo de documento DNI, el sistema DEBE validar que el número tenga exactamente 8 dígitos numéricos.  

✅ Ejemplo: Registrar al empleado Luis Mendoza con DNI `71234567`.  
❌ Contraejemplo: Registrar un empleado con DNI `7123456` (7 dígitos) o `7123456A`.  
---

---
**RN-007** | Categoría: Legajo | Prioridad: MUST  
Patrón EARS: Ubiquitous  
Origen: M-02 · PRINCIPIO-004  

El sistema DEBE almacenar el número de documento del empleado cifrado con AES-256 en la base de datos PostgreSQL.  

✅ Ejemplo: La columna `numero_documento` contiene un valor `bytea` cifrado para el DNI `71234567`.  
❌ Contraejemplo: Un volcado de la base de datos muestra el valor `71234567` en texto plano.  
---

---
**RN-008** | Categoría: Legajo | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: M-02 · PRINCIPIO-009  

Cuando el administrador de RRHH registre un empleado, el sistema DEBE exigir que se le asocie exactamente un régimen laboral del catálogo del sistema.  

✅ Ejemplo: Registrar a Luis Mendoza con el régimen `Régimen General`.  
❌ Contraejemplo: Guardar el legajo de un empleado sin régimen laboral o con dos regímenes a la vez.  
---

---
**RN-009** | Categoría: Legajo | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: M-02 · PRINCIPIO-010  

Cuando el administrador de RRHH registre la remuneración mensual de un empleado, el sistema DEBE exigir un monto en soles mayor a `S/ 0.00`.  

✅ Ejemplo: Registrar una remuneración mensual de `S/ 2,500.00`.  
❌ Contraejemplo: Registrar una remuneración de `S/ 0.00` o de `S/ -100.00`.  
---

---
**RN-010** | Categoría: Legajo | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: RT-05 · PRINCIPIO-008  

Cuando un usuario solicite eliminar un legajo, el sistema DEBE mostrar el mensaje de confirmación "¿Confirma eliminar el legajo de [empleado]? Esta acción quedará auditada" y ejecutar la eliminación solo tras la confirmación.  

✅ Ejemplo: Al solicitar eliminar el legajo de Luis Mendoza, el sistema muestra el mensaje y elimina el legajo tras pulsar "Confirmar".  
❌ Contraejemplo: Ejecutar `DELETE` sobre el legajo sin mostrar el mensaje de confirmación.  
---

---
**RN-011** | Categoría: Planilla | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: M-03 · PRINCIPIO-009  

Cuando el administrador de RRHH solicite calcular la planilla del mes, el sistema DEBE calcular la remuneración neta de cada empleado como la remuneración bruta menos el total de descuentos.  

✅ Ejemplo: Con remuneración bruta de `S/ 2,500.00` y descuentos de `S/ 325.00` (valor ilustrativo), la remuneración neta es `S/ 2,175.00`.  
❌ Contraejemplo: Calcular una remuneración neta de `S/ 2,825.00` al sumar los descuentos en lugar de restarlos.  

⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).  
---

---
**RN-012** | Categoría: Planilla | Prioridad: MUST  
Patrón EARS: Unwanted  
Origen: M-03 · PRINCIPIO-006  

El sistema NO DEBE cerrar una planilla mensual sin la confirmación explícita de un usuario con rol `administrador_rrhh`.  

✅ Ejemplo: Ana Quispe pulsa "Confirmar cierre" de la planilla 10/2026 y el estado cambia a `cerrada`.  
❌ Contraejemplo: Un proceso programado cierra la planilla 10/2026 el `31/10/2026` sin intervención humana.  
---

---
**RN-013** | Categoría: Planilla | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: M-03 · PRINCIPIO-008  

Cuando el cálculo de una planilla produzca una remuneración neta menor a `S/ 0.00`, el sistema DEBE detener el cálculo y generar una alerta con el identificador del registro para intervención humana.  

✅ Ejemplo: El cálculo arroja `S/ -50.00` para el empleado `emp_0001_0042`; el sistema se detiene y abre una alerta con ese identificador.  
❌ Contraejemplo: Continuar el cálculo y guardar la remuneración neta negativa de `S/ -50.00`.  
---

---
**RN-014** | Categoría: Planilla | Prioridad: MUST  
Patrón EARS: State-driven  
Origen: M-03 · PRINCIPIO-006  

Mientras una planilla esté en estado `cerrada`, el sistema NO DEBE permitir modificar sus montos.  

✅ Ejemplo: Rechazar el intento de cambiar un descuento en la planilla 10/2026 en estado `cerrada`.  
❌ Contraejemplo: Permitir editar la remuneración neta de un empleado en la planilla 10/2026 ya cerrada.  
---

---
**RN-015** | Categoría: Boletas | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: M-04 · PRINCIPIO-010  

Cuando el administrador de RRHH cierre una planilla mensual, el sistema DEBE generar una boleta de pago por cada empleado incluido en esa planilla.  

✅ Ejemplo: Al cerrar la planilla 10/2026 con 12 empleados, el sistema genera 12 boletas.  
❌ Contraejemplo: Cerrar la planilla 10/2026 con 12 empleados y generar 10 boletas.  
---

---
**RN-016** | Categoría: Boletas | Prioridad: MUST  
Patrón EARS: Unwanted  
Origen: M-04 · PRINCIPIO-004  

El sistema NO DEBE permitir que un usuario con rol `empleado` consulte las boletas de pago de otro empleado.  

✅ Ejemplo: Luis Mendoza consulta su boleta 10/2026 y recibe `200`; al solicitar la de Ana Quispe recibe `403`.  
❌ Contraejemplo: Luis Mendoza accede a la boleta 10/2026 de Ana Quispe.  
---

---
**RN-017** | Categoría: Archivos SUNAT | Prioridad: MUST  
Patrón EARS: Ubiquitous  
Origen: M-05 · PRINCIPIO-003  

El sistema DEBE generar el archivo plano de T-Registro con el layout vigente publicado por SUNAT a la fecha de generación.  

✅ Ejemplo: Generar el archivo el `05/11/2026` con el layout que SUNAT tiene vigente en esa fecha.  
❌ Contraejemplo: Generar el archivo con un layout de una versión anterior ya reemplazada por SUNAT.  

⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).  
---

---
**RN-018** | Categoría: Archivos SUNAT | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: M-05 · PRINCIPIO-008  

Cuando un usuario solicite exportar el archivo plano PLAME, el sistema DEBE exigir la aprobación de un usuario con rol `administrador_rrhh` antes de generar el archivo.  

✅ Ejemplo: Ana Quispe aprueba la exportación del PLAME 10/2026 y el sistema genera el archivo.  
❌ Contraejemplo: El sistema genera y descarga el archivo PLAME 10/2026 sin aprobación registrada.  

⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).  
---

---
**RN-019** | Categoría: Archivos SUNAT | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: M-05 · PRINCIPIO-003  

Cuando un trabajador de la planilla no tenga un número de documento válido, el sistema DEBE bloquear la generación del archivo plano y mostrar el nombre del trabajador afectado.  

✅ Ejemplo: El trabajador Carlos Rojas no tiene DNI; el sistema bloquea la generación y muestra "Carlos Rojas".  
❌ Contraejemplo: Generar el archivo con el campo de documento vacío para Carlos Rojas.  
---

---
**RN-020** | Categoría: Seguridad y auditoría | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: RT-03 · PRINCIPIO-004  

Cuando un usuario lea un certificado médico, el sistema DEBE registrar en `auditoria_accesos` el usuario, la fecha y la hora de la lectura.  

✅ Ejemplo: Ana Quispe lee el certificado médico del empleado `emp_0001_0042` el `05/11/2026` a las `15:30` y se crea el registro en `auditoria_accesos`.  
❌ Contraejemplo: Una lectura del certificado médico sin registro en `auditoria_accesos`.  
---

---
**RN-021** | Categoría: Seguridad y auditoría | Prioridad: MUST  
Patrón EARS: Unwanted  
Origen: RT-02 · PRINCIPIO-004  

El sistema NO DEBE escribir en los logs de la aplicación el número de documento ni el número de teléfono de un empleado.  

✅ Ejemplo: El log registra "Empleado actualizado: id `emp_0001_0042`".  
❌ Contraejemplo: El log registra "Teléfono de Luis Mendoza: 987654321".  
---

---
**RN-022** | Categoría: Seguridad y auditoría | Prioridad: MUST  
Patrón EARS: Ubiquitous  
Origen: RT-02 · PRINCIPIO-004  

El sistema DEBE aceptar conexiones de clientes únicamente mediante TLS 1.3.  

✅ Ejemplo: Una conexión HTTPS negociada con TLS 1.3 es aceptada.  
❌ Contraejemplo: Una conexión HTTP sin cifrar o negociada con TLS 1.0 es aceptada.  
---

---
**RN-023** | Categoría: Seguridad y auditoría | Prioridad: MUST  
Patrón EARS: Unwanted  
Origen: Transversal · PRINCIPIO-007  

El sistema NO DEBE enviar datos personales o sensibles de empleados a un servicio de IA de terceros sin contrato de encargado de tratamiento vigente y anonimización previa verificable.  

✅ Ejemplo: Digitalizar un certificado médico con OCR local (Tesseract) en el VPS de Lima.  
❌ Contraejemplo: Enviar el legajo completo de un empleado a una API pública de LLM sin contrato ni anonimización.  
---

---
**RN-024** | Categoría: Decisiones humanas | Prioridad: MUST  
Patrón EARS: Event-driven  
Origen: RT-03 · PRINCIPIO-006  

Cuando un usuario apruebe o rechace una decisión que afecte derechos del trabajador, el sistema DEBE registrar en `auditoria_decisiones` el `usuario_id`, el `timestamp` y la `justificacion`.  

✅ Ejemplo: Ana Quispe rechaza una solicitud con la justificación "Cierre contable del 28/11/2026 al 30/11/2026" y se crea el registro con su `usuario_id` y la hora.  
❌ Contraejemplo: Guardar el rechazo de la solicitud sin `justificacion` o sin `usuario_id`.  
---

---
**RN-025** | Categoría: Decisiones humanas | Prioridad: SHOULD  
Patrón EARS: Unwanted  
Origen: S-01 · PRINCIPIO-006  

El sistema NO DEBE permitir que un agente de IA rechace una solicitud de vacaciones sin la confirmación explícita de un usuario con rol `administrador_rrhh`.  

✅ Ejemplo: El agente propone "rechazar por superposición con período de cierre contable" y la solicitud permanece `pendiente` hasta que Ana Quispe decide.  
❌ Contraejemplo: El agente cambia el estado de la solicitud a `rechazada` por su cuenta.  
---

---
**RN-026** | Categoría: Vacaciones | Prioridad: SHOULD  
Patrón EARS: Ubiquitous  
Origen: S-01 · PRINCIPIO-009  

El sistema DEBE calcular el saldo de vacaciones de un empleado del régimen general como los días ganados menos los días gozados, a razón de 30 días calendario ganados por año completo de servicios.  

✅ Ejemplo: Un empleado con un año completo de servicios y 10 días gozados tiene un saldo de `20` días.  
❌ Contraejemplo: Mostrar un saldo de `30` días para un empleado que ya gozó 10 días en el mismo año.  

⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).  
---

---
**RN-027** | Categoría: Vacaciones | Prioridad: SHOULD  
Patrón EARS: Event-driven  
Origen: S-01 · PRINCIPIO-006  

Cuando un empleado envíe una solicitud de vacaciones con más días que su saldo, el sistema DEBE marcarla con la alerta "excede saldo" y derivarla a un usuario con rol `administrador_rrhh` para su decisión.  

✅ Ejemplo: Una solicitud de `25` días con saldo de `20` queda `pendiente` con la alerta "excede saldo" para Ana Quispe.  
❌ Contraejemplo: El sistema rechaza automáticamente la solicitud de `25` días sin pasar por un humano.  
---

---
**RN-028** | Categoría: Vacaciones | Prioridad: SHOULD  
Patrón EARS: Event-driven  
Origen: S-01 · PRINCIPIO-009  

Cuando un usuario con rol `administrador_rrhh` apruebe una solicitud de vacaciones, el sistema DEBE descontar del saldo del empleado los días aprobados.  

✅ Ejemplo: Con saldo de `20` días y una aprobación de `8` días, el saldo pasa a `12` días.  
❌ Contraejemplo: Aprobar `8` días y mantener el saldo en `20` días.  
---

---
**RN-029** | Categoría: Vacaciones | Prioridad: SHOULD  
Patrón EARS: State-driven  
Origen: S-03 · PRINCIPIO-009  

Mientras un empleado esté asociado al régimen MYPE, el sistema DEBE asignarle 15 días calendario de vacaciones por año completo de servicios.  

✅ Ejemplo: Un empleado del régimen MYPE con un año completo de servicios gana `15` días.  
❌ Contraejemplo: Asignar `30` días a un empleado del régimen MYPE.  

⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).  
---

---
**RN-030** | Categoría: Gratificaciones y CTS | Prioridad: SHOULD  
Patrón EARS: Event-driven  
Origen: S-02 · PRINCIPIO-009  

Cuando el administrador de RRHH solicite el cálculo de la gratificación de julio para un empleado del régimen general, el sistema DEBE considerar los meses completos laborados entre el `01/01` y el `30/06` del mismo año.  

✅ Ejemplo: Un empleado que ingresó el `15/02/2026` tiene `4` meses completos (marzo a junio) para la gratificación de julio de 2026.  
❌ Contraejemplo: Contar `5` meses para ese empleado al incluir febrero, mes en el que no completó el período.  

⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).  
---

---
**RN-031** | Categoría: Gratificaciones y CTS | Prioridad: SHOULD  
Patrón EARS: Event-driven  
Origen: S-02 · PRINCIPIO-009  

Cuando el administrador de RRHH solicite el cálculo de la CTS de noviembre para un empleado del régimen general, el sistema DEBE tomar el período del `01/05` al `31/10` y mostrar el `15/11` como fecha límite de depósito.  

✅ Ejemplo: Para el cálculo de 2026, el período es `01/05/2026` a `31/10/2026` y la fecha límite es `15/11/2026`.  
❌ Contraejemplo: Usar el período `01/06/2026` a `30/11/2026` o mostrar `30/11/2026` como fecha límite.  

⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).  
---

---
**RN-032** | Categoría: Gratificaciones y CTS | Prioridad: SHOULD  
Patrón EARS: Unwanted  
Origen: S-02 · PRINCIPIO-006  

El sistema NO DEBE dar por aprobado el cálculo de la CTS sin la confirmación explícita de un usuario con rol `administrador_rrhh`.  

✅ Ejemplo: Ana Quispe confirma el cálculo de la CTS de noviembre 2026 y queda registrado en `auditoria_decisiones`.  
❌ Contraejemplo: El sistema marca el cálculo de la CTS como aprobado a las `00:00` del `15/11/2026` sin intervención humana.  
---

---
**RN-033** | Categoría: Asistencia | Prioridad: SHOULD  
Patrón EARS: Event-driven  
Origen: S-05 · PRINCIPIO-006  

Cuando un usuario marque una inasistencia como injustificada, el sistema DEBE exigir la confirmación de un usuario con rol `administrador_rrhh` y una justificación registrada.  

✅ Ejemplo: Ana Quispe marca la inasistencia del `04/11/2026` de Luis Mendoza como injustificada con la justificación "Sin aviso ni certificado", y queda registrada.  
❌ Contraejemplo: Un job nocturno marca como injustificada la inasistencia del `04/11/2026` sin intervención humana.  
---

---
**RN-034** | Categoría: Importación | Prioridad: SHOULD  
Patrón EARS: Event-driven  
Origen: S-04 · PRINCIPIO-008  

Cuando el administrador de RRHH cargue un archivo de Excel con empleados, el sistema DEBE mostrar una vista previa de las filas y guardar los datos solo tras la confirmación del usuario.  

✅ Ejemplo: Cargar `personal_2026.xlsx` con 25 filas, revisar la vista previa y pulsar "Confirmar importación".  
❌ Contraejemplo: Guardar las 25 filas en la base de datos apenas se carga el archivo.  
---

---
**RN-035** | Categoría: Localización | Prioridad: MUST  
Patrón EARS: Ubiquitous  
Origen: RT-06 · PRINCIPIO-010  

El sistema DEBE formatear todos los montos monetarios en soles con el prefijo `S/`, punto (`.`) como separador decimal y coma (`,`) como separador de miles.  

✅ Ejemplo: Mostrar el sueldo bruto como `S/ 1,250.50` en la boleta.  
❌ Contraejemplo: Mostrar `$1250.50` o `1250.5` en la boleta.  
---

---
**RN-036** | Categoría: Localización | Prioridad: MUST  
Patrón EARS: Ubiquitous  
Origen: RT-06 · PRINCIPIO-010  

El sistema DEBE mostrar todas las fechas con el formato `DD/MM/AAAA`.  

✅ Ejemplo: Mostrar la fecha de pago como `15/04/2026`.  
❌ Contraejemplo: Mostrar la fecha de pago como `04/15/2026`.  
---

---
**RN-037** | Categoría: Localización | Prioridad: MUST  
Patrón EARS: Ubiquitous  
Origen: RT-06 · PRINCIPIO-010  

El sistema DEBE registrar la hora de cada evento con la zona horaria `America/Lima` (UTC-5).  

✅ Ejemplo: Registrar una lectura a las `15:30` `America/Lima`.  
❌ Contraejemplo: Registrar la misma lectura a las `20:30` en UTC sin conversión.  
---

---
**RN-038** | Categoría: Accesibilidad | Prioridad: MUST  
Patrón EARS: Ubiquitous  
Origen: RT-04 · PRINCIPIO-005  

La interfaz DEBE mantener un ratio de contraste de al menos `4.5:1` en todo el texto, conforme al nivel AA de WCAG 2.1.  

✅ Ejemplo: El botón "Solicitar vacaciones" tiene un contraste de `5.1:1`.  
❌ Contraejemplo: Un botón crítico con un contraste de `2.8:1`.  
---

---
**RN-039** | Categoría: Calidad | Prioridad: MUST  
Patrón EARS: Ubiquitous  
Origen: RT-07 · PRINCIPIO-009  

Todo cambio en el código DEBE mantener una cobertura de pruebas de al menos `80%` en las reglas de negocio.  

✅ Ejemplo: Un PR que agrega la regla RN-030 deja la cobertura del módulo de negocio en `85%`.  
❌ Contraejemplo: Mergear un cambio que baja la cobertura del módulo de negocio a `72%`.  
---
