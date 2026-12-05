# Glosario — Proyecto RH

Términos del dominio laboral, tributario y de protección de datos del Perú usados en `03-reglas-de-negocio.md`. Las definiciones son de uso interno del proyecto; los parámetros legales concretos deben validarlos un contador o un abogado laboral.

| Término | Definición |
| :--- | :--- |
| **Administrador de RRHH** | Rol del usuario que gestiona legajos, planilla, vacaciones y aprobaciones en la empresa cliente. Identificador del rol: `administrador_rrhh`. |
| **Archivo plano** | Archivo de texto con campos en un formato fijo definido por SUNAT, usado para integrar T-Registro y PLAME sin conexión directa por API. |
| **Auditoría de accesos** | Registro (`auditoria_accesos`) del usuario, la fecha y la hora de cada lectura de datos sensibles. |
| **Auditoría de decisiones** | Registro (`auditoria_decisiones`) del `usuario_id`, el `timestamp` y la `justificacion` de cada decisión humana sobre derechos del trabajador. |
| **Boleta de pago** | Documento que detalla para un empleado la remuneración bruta, los descuentos y la remuneración neta de un período. |
| **Certificado médico** | Documento que acredita un descanso médico del empleado. Es un dato sensible de salud. |
| **Confirmación humana** | Aprobación explícita de una persona (human-in-the-loop), registrada con usuario, fecha y justificación, requerida antes de ejecutar decisiones que afecten derechos del trabajador. |
| **Contador** | Rol del usuario que revisa los cálculos de planilla y presenta las obligaciones ante SUNAT. Identificador del rol: `contador`. |
| **CTS** | Compensación por Tiempo de Servicios. Beneficio social que se deposita por semestres; en el régimen general, con fechas límite del 15 de mayo y del 15 de noviembre. |
| **Datos personales** | Información que identifica a una persona, como nombre, DNI, teléfono, dirección e ingresos. Protegidos por la Ley N.° 29733. |
| **Datos sensibles** | Datos personales de mayor riesgo, como biométricos, certificados médicos, salud y discapacidad. Requieren acceso restringido por rol y auditoría de lectura. |
| **DNI** | Documento Nacional de Identidad del Perú, de 8 dígitos numéricos. |
| **Empleado** | Trabajador de la empresa cliente. También es el rol que consulta sus boletas y envía solicitudes en el autoservicio. Identificador del rol: `empleado`. |
| **Empresa cliente** | Organización privada que contrata el sistema y cuenta con su propio espacio de datos, usuarios y roles. |
| **Encargado de tratamiento** | Tercero que trata datos personales por cuenta de la empresa, con un contrato vigente que regula ese tratamiento. |
| **Gratificación** | Pago adicional que reciben los trabajadores del régimen general en julio y en diciembre. |
| **Jefe directo** | Rol del usuario que supervisa a un equipo y participa en el flujo de solicitudes. Identificador del rol: `jefe_directo`. |
| **Legajo** | Expediente digital del empleado con sus datos personales, laborales y documentos. |
| **Ley N.° 29733** | Ley de Protección de Datos Personales del Perú. Su Reglamento es el D.S. 016-2024-JUS. |
| **Multiempresa** | Característica del sistema por la cual cada empresa cliente opera con datos aislados y ninguna consulta cruza datos entre empresas. |
| **Oficial de Datos Personales (ODP)** | Persona designada y registrada ante la autoridad de protección de datos, responsable del cumplimiento del tratamiento de datos. |
| **PLAME** | Planilla Mensual de Pagos. Declaración mensual de la planilla electrónica ante SUNAT. |
| **Planilla** | Cálculo mensual de las remuneraciones, descuentos y aportes de todos los empleados de una empresa. Puede estar en estado `abierta` o `cerrada`. |
| **Régimen general** | Régimen laboral de la actividad privada de aplicación general, con vacaciones de 30 días calendario por año completo de servicios. |
| **Régimen laboral** | Conjunto de reglas legales que determinan los derechos y beneficios de un trabajador, como vacaciones, gratificaciones y CTS. |
| **Régimen MYPE** | Régimen laboral especial para micro y pequeñas empresas, con reglas de beneficios distintas a las del régimen general. |
| **Remuneración bruta** | Monto mensual que corresponde al empleado antes de aplicar descuentos. |
| **Remuneración neta** | Monto que percibe el empleado: remuneración bruta menos el total de descuentos. |
| **Retención documental** | Plazo durante el cual la empresa conserva los documentos laborales; en el sistema, mínimo 5 años. |
| **Saldo de vacaciones** | Días de vacaciones ganados menos los días gozados por un empleado. |
| **SUNAT** | Superintendencia Nacional de Aduanas y de Administración Tributaria. Recibe T-Registro y PLAME. |
| **T-Registro** | Registro de información laboral de empleadores y trabajadores ante SUNAT. |
| **Token JWT** | Credencial firmada que identifica al usuario autenticado y contiene el `empresa_id` con el que se filtran las consultas. |
