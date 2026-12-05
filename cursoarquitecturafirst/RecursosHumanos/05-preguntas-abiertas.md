# Preguntas Abiertas y Puntos de Decisión Pendientes — Proyecto RH

Este documento consolida los hallazgos de la auditoría QA del Spec Pack de **RH** (`00-constitucion.md`, `01-project-brief.md`, `02-alcance.md`, `03-reglas-de-negocio.md` y `04-glosario.md`). Separa los defectos que se corrigen en los documentos de las decisiones que no puede asumir un agente de IA ni un desarrollador y que requieren una decisión formal del equipo humano.

> **Criterios de la auditoría**
> - No se inventan reglas ni valores legales: donde falta una regla se señala la falta y el equipo decide. Los parámetros legales y tributarios se validan con contador o abogado laboral (PRINCIPIO-009).
> - Las **opciones** de cada pregunta son alternativas para decidir, no recomendaciones.
> - Tipos de resolución: **Corrección** (se arregla en el documento sin decidir nada nuevo) y **Decisión** (requiere decisión humana; tiene su pregunta en la sección 3).

---

## 1. Resumen ejecutivo

| Severidad | Cantidad |
| :--- | :--- |
| CRÍTICA | 3 |
| ALTA | 20 |
| MEDIA | 25 |
| BAJA | 5 |
| **Total** | **53** |

| Tipo de resolución | Cantidad |
| :--- | :--- |
| Corrección del documento | 24 |
| Decisión humana (genera pregunta abierta) | 29, agrupadas en 20 preguntas |

**Hallazgos críticos:**
- **H-010:** RN-010 permite eliminar un legajo con una sola confirmación, pero la retención mínima es de 5 años (RN-005, PRINCIPIO-003).
- **H-021:** el Must M-03 (planilla) solo tiene una fórmula de neto; no hay reglas de cálculo implementables.
- **H-022:** el cifrado AES-256 cubre solo el documento; la constitución exige cifrar nombre, teléfono, dirección e ingresos.

---

## 2. Hallazgos por categoría

### 2.1 Ambigüedades

| ID | Sev. | Ubicación | Problema | Sugerencia | Tipo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| H-001 | ALTA | 03 · RN-004 | "Intentos consecutivos de autenticación" no define qué cuenta como intento, si un acceso exitoso reinicia el contador ni si el bloqueo es por usuario o por origen de la conexión. | Redactar la regla con la unidad de bloqueo y la condición de reinicio explícitas. | Corrección |
| H-002 | ALTA | 03 · RN-017 | "Layout vigente publicado por SUNAT a la fecha de generación" no es verificable por un test: no hay fuente de verdad ni identificador de versión. | Definir cómo se registra y actualiza el layout vigente y probar contra esa versión. | Decisión (PREG-10) |
| H-003 | ALTA | 03 · RN-024 | "Decisión que afecte derechos del trabajador" no tiene lista cerrada; las reglas RN-012, RN-025, RN-032 y RN-033 cubren casos sueltos. | Enumerar las decisiones que exigen confirmación humana. | Decisión (PREG-08) |
| H-004 | MEDIA | 03 · RN-018 | No aclara si el mismo usuario que solicita la exportación puede aprobarla. | Definir si se exige un segundo usuario aprobador. | Decisión (PREG-08) |
| H-005 | MEDIA | 03 · RN-030 | "Meses completos" no está definido; no se especifica el efecto de faltas, licencias sin goce y descansos médicos en el cómputo. | Definir el criterio con contador o abogado laboral. | Decisión (PREG-11) |
| H-006 | MEDIA | 03 · RN-026 | "Año completo de servicios" no define el cómputo desde la fecha de ingreso, las vacaciones truncas ni la acumulación entre años. | Definir el criterio con contador o abogado laboral. | Decisión (PREG-12) |
| H-007 | MEDIA | 03 · RN-013 | "Detener el cálculo" no precisa si se detiene la planilla completa o solo al empleado afectado, ni quién recibe la alerta. | Especificar el alcance de la detención y el destinatario de la alerta. | Corrección |
| H-008 | MEDIA | 03 · RN-009 | No define si la remuneración mensual aplica a jornada parcial o pago por hora, ni si hay tope superior o verificación contra el mínimo legal. | Definir las modalidades de remuneración del MVP. | Decisión (PREG-01) |
| H-009 | MEDIA | 03 · RN-023 | "Anonimización previa verificable" no tiene criterio de verificación; "servicio de IA" no menciona el OCR en la nube ni la analítica externa que sí nombra el PRINCIPIO-007. | Alinear la redacción con PRINCIPIO-007 y definir cómo se verifica la anonimización. | Corrección |

