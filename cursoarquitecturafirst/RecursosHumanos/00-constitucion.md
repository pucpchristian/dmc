# 00 — Constitución del Proyecto RH

> Este es el primer archivo que cualquier agente de IA (o humano) debe leer
> antes de trabajar en el proyecto. Sus principios son **no negociables**.
> Cualquier violación debe bloquear el merge, el despliegue o la acción del agente.
> Cada principio incluye un ejemplo de cumplimiento y uno de violación,
> verificables por revisor humano o test automatizado.

---

## PRINCIPIO-001: Idioma único del proyecto
Todo el código fuente (variables, funciones, clases, tablas de BD, commits),
comentarios, documentación técnica y de usuario, y mensajes de la interfaz
deben redactarse estrictamente en **español latinoamericano neutro**.
**Ejemplo de cumplimiento:** la entidad `Empleado` con campos `nombre_completo`,
`fecha_ingreso` y `numero_documento`; su test unitario `empleado.test.js`
describe en español: `"debe calcular la antigüedad del empleado"`.
**Ejemplo de violación:** una clase `Employee` con método
`calculateSeniority()` y un comentario `// returns years of service`
dentro del código base.

## PRINCIPIO-002: Stack tecnológico inamovible
El stack queda fijado en **React 18+ como PWA (frontend)**, **Node.js 20+ con
Express (backend)** y **PostgreSQL 16+ (base de datos)**. Ningún agente de IA
ni humano puede sustituirlo, actualizarlo de versión mayor ni introducir
librerías o frameworks fuera de él sin **aprobación explícita y documentada
del equipo humano titular** (registrada como ADR en Markdown).
**Ejemplo de cumplimiento:** un PR que crea el módulo de vacaciones usando
Express sobre Node.js 20 y consultas SQL nativas sobre PostgreSQL 16, con su
ADR `docs/adr/0007-modulo-vacaciones.md` aprobado.
**Ejemplo de violación:** un PR que reemplaza Express por Fastify, introduce
MongoDB o cambia el frontend a Flutter, sin ADR de aprobación registrado.

## PRINCIPIO-003: Cumplimiento normativo peruano
Todo tratamiento de datos debe alinearse con la **Ley N.° 29733** y su
Reglamento **D.S. 016-2024-JUS**, con las obligaciones de **SUNAT**
(T-Registro y PLAME, integración por **archivo plano**) y con el despliegue
del sistema en un **servidor VPS alojado en un datacenter de Lima, Perú**
(sin transferencia internacional de datos). La retención de documentos
laborales se ajusta al plazo que defina cada empresa cliente (mínimo 5 años
según criterio de la Corte Suprema). El **Oficial de Datos Personales (ODP)**
es **obligatorio** y debe estar designado y registrado ante la autoridad.
**Ejemplo de cumplimiento:** el módulo de planilla exporta el archivo plano
PLAME con el formato vigente de SUNAT, el sistema está desplegado en un VPS
de un datacenter de Lima, existe acta de designación del ODP y la política
de retención está configurada por empresa con un mínimo de 5 años.
**Ejemplo de violación:** generar el archivo PLAME con un layout desactualizado,
migrar el VPS a una región de AWS fuera de Perú, o no tener ODP designado
pese a tratar datos biométricos y de salud.

## PRINCIPIO-004: Seguridad y cifrado de datos
Todos los **datos personales** (nombre, DNI, teléfono, dirección, ingresos)
y los **datos sensibles** (biométricos para asistencia opcional, certificados
médicos, salud, discapacidad) se cifran **en reposo con AES-256** y se
transmiten **en tránsito con TLS 1.3**. Los datos sensibles, además, tienen
acceso restringido por rol y registro de auditoría de cada lectura.
**Ejemplo de cumplimiento:** la columna `numero_documento` se almacena como
`bytea` cifrado con AES-256; la huella del empleado se guarda cifrada; todas
las peticiones viajan por HTTPS con TLS 1.3; cada lectura de un certificado
médico queda registrada en `auditoria_accesos` con usuario, fecha y hora.
**Ejemplo de violación:** un dump de PostgreSQL que muestra el DNI en texto
plano, una plantilla biométrica almacenada sin cifrar, o un log de aplicación
que imprime el número de teléfono del empleado.

