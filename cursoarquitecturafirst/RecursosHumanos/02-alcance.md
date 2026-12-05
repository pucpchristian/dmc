# Documento de Alcance: RH

**Fecha:** 05/11/2026  
**Estado:** Borrador pendiente de aprobación humana (ver decisiones pendientes en la sección 3)  
**Documentos relacionados:** `00-constitucion.md`, `01-project-brief.md`

---

## 1. IN-SCOPE (Priorización MoSCoW)

### Must-have (M) — Imprescindibles para el MVP

| ID | Nombre | Descripción | Principios relacionados |
| :--- | :--- | :--- | :--- |
| **M-01** | Empresas, usuarios y roles | Alta de la empresa cliente con sus propios usuarios, roles (RRHH, contador, jefe directo, empleado) e ingreso autenticado, con el contexto de empresa activo en cada operación. | PRINCIPIO-011, PRINCIPIO-004 |
| **M-02** | Legajo digital del empleado | Registro de datos personales (nombre, DNI, teléfono, dirección), datos laborales (fecha de ingreso, cargo, régimen, remuneración) y contrato, con cifrado y acceso por rol. | PRINCIPIO-004, PRINCIPIO-010, PRINCIPIO-001 |
| **M-03** | Cálculo de planilla mensual | Cálculo de la planilla del mes para el régimen cubierto en el MVP, que RRHH revisa y confirma explícitamente antes de cerrarla. | PRINCIPIO-006, PRINCIPIO-009, PRINCIPIO-010 |
| **M-04** | Boletas de pago | Generación de la boleta de pago de cada empleado y consulta por el propio empleado desde su portal de autoservicio. | PRINCIPIO-005, PRINCIPIO-004, PRINCIPIO-010 |
| **M-05** | Archivos planos para SUNAT | Exportación de T-Registro y PLAME en archivo plano con el formato vigente de SUNAT, previa aprobación humana de la exportación. | PRINCIPIO-003, PRINCIPIO-008 |

### Requisitos transversales obligatorios del MVP

No cuentan dentro del máximo de Must porque no son funcionalidades que el usuario invoque: son condiciones que toda funcionalidad debe cumplir para poder entregarse. Cada una es verificable y bloquea el despliegue si falla.

| ID | Requisito | Verificación | Principio |
| :--- | :--- | :--- | :--- |
| **RT-01** | Aislamiento total de datos entre empresas. | Test de integración que verifica 404 al pedir datos de otra empresa. | PRINCIPIO-011 |
| **RT-02** | Cifrado AES-256 en reposo y TLS 1.3 en tránsito; sin datos personales en logs. | Revisión de volcado de base de datos y de logs. | PRINCIPIO-004 |
| **RT-03** | Auditoría de cada lectura de datos sensibles y de cada decisión humana (usuario, fecha, hora y justificación). | Consulta de las tablas de auditoría en pruebas. | PRINCIPIO-004, PRINCIPIO-006 |
| **RT-04** | Accesibilidad WCAG 2.1 AA, incluida la navegación completa por teclado. | Suite axe-core sin errores AA. | PRINCIPIO-005 |
| **RT-05** | Confirmación humana antes de eliminar datos críticos o hacer exportaciones masivas. | Prueba de interfaz del mensaje de confirmación. | PRINCIPIO-008 |
| **RT-06** | Localización peruana: soles, DD/MM/AAAA, America/Lima y formato numérico peruano. | Pruebas de formato en pantallas, boletas y exportaciones. | PRINCIPIO-010 |
| **RT-07** | Pruebas: ≥ 80 % de cobertura en reglas de negocio y ≥ 60 % general, con al menos un test por regla. | Reporte de cobertura en cada PR. | PRINCIPIO-009 |

### Should-have (S) — Altamente valiosos (Post-MVP inicial)