### 2.2 Contradicciones

| ID | Sev. | Ubicación | Problema | Sugerencia | Tipo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| H-010 | CRÍTICA | 03 · RN-010 vs RN-005 · PRINCIPIO-003 | RN-010 permite eliminar un legajo con una confirmación; RN-005 y PRINCIPIO-003 exigen conservar documentos laborales al menos 5 años. | Definir cuándo y cómo puede eliminarse un legajo. | Decisión (PREG-03) |
| H-011 | ALTA | 03 · RN-001 vs RN-016, S-01, M-04 | RN-001 asigna "exactamente un rol", pero un administrador o jefe directo también es empleado y necesita su boleta y sus solicitudes. | Definir el modelo de roles. | Decisión (PREG-04) |
| H-012 | ALTA | 03 · RN-001, RN-002 vs 01 · §4 y 02 · usuarios | El token con un único `empresa_id` impide que un contador atienda varias empresas, que el brief propone como canal. | Definir si un usuario puede pertenecer a más de una empresa. | Decisión (PREG-06) |
| H-013 | ALTA | 03 · RN-008, RN-011 vs 01 y 02 · MVP | El brief exige cualquier régimen y el MVP cubre uno; RN-008 acepta cualquier régimen del catálogo y RN-011 calcula igual para todos. | Definir qué regímenes puede seleccionar el sistema en el MVP. | Decisión (PREG-02) |
| H-014 | ALTA | 01 · §2 y 02 · usuarios vs 03 · RN-025, RN-027, RN-028 | El brief y el alcance incluyen al jefe directo como aprobador; las reglas solo permiten decidir al `administrador_rrhh`. | Definir quién aprueba las solicitudes. | Decisión (PREG-05) |
| H-015 | ALTA | 03 · RN-017 vs RN-018 · PRINCIPIO-008 | La exportación PLAME exige aprobación humana y la de T-Registro no, aunque ambas son exportaciones de datos de empleados. | Aplicar PRINCIPIO-008 a las dos exportaciones. | Corrección |
| H-016 | MEDIA | 03 · RN-020 vs 02 · C-01 | RN-020 es MUST pero protege un certificado médico, funcionalidad que es COULD. | Alinear la prioridad o generalizar la regla a todo dato sensible. | Corrección |
| H-017 | MEDIA | 03 · RN-035 · PRINCIPIO-010 vs RN-017, RN-018 | PRINCIPIO-010 exige el formato peruano en toda exportación; los archivos planos de SUNAT pueden requerir su propio formato. | Registrar una excepción mediante ADR si aplica. | Decisión (PREG-10) |
| H-018 | MEDIA | 03 · RN-005 vs 02 · M-01 | RN-005 cita M-01 como origen, pero el alcance no incluye la configuración de retención en ninguna funcionalidad. | Agregar la funcionalidad al alcance o corregir el origen. | Corrección |
| H-019 | MEDIA | 01 · §5 vs 02 | Los KPIs de adopción y NPS necesitan telemetría y encuesta in-app que no figuran en el alcance; PRINCIPIO-007 limita la analítica externa. | Decidir cómo se miden esos KPIs. | Decisión (PREG-19) |
| H-020 | BAJA | 03 · RN-030, RN-031 vs RN-036 | Las reglas usan fechas sin año (`01/01`, `30/06`, `15/11`) y RN-036 exige `DD/MM/AAAA`. | Escribir las fechas con año o declarar el formato de fecha recurrente. | Corrección |

### 2.3 Reglas faltantes