## PRINCIPIO-005: Accesibilidad universal WCAG 2.1 AA
Toda interfaz —tanto de autoservicio del empleado como de **back-office de
RRHH**— cumple como mínimo **WCAG 2.1 nivel AA**, con ratio de contraste de
texto ≥ **4.5:1**, navegación completa por teclado y texto alternativo en
imágenes interactivas.
**Ejemplo de cumplimiento:** el botón "Solicitar vacaciones" tiene contraste
calculado de 5.1:1, es alcanzable con `Tab`, muestra foco visible y su ícono
tiene `alt="Solicitar vacaciones"`; la suite de accesibilidad (axe-core) pasa
sin errores AA en el módulo de autoservicio.
**Ejemplo de violación:** un botón crítico con contraste 2.8:1, un formulario
que solo se puede enviar con mouse, o un ícono sin texto alternativo en la
pantalla de aprobación de planilla.

## PRINCIPIO-006: La IA no decide sobre derechos del trabajador
Queda **prohibido** que cualquier agente de IA tome decisiones automatizadas
que afecten derechos del trabajador (denegar vacaciones, marcar faltas
disciplinarias, calcular despidos, aprobar o rechazar beneficios). Toda
decisión de ese tipo requiere **revisión y confirmación humana explícita**
(human-in-the-loop) registrada con usuario, fecha y justificación.
**Ejemplo de cumplimiento:** el agente propone "rechazar solicitud de
vacaciones por superposición con período de cierre contable", pero el sistema
exige que un humano (jefe de RRHH) apruebe o rechace; la decisión final queda
en `auditoria_decisiones` con `usuario_id`, `timestamp` y `justificacion`.
**Ejemplo de violación:** un job automático que marca como "inasistencia
injustificada" a un empleado sin intervención humana, o un agente que
calcula y ejecuta un despido sin aprobación registrada.

## PRINCIPIO-007: Prohibición de enviar datos de empleados a terceros
Queda **prohibido** enviar datos personales o sensibles de empleados a
servicios de IA de terceros (APIs de LLM, OCR en la nube, analítica externa)
salvo que exista **contrato de encargado de tratamiento** vigente y
anonimización previa verificable.
**Ejemplo de cumplimiento:** el módulo de digitalización de certificados
médicos usa un OCR local (Tesseract en el VPS de Lima) y, si se requiere un
servicio externo, antes anonimiza el nombre, DNI y dirección, y existe el
contrato firmado archivado en `docs/legal/`.
**Ejemplo de violación:** enviar el legajo completo de un empleado a una API
pública de LLM para "resumir su historial" sin contrato ni anonimización, o
usar un servicio de OCR en la nube sin evaluar transferencia de datos
sensibles.

## PRINCIPIO-008: Prohibición de acciones destructivas o estructurales por IA
Ningún agente de IA puede, bajo ninguna circunstancia:
1. Modificar el stack tecnológico (ver PRINCIPIO-002).
2. Eliminar datos críticos sin mensaje de confirmación humana.
3. Ejecutar exportaciones masivas de datos sin aprobación humana.
Ante cualquier inconsistencia detectada, el agente **se detiene y genera una
alerta** solicitando intervención humana obligatoria.
**Ejemplo de cumplimiento:** el agente detecta una fila de planilla con
monto negativo, detiene el proceso, abre un ticket con el `id` del registro
y espera confirmación humana; el `DELETE` de un legajo muestra el modal
"¿Confirma eliminar el legajo de [empleado]? Esta acción quedará auditada".
**Ejemplo de violación:** un script del agente que ejecuta
`DELETE FROM planillas WHERE anio < 2020` sin confirmación, o que exporta la
tabla completa de empleados a un CSV sin aprobación registrada.