| ID | Nombre | Descripción | Principios relacionados |
| :--- | :--- | :--- | :--- |
| **S-01** | Vacaciones | Saldo de vacaciones por empleado, solicitud desde el autoservicio y aprobación o rechazo por un humano con justificación. | PRINCIPIO-006, PRINCIPIO-009 |
| **S-02** | Gratificaciones y CTS | Cálculo de gratificaciones (julio y diciembre) y de CTS (mayo y noviembre) con confirmación humana. | PRINCIPIO-006, PRINCIPIO-009 |
| **S-03** | Cobertura del régimen MYPE | Reglas de planilla y beneficios del régimen de micro y pequeña empresa (fase 2 de regímenes, ver sección 3). | PRINCIPIO-009 |
| **S-04** | Importación desde Excel | Carga de empleados desde las hojas de Excel que las empresas usan hoy, con vista previa y confirmación antes de guardar. | PRINCIPIO-004, PRINCIPIO-008 |
| **S-05** | Asistencia y licencias | Registro manual de asistencia, tardanzas y licencias, sin marcación biométrica, que alimenta el cierre de planilla. | PRINCIPIO-006, PRINCIPIO-004 |

### Could-have (C) — Deseables (si el tiempo lo permite)

| ID | Nombre | Descripción | Principios relacionados |
| :--- | :--- | :--- | :--- |
| **C-01** | Certificados y descansos médicos | Carga y digitalización de certificados médicos con OCR local en el VPS de Lima, con acceso restringido y auditoría de cada lectura. | PRINCIPIO-004, PRINCIPIO-007 |
| **C-02** | Reportes de planilla por empresa | Resúmenes de costo laboral por periodo para el jefe de RRHH y el contador. | PRINCIPIO-011, PRINCIPIO-010 |
| **C-03** | Alertas internas de vencimientos | Avisos dentro del sistema para fechas de CTS, gratificaciones y vencimiento de contratos. | PRINCIPIO-005 |

---

## 2. OUT-OF-SCOPE (Exclusiones Explícitas)

| # | Funcionalidad excluida | Razón |
| :--- | :--- | :--- |
| 1 | **Cobertura simultánea de todos los regímenes laborales** | Cada régimen exige reglas, pruebas y certificación por contador o abogado laboral (PRINCIPIO-009). Se cubre por fases; el MVP no abarca todos. |
| 2 | **Asistencia con marcación biométrica** | Implica datos sensibles con mayores obligaciones de cifrado, auditoría y registro ante la autoridad. Se evalúa en una versión posterior. |
| 3 | **Liquidación de beneficios sociales y cálculo o ejecución de despidos** | Son decisiones que afectan derechos del trabajador y requieren un análisis legal por caso (PRINCIPIO-006). |
| 4 | **Decisiones automáticas por IA** (denegar vacaciones, marcar faltas, aprobar beneficios) | Prohibido por la constitución sin revisión y confirmación humana registrada (PRINCIPIO-006). |
| 5 | **IA u OCR en la nube con datos de empleados** | Prohibido sin contrato de encargado y anonimización verificable (PRINCIPIO-007). |
| 6 | **Integración directa por API con SUNAT** | La constitución fija la integración por archivo plano (PRINCIPIO-003). |
| 7 | **Pago o dispersión bancaria de remuneraciones** | El sistema calcula y documenta la planilla; no mueve dinero ni se integra con bancos. |
| 8 | **Reclutamiento y selección de personal** | Proceso distinto del que motiva el proyecto (planilla y administración de personal). |
| 9 | **Evaluación de desempeño y capacitación** | Fuera del problema central y de la capacidad del equipo para esta versión. |
| 10 | **Aplicación móvil nativa** | El stack es PWA con React (PRINCIPIO-002); un cambio requeriría un ADR aprobado. |
| 11 | **Contabilidad general y asientos contables** | Es un dominio distinto; RH no reemplaza al sistema contable de la empresa. |
| 12 | **Empresas del sector público** | Decisión del descubrimiento: solo empresas privadas. |

---

## 3. Descripción del MVP (Minimum Viable Product)

Con solo los elementos *Must-have*, el jefe de RRHH de una empresa privada pequeña podrá dar de alta a su empresa y a sus usuarios, registrar el legajo de cada empleado con sus datos protegidos, calcular la planilla mensual del régimen cubierto, revisarla y confirmarla de forma explícita, generar las boletas de pago y exportar los archivos planos de T-Registro y PLAME para presentarlos a SUNAT. El empleado podrá ingresar a su portal y consultar sus boletas desde el celular. Todo esto con aislamiento total entre empresas, cifrado, auditoría de accesos y decisiones, y accesibilidad AA.