| ID | Sev. | Ubicación | Problema | Sugerencia | Tipo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| H-021 | CRÍTICA | 02 · M-03 · 03 | Solo RN-011 describe el cálculo. Faltan reglas para los conceptos del bruto, los descuentos, el prorrateo por mes parcial, el sistema de pensiones, el redondeo y la precisión (`numeric(12,2)`). | Definir los conceptos del MVP con un contador y crear una regla por concepto. | Decisión (PREG-01) |
| H-022 | CRÍTICA | 03 · RN-007, RN-021 · PRINCIPIO-004 | Cifrado y no-logs cubren solo el documento (y el teléfono en logs). La constitución exige cifrar nombre, teléfono, dirección e ingresos, además de certificados y datos de discapacidad. Falta también la gestión de claves. | Agregar reglas por dato protegido y definir el manejo de claves. | Decisión (PREG-13) |
| H-023 | ALTA | 02 · M-01 · 01 · §5 | No hay reglas de credenciales, expiración de sesión, alta de acceso del empleado ni recuperación de acceso. | Definir el esquema de autenticación. | Decisión (PREG-07) |
| H-024 | ALTA | 03 · RN-002, RN-003 · PRINCIPIO-011 | El aislamiento cubre empleados, planillas y boletas. Faltan usuarios, auditorías, reportes, importaciones y exportaciones. | Extender el filtro por empresa a todo recurso y a todo agente. | Corrección |
| H-025 | ALTA | 03 · RN-016 · PRINCIPIO-004 | No hay matriz de permisos por rol sobre remuneraciones, boletas y datos sensibles; no se define si el jefe directo ve las boletas de su equipo. | Definir los permisos por rol. | Decisión (PREG-04) |
| H-026 | ALTA | 03 · RN-014 | No hay regla para corregir una planilla cerrada ni para evitar dos planillas del mismo período. | Definir el mecanismo de corrección. | Decisión (PREG-09) |
| H-027 | ALTA | 02 · M-05 · 03 | Falta la regla de PLAME, la validación previa del archivo (KPI de 100 % sin observaciones) y el tratamiento de bajas o ceses en T-Registro. | Definir el alcance de los archivos SUNAT en el MVP. | Decisión (PREG-10) |
| H-028 | ALTA | 03 · RN-032 · PRINCIPIO-006 | La confirmación humana existe para la CTS pero no para la gratificación. | Agregar la regla equivalente para gratificaciones. | Corrección |
| H-029 | ALTA | 02 · S-02 · 03 | Faltan reglas de la gratificación de diciembre, de la CTS de mayo y del monto de cada beneficio. | Definir y certificar las reglas con un contador. | Decisión (PREG-11) |
| H-030 | ALTA | 03 · RT-03 · PRINCIPIO-004 | No hay regla que impida modificar o eliminar `auditoria_accesos` y `auditoria_decisiones`. | Agregar la regla de inmutabilidad de las auditorías. | Corrección |
| H-031 | ALTA | 03 · RN-025 · PRINCIPIO-006 | Solo se prohíbe que la IA rechace vacaciones. PRINCIPIO-006 prohíbe toda decisión automatizada sobre denegar, aprobar o rechazar beneficios, marcar faltas o calcular despidos. | Agregar una regla general que cubra todos los casos. | Corrección |
| H-032 | ALTA | 02 · S-04 · 03 · RN-034 | La importación no define validación por fila, límites, duplicados ni el manejo del archivo cargado, que contiene datos personales en claro. | Definir la política de archivos de importación. | Decisión (PREG-15) |
| H-033 | ALTA | 00 · PRINCIPIO-003 · 02 · dependencias | No hay condición que impida operar con datos reales sin ODP designado ni contrato de encargado de tratamiento entre RH y la empresa cliente. | Definir cómo se verifica ese requisito antes de operar. | Decisión (PREG-16) |
| H-034 | MEDIA | 02 · M-01 | No hay reglas de quién da de alta a una empresa ni del acceso del personal de soporte a datos de clientes (PRINCIPIO-011). | Definir el rol de operador de plataforma. | Decisión (PREG-06) |
| H-035 | MEDIA | 02 · S-05 · 03 | Solo existe RN-033. Faltan reglas de registro de asistencia, tardanzas, licencias y su efecto en la planilla. | Definir el alcance de asistencia. | Decisión (PREG-17) |
| H-036 | MEDIA | 02 · S-01 · 03 | Faltan reglas de cancelación tras la aprobación, solicitudes superpuestas, períodos de cierre y saldo negativo. | Definir el ciclo de vida de la solicitud. | Decisión (PREG-12) |
| H-037 | MEDIA | 02 · M-04 · 03 | Faltan el contenido mínimo de la boleta, la regla positiva de que el empleado consulta la suya y el acceso de empleados cesados. | Definir la boleta con un contador. | Decisión (PREG-18) |
| H-038 | MEDIA | 03 · RN-006 | Solo se valida el DNI; faltan otros tipos de documento y la unicidad de un empleado dentro de la empresa. | Definir los tipos de documento y la política de duplicados. | Decisión (PREG-14) |
| H-039 | MEDIA | 03 · RN-005 | No hay regla para el vencimiento de la retención ni valor por defecto del plazo. | Definir el tratamiento al vencer el plazo. | Decisión (PREG-03) |
| H-040 | MEDIA | 03 · RN-022 · PRINCIPIO-004 | TLS 1.3 se limita a "clientes"; faltan la conexión interna con PostgreSQL y los respaldos cifrados. | Extender la regla a todo tráfico y respaldo. | Corrección |
| H-041 | MEDIA | 03 · RN-038 · PRINCIPIO-005 | Solo se cubre el contraste; faltan navegación por teclado, foco visible y texto alternativo. | Agregar una regla por cada criterio. | Corrección |
| H-042 | MEDIA | 03 · RN-039 · PRINCIPIO-009 | Solo se cubre el 80 %; faltan el 60 % general, un test por regla y los casos certificados por contador. | Agregar las reglas faltantes. | Corrección |