## PRINCIPIO-009: Calidad y cobertura de pruebas automatizadas
Todo cambio en la lógica del sistema debe mantener:
- **≥ 80 % de cobertura** en reglas de negocio.
- **≥ 60 % de cobertura** general del proyecto.
- **Al menos un test unitario por cada regla** documentada en
  `03-reglas-de-negocio.md`.
Los cálculos de planilla, vacaciones, gratificaciones, CTS y beneficios se
validan contra **casos de prueba legales peruanos certificados** por contador
o abogado laboral.
**Ejemplo de cumplimiento:** un PR que agrega la regla RN-014 (cálculo de
gratificación de julio) incluye `regla-014.test.js` con 5 casos validados
por un contador colegiado, y el reporte de cobertura del módulo de negocio
queda en 85 % (general 68 %).
**Ejemplo de violación:** mergear código que introduce la regla RN-014 sin
test, o que reduce la cobertura del módulo de negocio a 72 %, o cuyos casos
de planilla no coinciden con los certificados por el contador.

## PRINCIPIO-010: Localización peruana estandarizada
Todos los montos monetarios, fechas y números se formatean con convenciones
peruanas: moneda en **Soles (PEN / S/)**, fechas en **DD/MM/AAAA**, zona
horaria **America/Lima (UTC-5)**, punto (`.`) como separador decimal y coma
(`,`) como separador de miles.
**Ejemplo de cumplimiento:** la boleta muestra `Sueldo bruto: S/ 1,250.50`
y `Fecha de pago: 15/04/2026`; el backend serializa los montos como
`numeric(12,2)` y el frontend los formatea con
`Intl.NumberFormat('es-PE', { style: 'currency', currency: 'PEN' })`.
**Ejemplo de violación:** mostrar `$1250.50`, `04/15/2026` o `1250.5` sin
separador de miles en cualquier pantalla, reporte o exportación.

## PRINCIPIO-011: Multiempresa con aislamiento de datos
El sistema es **multiempresa**: cada empresa cliente tiene su propio espacio
de datos, usuarios y roles. Ninguna consulta, reporte ni agente puede
**cruzar datos entre empresas**. Toda operación se ejecuta con el contexto de
empresa activo y se audita.
**Ejemplo de cumplimiento:** el endpoint `GET /api/v1/empleados` filtra
siempre por `empresa_id` extraído del JWT; un test de integración verifica
que el usuario de la Empresa A recibe 404 al solicitar el empleado
`id=500` que pertenece a la Empresa B; el reporte de planilla de la Empresa A
solo contiene trabajadores de la Empresa A.
**Ejemplo de violación:** un endpoint que devuelve empleados de todas las
empresas sin filtrar por `empresa_id`, o un reporte que mezcla montos de
planilla de dos empresas clientes.

## PRINCIPIO-012: Documentación en Markdown estructurado
Toda documentación del proyecto (SDD, ADRs, reglas de negocio, APIs, manuales)
se redacta en **Markdown estructurado**, versionada en el repositorio, con
**ADRs** para cada decisión de arquitectura (fecha, contexto, decisión,
consecuencias) y **OpenAPI** para las APIs.
**Ejemplo de cumplimiento:** la elección del stack está registrada en
`docs/adr/0001-stack-tecnologico.md` con fecha, contexto y consecuencias; la
API está descrita en `docs/openapi/rh-api.yaml` validada por un linter
OpenAPI; las reglas de negocio están en `03-reglas-de-negocio.md` con
identificadores RN-001, RN-002, etc.
**Ejemplo de violación:** decisiones de arquitectura comunicadas solo por
chat o correo; endpoints documentados únicamente en Postman sin archivo
OpenAPI versionado; reglas de negocio en un Google Docs externo al repo.