**Cobertura propuesta para el MVP:** régimen laboral general de la actividad privada, con planilla mensual y boletas. Las vacaciones, las gratificaciones, la CTS y el régimen MYPE quedan en el *Should-have*.

### Decisiones pendientes de aprobación humana

1. **Orden de cobertura de regímenes.** El brief exige soportar cualquier régimen, pero el MVP no puede cubrirlos todos. Propuesta por fases: (1) régimen general, (2) régimen MYPE, (3) otros regímenes especiales según la demanda. **Riesgo:** como el segmento objetivo son empresas pequeñas, muchas podrían estar en el régimen MYPE. Si el conocido que originó el pedido confirma que sus empresas están en ese régimen, conviene invertir el orden de las fases 1 y 2.
2. **Gratificaciones y CTS fuera del MVP.** Se dejan en *Should-have* para mantener el MVP acotado, aunque son beneficios habituales. Si el piloto debe cubrir un periodo con depósito o pago de esos beneficios, S-02 pasaría a ser Must.
3. **Quién paga y cómo se cobra.** Sigue sin definirse (ver brief); no afecta el alcance funcional del MVP pero sí el modelo de negocio posterior.

---

## 4. Supuestos (Assumptions)

- Las empresas piloto aceptarán migrar sus datos de Excel a un sistema web, con la carga inicial hecha a mano en el MVP.
- El jefe de RRHH es quien opera el sistema y quien decide la compra.
- Los empleados tienen un dispositivo con navegador moderno capaz de ejecutar una PWA.
- La exportación por archivo plano es suficiente para cumplir con SUNAT en las empresas objetivo.
- Habrá un contador o abogado laboral disponible para certificar los casos de prueba de planilla.
- Un único régimen en el MVP (régimen general) permite validar el producto antes de ampliar la cobertura.
- Las empresas aceptarán la confirmación humana obligatoria en las decisiones que afectan al trabajador.
- Se podrá validar el alcance con el conocido que originó el pedido, aunque no existe una empresa real de piloto.

---

## 5. Restricciones (Constraints)

- **Legales:** cumplimiento de la Ley N.° 29733 y del D.S. 016-2024-JUS, de las obligaciones de SUNAT (T-Registro y PLAME por archivo plano) y retención de documentos laborales según cada empresa, con un mínimo de 5 años. El Oficial de Datos Personales debe estar designado y registrado antes de tratar datos reales.
- **Técnicas:**
  * Stack fijo: React 18+ como PWA, Node.js 20+ con Express y PostgreSQL 16+. Cambiarlo requiere un ADR aprobado.
  * VPS en un datacenter de Lima, sin transferencia internacional de datos.
  * AES-256 en reposo y TLS 1.3 en tránsito.
  * WCAG 2.1 AA.
- **De calidad:** cobertura de pruebas ≥ 80 % en reglas de negocio y ≥ 60 % general; los cálculos deben coincidir con casos certificados.
- **De IA:** ninguna decisión que afecte derechos del trabajador se toma sin confirmación humana registrada; ningún dato de empleados se envía a servicios externos sin contrato y anonimización.
- **De idioma y localización:** español latinoamericano neutro; soles (S/ 1,250.50), fechas DD/MM/AAAA y zona horaria America/Lima.
- **De proyecto:** ejercicio académico del Diploma en AI-First Software Architecture, con tiempo y equipo limitados y **sin empresa real de validación**; durante el desarrollo se usan solo datos ficticios.

---

## 6. Dependencias (Dependencies)

- **Formatos de archivo plano vigentes de SUNAT** para T-Registro y PLAME, que pueden cambiar y deben mantenerse actualizados.
- **VPS en un datacenter de Lima, Perú**, para alojar la aplicación y la base de datos PostgreSQL.
- **Contador colegiado o abogado laboral** que certifique los casos de prueba de planilla, vacaciones, gratificaciones y CTS.
- **Oficial de Datos Personales** designado y registrado ante la autoridad.
- **Empresa o contacto de validación:** el conocido que originó el pedido, para validar supuestos y regímenes.
- **OCR local (por ejemplo, Tesseract en el VPS de Lima)**, solo si se construye C-01.