### 2.4 Inconsistencias de glosario

| ID | Sev. | Ubicación | Problema | Sugerencia | Tipo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| H-043 | ALTA | 04 vs 00, 01, 03 | El mismo rol aparece como "Jefe de RRHH" (constitución y brief), "Administrador de RRHH" (glosario) y `administrador_rrhh` (reglas). | Unificar el término y registrar los sinónimos en el glosario. | Corrección |
| H-044 | MEDIA | 04 | Términos usados sin definir: descuento, período, solicitud de vacaciones, inasistencia injustificada, tardanza, licencia, alta, baja, layout, autoservicio, mes completo, año completo de servicios, vacaciones y descanso médico. | Agregar las definiciones. | Corrección |
| H-045 | MEDIA | 04 vs 01, 02, 03 | "Empleado" está definido, pero "trabajador" se usa como sinónimo en reglas y documentos sin aclararlo. | Elegir un término o definir ambos. | Corrección |
| H-046 | MEDIA | 04 · Régimen general, Planilla | La definición de "Régimen general" repite el valor de 30 días de RN-026 (riesgo de divergencia) y "Planilla" lista el estado `abierta`, que las reglas no definen. | Remitir las cifras a las reglas y alinear los estados. | Corrección |

### 2.5 Debilidades de formato

| ID | Sev. | Ubicación | Problema | Sugerencia | Tipo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| H-047 | MEDIA | 03 · RN-010, RN-013, RN-019, RN-027, RN-031, RN-033, RN-035 | Reglas compuestas (dos acciones o dos condiciones), contrarias a la restricción "no escribas reglas compuestas" y a un test por regla. | Dividir cada una en reglas atómicas. | Corrección |
| H-048 | MEDIA | 03 · RN-012, RN-016, RN-021, RN-023, RN-025, RN-032 | Etiquetadas "Unwanted" pero redactadas como "NO DEBE" sin la estructura "Si [condición no deseada], entonces…". | Reescribir con la estructura EARS o cambiar el patrón. | Corrección |
| H-049 | MEDIA | 03 · RN-011, RN-017, RN-018, RN-026, RN-029, RN-030, RN-031 | La marca de validación legal es texto libre al final de la regla; no es un campo del formato y no se puede filtrar. | Agregar el campo "Validación legal: PENDIENTE/CERTIFICADA" al encabezado. | Corrección |
| H-050 | BAJA | 03 · ejemplos | Identificadores ambiguos: `emp_0001` (empresa) y `emp_0001_0042` (empleado) comparten prefijo; RN-003 usa un id numérico. | Unificar la convención de identificadores. | Corrección |
| H-051 | BAJA | 03 · RN-023 | El campo `Origen` indica "Transversal", que no es un ID del alcance. | Citar un ID de RT o ampliar el formato. | Corrección |
| H-052 | BAJA | 03 · RN-024, RN-017, RN-033, RN-039 · PRINCIPIO-001 | Anglicismos en reglas y ejemplos (`timestamp`, `layout`, `job`, `PR`); la constitución usa `timestamp` en sus ejemplos. | Definir una lista de excepciones técnicas. | Decisión (PREG-20) |
| H-053 | BAJA | 03, 04 | Sin versión, fecha ni estado (el brief sí los tiene); separadores `---` duplicados entre reglas. | Agregar el encabezado de versión y limpiar los separadores. | Corrección |

---

## 3. Preguntas abiertas para el equipo humano

### PREG-01: Conceptos y reglas de cálculo de la planilla del MVP
- **Hallazgos:** H-021, H-008 · **Severidad máxima:** CRÍTICA
- **Contexto:** M-03 exige calcular la planilla mensual, pero RN-011 solo define neto = bruto − descuentos.
- **Incógnita:** ¿Qué conceptos remunerativos y qué descuentos cubre el MVP, y qué modalidades de remuneración (mensual, jornada parcial, por hora) se admiten?
- **Opciones:**
  1. Solo remuneración básica y descuentos de ley.
  2. Lo anterior más conceptos variables (asignaciones, horas extras, bonificaciones).
  3. Conceptos configurables por empresa, con certificación por contador antes de usarse.
- **Acción requerida:** Aprobar la lista cerrada con un contador y crear una regla RN por concepto, redondeo incluido.

---

### PREG-02: Regímenes laborales seleccionables en el MVP
- **Hallazgos:** H-013 · **Severidad máxima:** ALTA
- **Contexto:** El brief exige soportar cualquier régimen; el alcance propone el régimen general para el MVP; RN-008 acepta cualquier régimen del catálogo.
- **Incógnita:** ¿Qué debe hacer el sistema si se asigna un régimen cuyas reglas no están certificadas?
- **Opciones:**
  1. El catálogo solo contiene los regímenes certificados.
  2. El catálogo es completo, pero el cálculo de planilla se bloquea para regímenes sin reglas certificadas.
  3. Permitir el cálculo con una marca visible "sin certificar".
- **Acción requerida:** Elegir la opción y definir la regla de bloqueo.

---

### PREG-03: Eliminación de legajos frente al plazo de retención
- **Hallazgos:** H-010, H-039 · **Severidad máxima:** CRÍTICA
- **Contexto:** RN-010 permite eliminar un legajo con confirmación; RN-005 y PRINCIPIO-003 exigen retener documentos al menos 5 años.
- **Incógnita:** ¿Se permite eliminar un legajo antes de vencer la retención y qué ocurre cuando el plazo vence?
- **Opciones:**
  1. Nunca eliminar: solo archivar o dar de baja.
  2. Eliminar solo tras vencer la retención, con doble confirmación humana y auditoría.
  3. Eliminar antes del plazo solo por pedido legal del titular, con aprobación documentada.
- **Acción requerida:** Aprobar el modelo de persistencia y la regla de vencimiento.

---

### PREG-04: Modelo de roles y matriz de permisos
- **Hallazgos:** H-011, H-025 · **Severidad máxima:** ALTA
- **Contexto:** RN-001 asigna un solo rol por usuario; los administradores y jefes también son empleados.
- **Incógnita:** ¿Un usuario puede tener varios roles, y qué datos de remuneración y boletas puede ver cada rol, incluido el jefe directo sobre su equipo?
- **Opciones:**
  1. Varios roles por usuario.
  2. Un rol de acceso más un vínculo permanente al legajo de empleado.
  3. Cuentas separadas para cada función de una misma persona.
- **Acción requerida:** Definir el modelo y publicar la matriz de permisos como regla.

---

### PREG-05: Quién aprueba las solicitudes de vacaciones
- **Hallazgos:** H-014 · **Severidad máxima:** ALTA
- **Contexto:** El brief y el alcance incluyen al jefe directo como aprobador; las reglas solo permiten decidir al administrador de RRHH.
- **Incógnita:** ¿Quién decide una solicitud?
- **Opciones:**
  1. Solo el administrador de RRHH.
  2. El jefe directo, con confirmación final de RRHH.
  3. El jefe directo o RRHH, según una configuración por empresa.
- **Acción requerida:** Ajustar RN-025, RN-027 y RN-028 a la opción elegida.

---

### PREG-06: Contador con varias empresas y operador de plataforma
- **Hallazgos:** H-012, H-034 · **Severidad máxima:** ALTA
- **Contexto:** El token lleva un único `empresa_id`; el brief propone a los estudios contables como canal; no se define quién da de alta a las empresas ni cómo accede el soporte.
- **Incógnita:** ¿Puede un usuario pertenecer a varias empresas y quién opera la plataforma?
- **Opciones:**
  1. Una cuenta por empresa, incluso para el mismo contador.
  2. Una cuenta con selector de empresa y token emitido por empresa activa.
  3. Entidad "estudio contable" con empresas delegadas.
  4. Para el operador de plataforma: sin acceso a datos de empleados; solo gestiona empresas.
- **Acción requerida:** Elegir el modelo sin violar PRINCIPIO-011 y definir el rol de operador.

---

### PREG-07: Credenciales y acceso de los usuarios
- **Hallazgos:** H-023 · **Severidad máxima:** ALTA
- **Contexto:** No hay reglas de credenciales, sesión, alta de acceso del empleado ni recuperación. Los 3 intentos y 15 minutos de RN-004 son valores de diseño propuestos, no decididos.
- **Incógnita:** ¿Cómo se autentican los usuarios y cómo se les da acceso?
- **Opciones:**
  1. Usuario y contraseña, con alta hecha por RRHH.
  2. Lo anterior con segundo factor para roles con datos sensibles.
  3. Autoactivación del empleado con verificación de su documento.
- **Acción requerida:** Definir autenticación, expiración de sesión, recuperación y confirmar los valores de bloqueo.

---

### PREG-08: Decisiones que exigen confirmación humana y doble control
- **Hallazgos:** H-003, H-004 · **Severidad máxima:** ALTA
- **Contexto:** RN-024 usa "decisión que afecte derechos del trabajador" sin lista; RN-018 no impide la autoaprobación.
- **Incógnita:** ¿Qué decisiones requieren confirmación y cuándo se exige que apruebe un usuario distinto del solicitante?
- **Opciones:**
  1. Lista mínima: cierre de planilla, vacaciones, faltas, gratificaciones, CTS.
  2. Lista ampliada con exportaciones, importaciones y eliminaciones.
  3. Doble control solo para exportaciones y eliminaciones; autoaprobación permitida para el resto.
- **Acción requerida:** Aprobar la lista y la política de doble control.

---

### PREG-09: Corrección de una planilla cerrada
- **Hallazgos:** H-026 · **Severidad máxima:** ALTA
- **Contexto:** RN-014 impide modificar una planilla cerrada y no hay mecanismo de corrección.
- **Incógnita:** ¿Cómo se corrige un error detectado después del cierre?
- **Opciones:**
  1. Reapertura con aprobación humana y auditoría.
  2. Ajuste en la planilla del período siguiente.
  3. Planilla rectificatoria que reemplaza a la original.
- **Acción requerida:** Elegir el mecanismo y definir la unicidad de planilla por período.

---

### PREG-10: Alcance y formato de los archivos SUNAT
- **Hallazgos:** H-002, H-017, H-027 · **Severidad máxima:** ALTA
- **Contexto:** Solo existe una regla de T-Registro; falta PLAME, la validación previa, las bajas, y PRINCIPIO-010 podría chocar con el layout de SUNAT.
- **Incógnita:** ¿Cómo se fija el layout vigente, qué cubre el MVP y se acepta una excepción a PRINCIPIO-010?
- **Opciones:**
  1. Layout versionado, mantenido por el equipo, con test contra esa versión.
  2. Lo anterior más validación previa del archivo.
  3. Incluir altas y bajas en el MVP o dejar las bajas fuera.
- **Acción requerida:** Decidir y, si aplica, registrar un ADR de excepción para los archivos planos.

---

### PREG-11: Reglas de gratificaciones y CTS
- **Hallazgos:** H-005, H-029 · **Severidad máxima:** ALTA
- **Contexto:** S-02 cubre gratificaciones (julio y diciembre) y CTS (mayo y noviembre); las reglas cubren julio y noviembre, sin monto.
- **Incógnita:** ¿Qué reglas se certifican y cómo se computan los meses completos y las ausencias?
- **Opciones:**
  1. Certificar todas las reglas antes del desarrollo.
  2. Certificar solo los períodos del primer piloto.
  3. Mover S-02 fuera del MVP hasta contar con casos certificados.
- **Acción requerida:** Definir el criterio con contador o abogado laboral y completar las reglas.

---

### PREG-12: Ciclo de vida de las vacaciones
- **Hallazgos:** H-006, H-036 · **Severidad máxima:** MEDIA
- **Contexto:** Faltan vacaciones truncas, acumulación, saldo negativo, cancelación, superposición y períodos de cierre.
- **Incógnita:** ¿Qué reglas gobiernan una solicitud desde el envío hasta su cancelación?
- **Opciones:**
  1. Saldo nunca negativo y sin acumulación.
  2. Acumulación permitida con tope definido por la empresa.
  3. Reglas configurables por empresa, validadas por un abogado laboral.
- **Acción requerida:** Definir las reglas con un abogado laboral.

---

### PREG-13: Cifrado de datos personales y gestión de claves
- **Hallazgos:** H-022 · **Severidad máxima:** CRÍTICA
- **Contexto:** La constitución exige cifrar nombre, documento, teléfono, dirección e ingresos; solo el documento tiene regla.
- **Incógnita:** ¿Cómo se gestionan, rotan y protegen las claves AES-256?
- **Opciones:**
  1. Clave maestra única almacenada fuera de la base de datos.
  2. Clave por empresa derivada de una clave maestra.
  3. Servicio de gestión de claves propio en el VPS de Lima.
- **Acción requerida:** Aprobar el modelo mediante ADR y crear reglas para cada dato protegido.

---

### PREG-14: Tipos de documento y unicidad de empleados
- **Hallazgos:** H-038 · **Severidad máxima:** MEDIA
- **Contexto:** RN-006 solo valida DNI y el documento está cifrado, lo que dificulta buscar duplicados.
- **Incógnita:** ¿Qué tipos de documento se aceptan y un empleado puede repetirse dentro de una empresa o entre empresas?
- **Opciones:**
  1. Unicidad por empresa y tipo de documento, con búsqueda mediante un valor derivado.
  2. Sin control de duplicados.
  3. Detección global entre empresas.
- **Acción requerida:** Definir los tipos de documento y la política; la opción 3 requiere análisis de PRINCIPIO-011.

---

### PREG-15: Archivos de importación con datos personales
- **Hallazgos:** H-032 · **Severidad máxima:** ALTA
- **Contexto:** El Excel cargado contiene datos personales en claro.
- **Incógnita:** ¿Dónde se guarda el archivo, cuánto tiempo y cómo se validan las filas?
- **Opciones:**
  1. Procesar en memoria y descartar el archivo al terminar.
  2. Guardarlo cifrado por un plazo corto y eliminarlo con confirmación.
  3. Importación solo por filas validadas con los mismos criterios del alta manual.
- **Acción requerida:** Aprobar la política y agregar reglas de validación e identificación de duplicados.

---

### PREG-16: Oficial de Datos Personales y contrato de encargado
- **Hallazgos:** H-033 · **Severidad máxima:** ALTA
- **Contexto:** PRINCIPIO-003 exige ODP designado; no hay condición que impida operar sin él ni un contrato entre RH y la empresa cliente.
- **Incógnita:** ¿Cómo se verifica esto antes de cargar datos reales?
- **Opciones:**
  1. Control manual del equipo humano antes de habilitar a cada empresa.
  2. Empresa habilitada en el sistema solo tras registrar la documentación.
- **Acción requerida:** Definir el control con asesoría legal.

---

### PREG-17: Asistencia y su efecto en la planilla
- **Hallazgos:** H-035 · **Severidad máxima:** MEDIA
- **Contexto:** Solo existe la regla de inasistencia injustificada.
- **Incógnita:** ¿Qué se registra y cómo alimenta la planilla?
- **Opciones:**
  1. Solo registro informativo; los descuentos se ingresan a mano.
  2. Registro que propone descuentos, confirmados por un humano.
  3. Mover S-05 fuera de esta versión.
- **Acción requerida:** Elegir la opción y definir las reglas de tardanza y licencia.

---

### PREG-18: Contenido y acceso de la boleta de pago
- **Hallazgos:** H-037 · **Severidad máxima:** MEDIA
- **Contexto:** No se define el contenido mínimo ni el acceso del empleado cesado.
- **Incógnita:** ¿Qué conceptos debe mostrar la boleta y por cuánto tiempo la ve el empleado?
- **Opciones:**
  1. Contenido mínimo definido por un contador, acceso mientras la empresa retenga el documento.
  2. Acceso solo mientras el empleado esté activo.
- **Acción requerida:** Definir con un contador y agregar la regla positiva de consulta propia.

---

### PREG-19: Medición de KPIs de adopción y satisfacción
- **Hallazgos:** H-019 · **Severidad máxima:** MEDIA
- **Contexto:** Los KPIs usan telemetría y encuesta in-app, no incluidas en el alcance; PRINCIPIO-007 limita la analítica externa.
- **Incógnita:** ¿Cómo se miden sin enviar datos a terceros?
- **Opciones:**
  1. Telemetría propia con datos agregados dentro del VPS.
  2. Medición manual durante el piloto.
  3. Retirar esos KPIs de esta versión.
- **Acción requerida:** Elegir y reflejarlo en el alcance.

---

### PREG-20: Excepciones técnicas al idioma del proyecto
- **Hallazgos:** H-052 · **Severidad máxima:** BAJA
- **Contexto:** PRINCIPIO-001 exige español; la constitución usa `timestamp` en sus ejemplos y las reglas usan `layout`, `job` y `PR`.
- **Incógnita:** ¿Qué términos técnicos en inglés se admiten?
- **Opciones:**
  1. Ninguno: usar equivalentes en español.
  2. Una lista cerrada de excepciones registrada en un ADR.
- **Acción requerida:** Aprobar la opción y actualizar la constitución o los documentos.

---

## 4. Puntaje de madurez del Spec Pack

**Puntaje: 2 de 5**

El Spec Pack tiene buena estructura, trazabilidad con el alcance y una constitución sólida, y las reglas de decisión humana están bien orientadas. Pero el núcleo del producto, la planilla, no es implementable, el cifrado no cubre lo que exige la constitución, hay tres contradicciones relevantes en roles, retención y regímenes, y 29 puntos requieren decisión humana antes de empezar.

## 5. Veredicto de preparación para implementación

**NO está listo para entregarse a un agente de IA.**

**Hallazgos que lo bloquean:**
- **Críticos:** H-010, H-021 y H-022.
- **Altos que impiden construir los módulos base:** H-011, H-012, H-013, H-023 y H-025 (roles, acceso y regímenes).
- **Altos que impiden construir los archivos SUNAT y la planilla cerrada:** H-026 y H-027.

**Condiciones para pasar a "CON CONDICIONES":** resolver PREG-01, PREG-02, PREG-03, PREG-04, PREG-07 y PREG-13, y corregir H-024, H-028, H-030 y H-031. Con eso podrían construirse empresas, usuarios, legajo y boletas mientras se resuelven las preguntas de SUNAT, gratificaciones, CTS y vacaciones.
