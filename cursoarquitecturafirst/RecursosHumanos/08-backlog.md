# Backlog de Desarrollo — Proyecto RH

**Fecha:** 08/11/2026  
**Estado:** Borrador pendiente de aprobación humana  
**Documentos relacionados:** `00-constitucion.md`, `02-alcance.md`, `03-reglas-de-negocio.md`, `05-preguntas-abiertas.md`, `06-user-stories.md`, `07-architecture.md`

---

## Resumen

### Total de tareas
**61 tareas** (29 LISTAS y 32 BLOQUEADAS).

### Desglose por prioridad

| Prioridad | Tareas |
| :--- | :--- |
| Must | 53 |
| Should | 8 |
| Could | 0 |

### Desglose por estado

| Estado | Tareas |
| :--- | :--- |
| LISTA | 29 |
| BLOQUEADA (por pregunta abierta, por ADR pendiente o por ambos) | 32 |

### Desglose por componente

| Componente | Total | LISTAS | BLOQUEADAS |
| :--- | :--- | :--- | :--- |
| C-09 Infraestructura de despliegue | 7 | 4 | 3 |
| C-08 Base de datos PostgreSQL | 8 | 5 | 3 |
| C-02 Núcleo de acceso y contexto de empresa | 9 | 7 | 2 |
| C-07 Servicio de cifrado y claves | 3 | 2 | 1 |
| C-06 Servicio de auditoría y decisiones humanas | 1 | 1 | 0 |
| C-03 Módulo de legajo | 8 | 4 | 4 |
| C-04 Módulo de planilla y beneficios | 13 | 4 | 9 |
| C-05 Módulo de archivos SUNAT | 5 | 2 | 3 |
| C-01 PWA del cliente | 7 | 0 | 7 |

### Desglose por tamaño

| Tamaño | Tareas |
| :--- | :--- |
| S (menos de 30 min) | 11 |
| M (30 min a 1 h) | 39 |
| L (1 a 2 h) | 11 |

### Desglose por categoría

| Categoría | Tareas |
| :--- | :--- |
| Setup | 11 |
| Features | 25 |
| Integración | 6 |
| Seguridad | 10 |
| Testing | 6 |
| Documentación | 3 |

### Ruta crítica
Secuencia más larga hasta completar las tareas Must en estado LISTA (8 tareas, entre 5 y 10 horas de trabajo secuencial):

**T-001 → T-008 → T-016 → T-017 → T-018 → T-028 → T-037 → T-049**

Otras dos ramas con la misma longitud: T-001 → T-008 → T-016 → T-017 → T-018 → T-030 → T-032 → T-024 (aislamiento entre empresas) y T-001 → T-008 → T-016 → T-017 → T-018 → T-030 → T-050 → T-054 (documentos).

### Supuestos y precondiciones

1. **Aprobación humana de ADR-0002 (monolito modular).** No depende de ninguna pregunta abierta, pero las tareas LISTAS asumen esa estructura. Sin esa aprobación, ninguna tarea debería empezar.
2. **Herramientas de plataforma.** Se asume que el controlador `pg` de PostgreSQL, el ejecutor `node:test` y el módulo `node:crypto` forman parte de la plataforma. Se confirman en ADR-0010 (T-002); las demás herramientas de desarrollo del cliente quedan bloqueadas hasta aprobarlo.
3. **Formato de fechas de la API.** Se usa `DD/MM/AAAA` (lectura literal de PRINCIPIO-010) mientras no se resuelva N-02.
4. **Ingresos cifrados (N-01).** Toda tarea que guarde o serialice montos de remuneración queda BLOQUEADA por ADR-0007. Esto cambia el estado de dos historias respecto de `06-user-stories.md`: **HU-008** (remuneración mensual) y **HU-015** (consulta de boletas) pasan de LISTA a bloqueadas en la práctica. HU-005 sigue LISTA porque no incluye remuneración.
5. **Tareas no generadas:** funcionalidades Could del alcance, elementos del Out-of-scope, políticas de seguridad a nivel de fila de PostgreSQL (ADR-0003, hasta su aprobación) y las pantallas de las historias Should (se generarán cuando se desbloqueen).
6. **Orden del documento.** Las tareas se agrupan por componente, de abajo hacia arriba en la arquitectura; dentro de cada componente van primero las Must y luego las Should. Algunas dependencias apuntan a tareas con número mayor; el orden de ejecución válido está en la verificación final.
7. **Datos de prueba.** Todas las pruebas usan datos ficticios (empresas, empleados, DNI y montos).

---

## C-09 Infraestructura de despliegue

### T-001: [Setup] Crear la estructura del repositorio
- **HU relacionada:** Infraestructura
- **Componente:** C-09 Infraestructura de despliegue
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** Ninguna
- **Reglas de negocio:** Ninguna
- **Estado:** LISTA (precondición: aprobar ADR-0002)

**Descripción:** Crear el repositorio con las carpetas `api/` (Node.js 20 con Express), `cliente/` (React), `docs/` (con `adr/` y `openapi/`) y `scripts/`. Dentro de `api/src/modulos/` crear las carpetas `acceso`, `legajo`, `planilla`, `sunat`, `auditoria` y `cifrado`, cada una con una subcarpeta `reglas/`. Agregar `.gitignore`, `.nvmrc` con Node 20 y un `README.md` en español con las instrucciones de arranque.

**Criterio de completitud:** `api/package.json` declara `engines.node` mayor o igual a 20, `.nvmrc` indica 20, el árbol de carpetas coincide con la descripción y ningún archivo propio del proyecto tiene nombre en inglés.

---

### T-002: [Documentación] Redactar ADR-0010 de herramientas de desarrollo
- **HU relacionada:** Infraestructura
- **Componente:** C-09 Infraestructura de despliegue
- **Prioridad:** Must
- **Tamaño:** S
- **Dependencias:** Ninguna
- **Reglas de negocio:** Ninguna
- **Estado:** LISTA

**Descripción:** Crear `docs/adr/0010-herramientas-de-desarrollo.md` con fecha 08/11/2026 y estado PROPUESTA. Debe proponer el empaquetador y el ejecutor de pruebas del cliente, el linter, la plataforma de integración continua, la herramienta de accesibilidad nombrada en la constitución (axe-core) y la confirmación del controlador `pg` como parte del stack. No instalar nada.

**Criterio de completitud:** el archivo existe y contiene fecha, estado PROPUESTA, contexto, decisión, alternativas y consecuencias.

---

### T-003: [Documentación] Registrar ADR-0001 a ADR-0009
- **HU relacionada:** Infraestructura
- **Componente:** C-09 Infraestructura de despliegue
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-001
- **Reglas de negocio:** Ninguna
- **Estado:** LISTA

**Descripción:** Crear los archivos `docs/adr/0001-*.md` a `docs/adr/0009-*.md` copiando de `07-architecture.md` la fecha, el estado, el contexto, la decisión, las alternativas y las consecuencias de cada ADR. Crear `docs/adr/README.md` con el índice y el estado de cada uno. Mantener el estado PROPUESTA, salvo ADR-0001 que es APROBADA.

**Criterio de completitud:** existen 10 archivos (9 ADR y el índice) y cada ADR contiene las seis secciones.

---

### T-004: [Setup] Configurar pruebas y verificación de cobertura del API
- **HU relacionada:** Infraestructura
- **Componente:** C-09 Infraestructura de despliegue
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-001
- **Reglas de negocio:** RN-039
- **Estado:** LISTA

**Descripción:** Configurar `npm test` en `api/` con el ejecutor `node:test` integrado y crear `api/scripts/verificar-cobertura.js`. El script lee el informe de cobertura y termina con código distinto de 0 si la cobertura de `api/src/modulos/*/reglas/` es menor a 80 % o la general es menor a 60 %. Aceptar los parámetros `--minimo-reglas` y `--minimo-general` y agregar `api/pruebas/ejemplo.test.js`.

**Criterio de completitud:** `npm test` termina con código 0 y `node scripts/verificar-cobertura.js --minimo-general 100` termina con código distinto de 0 sobre el test de ejemplo.

---

### T-005: [Seguridad] Crear el script de respaldo cifrado
- **HU relacionada:** Infraestructura
- **Componente:** C-09 Infraestructura de despliegue
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-001
- **Reglas de negocio:** RN-005
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0009)

**Descripción:** Interfaz: `scripts/respaldo.sh` copia la base, cifra el archivo con AES-256 y lo guarda en una ruta dentro del Perú, respetando la retención por empresa (mínimo 5 años). El proveedor y el almacenamiento dependen de ADR-0009; no ejecutar hasta su aprobación.

**Criterio de completitud:** al ejecutarlo en un entorno de prueba, el archivo resultante no contiene el texto de los datos ficticios (por ejemplo `71234567`) y se puede restaurar.

---

### T-006: [Seguridad] Configurar TLS 1.3 en el servidor
- **HU relacionada:** Infraestructura
- **Componente:** C-09 Infraestructura de despliegue
- **Prioridad:** Must
- **Tamaño:** S
- **Dependencias:** T-016
- **Reglas de negocio:** RN-022
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0009)

**Descripción:** En `api/src/servidor.js`, configurar el módulo nativo `https` con versión mínima TLS 1.3, leyendo el certificado y la clave desde las variables de entorno `RH_RUTA_CERTIFICADO` y `RH_RUTA_CLAVE`. Depende de que ADR-0009 confirme que el servidor termina TLS (y no un proxy inverso).

**Criterio de completitud:** una conexión con TLS 1.2 es rechazada y una con TLS 1.3 es aceptada.

---

### T-007: [Testing] Configurar integración continua con cobertura y accesibilidad
- **HU relacionada:** Infraestructura
- **Componente:** C-09 Infraestructura de despliegue
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-004, T-061
- **Reglas de negocio:** RN-038, RN-039
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0010)

**Descripción:** Crear el archivo de flujo de integración en la plataforma que apruebe ADR-0010. Debe ejecutar `npm test`, la verificación de cobertura y las pruebas de accesibilidad en cada solicitud de integración, e impedir el merge si alguna falla.

**Criterio de completitud:** una rama con cobertura de reglas de 72 % queda con estado "fallido" y no puede integrarse; con 85 % queda "exitoso".

---

## C-08 Base de datos PostgreSQL

### T-008: [Setup] Módulo de conexión con TLS y ejecutor de migraciones
- **HU relacionada:** Infraestructura
- **Componente:** C-08 Base de datos PostgreSQL
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-001
- **Reglas de negocio:** RN-022
- **Estado:** LISTA

**Descripción:** Crear `api/src/base_datos/conexion.js` con el controlador `pg`, que exija conexión TLS, y `api/src/base_datos/migrar.js`, que ejecute en orden y dentro de una transacción los archivos `api/migraciones/NNNN_nombre.sql` no aplicados y los registre en la tabla `migraciones_aplicadas`. Cada migración tiene su archivo de reversión `NNNN_nombre.reversion.sql`; ninguna elimina datos sin confirmación humana.

**Criterio de completitud:** ejecutar `node src/base_datos/migrar.js` dos veces seguidas aplica las migraciones la primera vez y ninguna la segunda; una conexión sin TLS es rechazada.

---

### T-009: [Setup] Migración de empresa y régimen laboral
- **HU relacionada:** HU-004, HU-007
- **Componente:** C-08 Base de datos PostgreSQL
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-008
- **Reglas de negocio:** RN-005
- **Estado:** LISTA

**Descripción:** Crear `api/migraciones/0001_empresa_y_regimen.sql` con `empresa` (`razon_social`, `ruc` char(11) único, `plazo_retencion_anios` con `check (plazo_retencion_anios >= 5)`, `creado_en` timestamptz) y `regimen_laboral` (`codigo` único, `nombre`, `reglas_certificadas` boolean por defecto falso). Insertar los regímenes `regimen_general` y `mype` con `reglas_certificadas = false`. Incluir su reversión.

**Criterio de completitud:** insertar una empresa con `plazo_retencion_anios = 3` falla y con `5` funciona; `regimen_laboral` tiene 2 filas.

---

### T-010: [Setup] Migración de empleado (sin remuneración)
- **HU relacionada:** HU-005, HU-006, HU-007
- **Componente:** C-08 Base de datos PostgreSQL
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-009
- **Reglas de negocio:** RN-006, RN-007, RN-008
- **Estado:** LISTA

**Descripción:** Crear `api/migraciones/0002_empleado.sql` con `empleado`: `empresa_id`, `tipo_documento`, `numero_documento`, `nombre_completo`, `telefono` y `direccion` (los cuatro de tipo `bytea`), `fecha_ingreso` date, `regimen_id` obligatorio y `activo`, más `unique (empresa_id, id)` y claves foráneas a `empresa` y `regimen_laboral`. No incluir `remuneracion_mensual` (T-033) ni `numero_documento_indice` (PREG-14).

**Criterio de completitud:** un `INSERT` sin `regimen_id` falla y los cuatro campos de datos personales son de tipo `bytea` según `information_schema.columns`.

---

### T-011: [Setup] Migración de planilla
- **HU relacionada:** HU-011, HU-013
- **Componente:** C-08 Base de datos PostgreSQL
- **Prioridad:** Must
- **Tamaño:** S
- **Dependencias:** T-009
- **Reglas de negocio:** RN-014
- **Estado:** LISTA

**Descripción:** Crear `api/migraciones/0003_planilla.sql` con `planilla`: `empresa_id`, `periodo` char(7) con formato `MM/AAAA`, `estado` (`abierta` o `cerrada`, por defecto `abierta`), `cerrada_en`, `cerrada_por` y `unique (empresa_id, id)`. No agregar unicidad por período hasta resolver PREG-09.

**Criterio de completitud:** insertar `estado = 'otro'` falla; `periodo = '10/2026'` funciona y `'2026-10'` falla.

---

### T-012: [Setup] Migración de detalle de planilla y boleta
- **HU relacionada:** HU-010, HU-014, HU-015
- **Componente:** C-08 Base de datos PostgreSQL
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-010, T-011
- **Reglas de negocio:** RN-011, RN-015
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0007)

**Descripción:** Interfaz: crear `api/migraciones/0004_planilla_detalle_boleta.sql` con `planilla_detalle` (remuneración bruta, descuentos y neta) y `boleta` (`planilla_detalle_id` único). El tipo de las columnas de montos depende de ADR-0007 (cifrado de ingresos, N-01). No ejecutar hasta su aprobación.

**Criterio de completitud:** con el ADR aprobado, una segunda boleta para el mismo `planilla_detalle_id` falla y los montos no aparecen en texto plano.

---

### T-013: [Setup] Migración de tablas de auditoría
- **HU relacionada:** Infraestructura
- **Componente:** C-08 Base de datos PostgreSQL
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-009
- **Reglas de negocio:** RN-020, RN-024
- **Estado:** LISTA

**Descripción:** Crear `api/migraciones/0005_auditoria.sql` con `auditoria_accesos` (`empresa_id`, `usuario_id`, `recurso_tipo`, `recurso_id`, `leido_en`) y `auditoria_decisiones` (`empresa_id`, `usuario_id`, `timestamp`, `justificacion` con restricción de no vacío, `tipo_decision`, `recurso_tipo`, `recurso_id`, `resultado`).

**Criterio de completitud:** insertar una decisión con `justificacion = ''` falla y con `'Planilla revisada y conforme'` funciona.

---

### T-014: [Seguridad] Permisos de solo inserción en las auditorías
- **HU relacionada:** Infraestructura
- **Componente:** C-08 Base de datos PostgreSQL
- **Prioridad:** Must
- **Tamaño:** S
- **Dependencias:** T-013
- **Reglas de negocio:** RN-024
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0006)

**Descripción:** Crear `api/migraciones/0006_auditoria_permisos.sql` que quite `UPDATE` y `DELETE` sobre `auditoria_accesos` y `auditoria_decisiones` al usuario de base de datos de la aplicación. Depende de ADR-0006.

**Criterio de completitud:** con ese usuario, un `UPDATE` sobre `auditoria_decisiones` falla por permisos y un `INSERT` funciona.

---

### T-015: [Setup] Migración de usuario y roles
- **HU relacionada:** HU-001, HU-002
- **Componente:** C-08 Base de datos PostgreSQL
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-009
- **Reglas de negocio:** RN-001, RN-004
- **Estado:** BLOQUEADA por PREG-04, PREG-07

**Descripción:** Interfaz: crear las tablas `usuario` (`empresa_id`, `nombre_usuario`, `credencial_hash`, `intentos_fallidos`, `bloqueado_hasta`, `activo`) y `usuario_rol`. El modelo de roles (uno o varios), el vínculo con `empleado` y los campos de credenciales dependen de PREG-04 y PREG-07.

**Criterio de completitud:** con las decisiones tomadas, asignar un segundo rol a un usuario falla mientras rija RN-001.

---

## C-02 Núcleo de acceso y contexto de empresa

### T-016: [Setup] Esqueleto del servidor Express
- **HU relacionada:** Infraestructura
- **Componente:** C-02 Núcleo de acceso y contexto de empresa
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-001, T-008
- **Reglas de negocio:** RN-021
- **Estado:** LISTA

**Descripción:** Crear `api/src/servidor.js` con Express, la ruta `GET /api/v1/salud`, un manejador de errores que responda `{"codigo", "mensaje", "detalles"}` y un registro de peticiones que escriba solo método, ruta, código de estado y duración. El registro nunca incluye cuerpos ni parámetros con datos personales.

**Criterio de completitud:** `GET /api/v1/salud` responde `200`, y una petición con cuerpo `{"telefono": "987654321"}` no deja ese valor en la salida del registro (verificado por un test).

---

### T-017: [Seguridad] Contexto de empresa por petición
- **HU relacionada:** HU-003
- **Componente:** C-02 Núcleo de acceso y contexto de empresa
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-016
- **Reglas de negocio:** RN-002
- **Estado:** LISTA

**Descripción:** Crear `api/src/modulos/acceso/contextoEmpresa.js`, un middleware que lee `usuario_id`, `empresa_id` y `roles` de `req.sesion` (que llenará el módulo de autenticación) y los expone en `req.contexto`. Ignora cualquier `empresa_id` recibido en el cuerpo, la ruta o la consulta; si no hay `req.sesion` responde `401`.

**Criterio de completitud:** con `req.sesion.empresa_id = 1` y una petición con `?empresa_id=2`, `req.contexto.empresa_id` vale `1`; sin sesión responde `401`.

---

### T-018: [Seguridad] Capa de datos con filtro obligatorio por empresa y respuesta 404
- **HU relacionada:** HU-003
- **Componente:** C-02 Núcleo de acceso y contexto de empresa
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-017, T-008
- **Reglas de negocio:** RN-002, RN-003
- **Estado:** LISTA

**Descripción:** Crear `api/src/base_datos/consultasPorEmpresa.js` con `buscarPorId`, `listar` e `insertar`, que exigen `empresa_id` y agregan `WHERE empresa_id = $1` en toda consulta, y un manejador `noEncontrado` que responde `404` cuando el recurso no existe o es de otra empresa. Una función invocada sin `empresa_id` lanza un error.

**Criterio de completitud:** un test donde `buscarPorId` de la empresa 1 sobre un registro de la empresa 2 produce `404`, y la invocación sin `empresa_id` lanza un error.

---

### T-019: [Seguridad] Middleware de autorización por rol
- **HU relacionada:** HU-011, HU-015
- **Componente:** C-02 Núcleo de acceso y contexto de empresa
- **Prioridad:** Must
- **Tamaño:** S
- **Dependencias:** T-017
- **Reglas de negocio:** RN-012, RN-016
- **Estado:** LISTA

**Descripción:** Crear `api/src/modulos/acceso/requiereRol.js` con `requiereRol(...rolesPermitidos)`, que responde `403` si ningún rol de `req.contexto.roles` está permitido. La matriz de permisos por rol queda pendiente de PREG-04; este middleware solo compara nombres de rol.

**Criterio de completitud:** con roles `['empleado']` y permitido `['administrador_rrhh']` responde `403`; con `['administrador_rrhh']` continúa.

---

### T-020: [Features] Regla de retención mínima de 5 años
- **HU relacionada:** HU-004
- **Componente:** C-02 Núcleo de acceso y contexto de empresa
- **Prioridad:** Must
- **Tamaño:** S
- **Dependencias:** T-009, T-018
- **Reglas de negocio:** RN-005
- **Estado:** LISTA

**Descripción:** Crear `api/src/modulos/acceso/reglas/retencion.js` con `validarPlazoRetencion(anios)`, que rechaza valores menores a 5, y `configurarRetencion(empresa_id, anios)`, que lo guarda en `empresa`. No crear ruta HTTP: no está definida en `07-architecture.md` (H-018).

**Criterio de completitud:** un test acepta `5` y `7`, rechaza `3`, y comprueba que configurar la empresa 1 no cambia el plazo de la empresa 2.

---

### T-021: [Features] Autenticación con bloqueo por intentos fallidos (E-01)
- **HU relacionada:** HU-002
- **Componente:** C-02 Núcleo de acceso y contexto de empresa
- **Prioridad:** Must
- **Tamaño:** L
- **Dependencias:** T-015, T-016
- **Reglas de negocio:** RN-004
- **Estado:** BLOQUEADA por PREG-07, ADR pendiente (ADR-0005)

**Descripción:** Interfaz: `POST /api/v1/autenticacion/ingresar` según E-01, con bloqueo tras 3 intentos fallidos durante 15 minutos (valores de diseño). El mecanismo de ingreso, la duración del token y las librerías de token y de hash requieren decisiones pendientes.

**Criterio de completitud:** con las decisiones tomadas, tres intentos fallidos a las `10:00:00` hacen que un cuarto intento a las `10:01:00` reciba `423` y que a las `10:15:01` se acepte con credenciales correctas.

---

### T-022: [Features] Alta de usuarios con un rol (E-02)
- **HU relacionada:** HU-001
- **Componente:** C-02 Núcleo de acceso y contexto de empresa
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-015, T-019, T-018
- **Reglas de negocio:** RN-001, RN-002
- **Estado:** BLOQUEADA por PREG-04

**Descripción:** Interfaz: `POST /api/v1/usuarios` según E-02, solo para `administrador_rrhh`, que crea el usuario en la empresa del contexto con el rol indicado. El número de roles por usuario y su vínculo con el legajo dependen de PREG-04.

**Criterio de completitud:** con la decisión tomada, crear un usuario sin rol responde `422`, con rol `empleado` responde `201`, y el usuario no es visible desde otra empresa.

---

### T-023: [Documentación] Contratos OpenAPI de los endpoints listos
- **HU relacionada:** Infraestructura
- **Componente:** C-02 Núcleo de acceso y contexto de empresa
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-001
- **Reglas de negocio:** Ninguna
- **Estado:** LISTA

**Descripción:** Crear `docs/openapi/rh-api.yaml` (OpenAPI 3) con los contratos E-03, E-04 y E-07 de `07-architecture.md`: rutas, esquemas, códigos de estado y ejemplos con datos ficticios. Los demás endpoints se agregan cuando se desbloqueen.

**Criterio de completitud:** el archivo es YAML válido, declara OpenAPI 3.x y contiene las tres rutas con sus códigos `200` o `201`, `401`, `403`, `404` y `422` según cada contrato.

---

### T-024: [Testing] Prueba de aislamiento entre empresas
- **HU relacionada:** HU-003
- **Componente:** C-02 Núcleo de acceso y contexto de empresa
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-018, T-030, T-032
- **Reglas de negocio:** RN-002, RN-003
- **Estado:** LISTA

**Descripción:** Crear `api/pruebas/integracion/aislamiento.test.js`, que cree dos empresas ficticias con un empleado cada una y compruebe tres cosas: el listado de la empresa A solo trae su empleado, `GET /api/v1/empleados/{id}` de un empleado de la empresa B desde la A responde `404`, y un parámetro `empresa_id` en la petición se ignora.

**Criterio de completitud:** la prueba pasa y falla si se quita el filtro `empresa_id` de `consultasPorEmpresa.js`.

---

## C-07 Servicio de cifrado y claves

### T-025: [Seguridad] Módulo de cifrado AES-256
- **HU relacionada:** HU-006
- **Componente:** C-07 Servicio de cifrado y claves
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-001
- **Reglas de negocio:** RN-007
- **Estado:** LISTA

**Descripción:** Crear `api/src/modulos/cifrado/cifrado.js` con `cifrar(texto, clave)` y `descifrar(buffer, clave)` usando AES-256 en modo autenticado del módulo `crypto` de Node.js. El resultado concatena un valor de inicio aleatorio de 12 bytes, el texto cifrado y la etiqueta de autenticación, como `Buffer`. La clave (32 bytes) se recibe como parámetro; su origen en producción lo define T-026.

**Criterio de completitud:** un test comprueba que `descifrar(cifrar('71234567', clave), clave)` devuelve `'71234567'`, que el buffer cifrado no contiene esa cadena, que dos cifrados del mismo texto difieren y que con una clave incorrecta se lanza un error.

---

### T-026: [Seguridad] Proveedor de clave de producción
- **HU relacionada:** HU-006
- **Componente:** C-07 Servicio de cifrado y claves
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-025
- **Reglas de negocio:** RN-007
- **Estado:** BLOQUEADA por PREG-13

**Descripción:** Interfaz: `api/src/modulos/cifrado/proveedorClave.js` con `obtenerClave(empresa_id)`. El modelo de claves (única, por empresa o servicio propio), su custodia fuera de la base de datos y su rotación dependen de PREG-13. Sin esta tarea, el cifrado no puede usarse en producción.

**Criterio de completitud:** con la decisión tomada, la clave no aparece en la base de datos ni en los registros, y `obtenerClave` devuelve una clave de 32 bytes.

---

### T-027: [Testing] Prueba de cifrado en reposo
- **HU relacionada:** HU-006
- **Componente:** C-07 Servicio de cifrado y claves
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-025, T-030
- **Reglas de negocio:** RN-007
- **Estado:** LISTA

**Descripción:** Crear `api/pruebas/integracion/cifradoEnReposo.test.js`, que inserte con el repositorio un empleado ficticio (DNI `71234567`, nombre `Luis Mendoza`, teléfono `987654321`) y lea las columnas crudas con SQL directo para comprobar que ninguna contiene esos valores en texto plano.

**Criterio de completitud:** la prueba pasa y falla si el repositorio guarda un campo sin cifrar.

---

## C-06 Servicio de auditoría y decisiones humanas

### T-028: [Seguridad] Servicio de auditoría de lecturas y decisiones
- **HU relacionada:** HU-011, HU-021, HU-022, HU-025, HU-028
- **Componente:** C-06 Servicio de auditoría y decisiones humanas
- **Prioridad:** Must
- **Tamaño:** L
- **Dependencias:** T-013, T-018
- **Reglas de negocio:** RN-020, RN-024
- **Estado:** LISTA

**Descripción:** Crear `api/src/modulos/auditoria/auditoria.js` con `registrarLectura({empresa_id, usuario_id, recurso_tipo, recurso_id})` y `registrarDecision({empresa_id, usuario_id, tipo_decision, recurso_tipo, recurso_id, resultado, justificacion})`. La segunda rechaza justificaciones vacías y guarda `timestamp` en `America/Lima`. Ambas se ejecutan dentro de la transacción de quien las invoca.

**Criterio de completitud:** tests que comprueban que una lectura queda con usuario, fecha y hora, que una decisión con `justificacion = ''` lanza un error y que ambas escriben solo bajo el `empresa_id` indicado.

---

## C-03 Módulo de legajo

### T-029: [Features] Validaciones de dominio del empleado
- **HU relacionada:** HU-005, HU-007
- **Componente:** C-03 Módulo de legajo
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-001
- **Reglas de negocio:** RN-006, RN-008
- **Estado:** LISTA

**Descripción:** Crear `api/src/modulos/legajo/reglas/validarEmpleado.js` con `validarDocumento(tipo, numero)` (con tipo DNI exige 8 dígitos numéricos) y `validarRegimen(regimen_id)` (obligatorio y único). Ambas devuelven `{valido, codigo, mensaje}` con `codigo` `RN-006` o `RN-008`. Agregar `validarEmpleado.test.js`.

**Criterio de completitud:** los tests aceptan `71234567` y rechazan `7123456` y `7123456A`; un régimen ausente es inválido.

---

### T-030: [Features] Repositorio de empleados con cifrado
- **HU relacionada:** HU-005, HU-006
- **Componente:** C-03 Módulo de legajo
- **Prioridad:** Must
- **Tamaño:** L
- **Dependencias:** T-010, T-018, T-025
- **Reglas de negocio:** RN-002, RN-007
- **Estado:** LISTA

**Descripción:** Crear `api/src/modulos/legajo/repositorioEmpleados.js` con `crear`, `buscarPorId` y `listar`. Cifra documento, nombre, teléfono y dirección antes de guardar, los descifra al leer y usa siempre `consultasPorEmpresa.js`. La clave viene de un proveedor inyectable (una clave de prueba en los tests).

**Criterio de completitud:** tests: crear y leer devuelve los valores originales, las columnas crudas son `bytea` cifrados y `buscarPorId` con otra empresa no devuelve resultados.

---

### T-031: [Features] Endpoint para registrar empleados (E-03)
- **HU relacionada:** HU-005, HU-007
- **Componente:** C-03 Módulo de legajo
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-029, T-030, T-019
- **Reglas de negocio:** RN-006, RN-007, RN-008
- **Estado:** LISTA (no usar en producción sin T-026)

**Descripción:** Crear `api/src/modulos/legajo/rutasEmpleados.js` con `POST /api/v1/empleados` según E-03, sin `remuneracion_mensual` (T-033), solo para `administrador_rrhh`. Acepta `fecha_ingreso` en `DD/MM/AAAA`, responde `201`, `400`, `401`, `403` y `422` con el `codigo` de la regla, y no devuelve documento, teléfono ni dirección.

**Criterio de completitud:** tests: DNI `71234567` responde `201`; `7123456` responde `422` con `RN-006`; sin régimen responde `422` con `RN-008`; un usuario con rol `empleado` recibe `403`.

---

### T-032: [Features] Endpoint para consultar un empleado (E-04)
- **HU relacionada:** HU-003, HU-006
- **Componente:** C-03 Módulo de legajo
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-030, T-028, T-018, T-019
- **Reglas de negocio:** RN-002, RN-003, RN-020
- **Estado:** LISTA

**Descripción:** Agregar a `rutasEmpleados.js` `GET /api/v1/empleados/{id}` según E-04, solo para `administrador_rrhh`. Registra la lectura con `registrarLectura` y responde `404` si el empleado no existe o es de otra empresa.

**Criterio de completitud:** tests: un empleado propio responde `200` con datos descifrados y crea una fila en `auditoria_accesos`; el id de otra empresa responde `404` sin crear fila; un usuario con rol `empleado` recibe `403`.

---

### T-033: [Features] Remuneración mensual del empleado
- **HU relacionada:** HU-008
- **Componente:** C-03 Módulo de legajo
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-010, T-030
- **Reglas de negocio:** RN-009
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0007)

**Descripción:** Interfaz: migración de la columna de remuneración, validación de monto mayor a `0.00`, cifrado y serialización como texto decimal (`"2500.00"`) en E-03 y E-04. El tipo de la columna y la serialización dependen de ADR-0007 (N-01).

**Criterio de completitud:** con el ADR aprobado, `2500.00` se acepta, `0.00` y `-100.00` se rechazan con `RN-009` y la columna cruda no contiene el monto en texto plano.

---

### T-034: [Features] Régimen seleccionable según reglas certificadas
- **HU relacionada:** HU-007
- **Componente:** C-03 Módulo de legajo
- **Prioridad:** Must
- **Tamaño:** S
- **Dependencias:** T-031, T-009
- **Reglas de negocio:** RN-008
- **Estado:** BLOQUEADA por PREG-02

**Descripción:** Interfaz: al registrar un empleado, comprobar `reglas_certificadas` del régimen elegido y definir qué ocurre si es falso (rechazar o marcar). La política depende de PREG-02.

**Criterio de completitud:** con la decisión tomada, el régimen `regimen_general` con reglas certificadas se acepta y uno sin certificar se trata según la política elegida.

---

### T-035: [Features] Eliminación de legajo con confirmación (E-05)
- **HU relacionada:** HU-009
- **Componente:** C-03 Módulo de legajo
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-030, T-028
- **Reglas de negocio:** RN-010, RN-005
- **Estado:** BLOQUEADA por PREG-03

**Descripción:** Interfaz: `DELETE /api/v1/empleados/{id}` según E-05, con cuerpo `{"confirmado": true, "justificacion": "..."}`, `428` sin confirmación y `409` si la retención no lo permite. La semántica (borrado físico, archivado o eliminación tras el plazo) depende de PREG-03.

**Criterio de completitud:** con la decisión tomada, sin confirmación responde `428` y el legajo sigue intacto; con confirmación responde `204` y queda un registro en la auditoría.

---

### T-036: [Features] Importación de empleados desde Excel
- **HU relacionada:** HU-027
- **Componente:** C-03 Módulo de legajo
- **Prioridad:** Should
- **Tamaño:** L
- **Dependencias:** T-030, T-029
- **Reglas de negocio:** RN-034, RN-006
- **Estado:** BLOQUEADA por PREG-15, ADR pendiente (lectura de Excel)

**Descripción:** Interfaz: carga de un archivo de Excel con vista previa de las filas y guardado solo tras la confirmación del usuario. La ruta HTTP no está en `07-architecture.md`; la política del archivo cargado y la librería de lectura requieren decisiones pendientes.

**Criterio de completitud:** con las decisiones tomadas, un archivo ficticio de 25 filas no guarda nada hasta confirmar y, tras confirmar, guarda 25 filas con el `empresa_id` del contexto.

---

## C-04 Módulo de planilla y beneficios

### T-037: [Features] Cierre de planilla con confirmación humana (E-07)
- **HU relacionada:** HU-011
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Must
- **Tamaño:** L
- **Dependencias:** T-011, T-028, T-019, T-018
- **Reglas de negocio:** RN-012, RN-024, RN-037
- **Estado:** LISTA

**Descripción:** Crear `api/src/modulos/planilla/rutasPlanilla.js` con `POST /api/v1/planillas/{id}/cierre` según E-07, solo para `administrador_rrhh` y con justificación obligatoria. En una sola transacción cambia `estado` a `cerrada`, guarda `cerrada_en` y `cerrada_por`, y llama a `registrarDecision`. Responde `409` si ya está cerrada y `404` si es de otra empresa. Ningún proceso programado puede invocarlo.

**Criterio de completitud:** tests: un administrador con justificación recibe `200`, la planilla queda `cerrada` y hay una fila en `auditoria_decisiones` con `timestamp` en `America/Lima`; un usuario con rol `empleado` recibe `403` y el estado no cambia; una justificación vacía responde `422`; una planilla de otra empresa responde `404`.

---

### T-038: [Features] Guarda de inmutabilidad de planilla cerrada
- **HU relacionada:** HU-013
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Must
- **Tamaño:** S
- **Dependencias:** T-011
- **Reglas de negocio:** RN-014
- **Estado:** LISTA

**Descripción:** Crear `api/src/modulos/planilla/reglas/planillaCerrada.js` con `asegurarPlanillaAbierta(planilla)`, que lanza un error con código `RN-014` si `estado` es `cerrada`. Debe usarse en toda función que modifique `planilla` o `planilla_detalle`.

**Criterio de completitud:** tests: modificar una planilla `cerrada` lanza el error y modificar una `abierta` no.

---

### T-039: [Features] Cálculo de planilla y detención por neto negativo (E-06)
- **HU relacionada:** HU-010, HU-012
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Must
- **Tamaño:** L
- **Dependencias:** T-012, T-030, T-033
- **Reglas de negocio:** RN-011, RN-013
- **Estado:** BLOQUEADA por PREG-01, ADR pendiente (ADR-0007)

**Descripción:** Interfaz: `POST /api/v1/planillas` según E-06, que calcula la remuneración neta de cada empleado (bruta menos descuentos) en céntimos enteros y detiene el cálculo con una alerta si el neto es menor a `0.00`. Los conceptos, el redondeo, el destinatario de la alerta y el alcance de la detención dependen de PREG-01 y ADR-0007.

**Criterio de completitud:** con las decisiones tomadas y valores validados por un contador (ilustrativos: bruto `2500.00`, descuentos `325.00`, neto `2175.00`), el cálculo devuelve `2175.00` y un neto de `-50.00` detiene el proceso con una alerta que incluye el identificador del empleado.

---

### T-040: [Integración] Generación de boletas al cerrar la planilla
- **HU relacionada:** HU-014
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-037, T-012
- **Reglas de negocio:** RN-015, RN-035, RN-036
- **Estado:** BLOQUEADA por PREG-18, ADR pendiente (ADR-0007)

**Descripción:** Interfaz: al confirmarse el cierre en T-037, generar una boleta por cada empleado de la planilla en la misma transacción. El contenido mínimo de la boleta depende de PREG-18 y el tipo de los montos de ADR-0007.

**Criterio de completitud:** con las decisiones tomadas, cerrar una planilla con 12 empleados genera exactamente 12 boletas.

---

### T-041: [Features] Consulta de boleta (E-08)
- **HU relacionada:** HU-015
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-012, T-018, T-019, T-028
- **Reglas de negocio:** RN-016, RN-003, RN-020
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0007)

**Descripción:** Interfaz: `GET /api/v1/boletas/{id}` según E-08, que permite al `empleado` ver solo su boleta, responde `403` si pide la de otro empleado de su empresa y `404` si es de otra empresa. Registra la lectura en `auditoria_accesos`. Depende del tipo de los montos (ADR-0007) y del contenido (PREG-18).

**Criterio de completitud:** con las decisiones tomadas, un empleado recibe `200` con su boleta, `403` con la de otro empleado y `404` con la de otra empresa.

---

### T-042: [Seguridad] Guarda que impide decisiones de un agente de IA
- **HU relacionada:** HU-022
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Should
- **Tamaño:** S
- **Dependencias:** T-019, T-028
- **Reglas de negocio:** RN-025, RN-024
- **Estado:** LISTA

**Descripción:** Crear `api/src/modulos/acceso/soloDecisionHumana.js`, un middleware que responde `403` si `req.contexto.origen` es `agente_ia`. Debe aplicarse a todo endpoint de decisión. El almacenamiento de las propuestas de un agente queda fuera de esta tarea.

**Criterio de completitud:** tests: una petición con `origen = 'agente_ia'` responde `403` y el estado del recurso no cambia; con `origen = 'humano'` continúa.

---

### T-043: [Features] Saldo de vacaciones del régimen general
- **HU relacionada:** HU-019
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Should
- **Tamaño:** M
- **Dependencias:** T-030
- **Reglas de negocio:** RN-026
- **Estado:** BLOQUEADA por PREG-12

**Descripción:** Interfaz: calcular el saldo como días ganados menos días gozados. El cómputo de "año completo de servicios", las vacaciones truncas y la acumulación dependen de PREG-12. ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).

**Criterio de completitud:** con las decisiones tomadas, un empleado con un año completo y 10 días gozados tiene un saldo de `20` días y no de `30`.

---

### T-044: [Features] Solicitud y decisión de vacaciones (E-11 y E-12)
- **HU relacionada:** HU-020, HU-021
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Should
- **Tamaño:** L
- **Dependencias:** T-043, T-042, T-028
- **Reglas de negocio:** RN-027, RN-028, RN-024, RN-025
- **Estado:** BLOQUEADA por PREG-05, PREG-12

**Descripción:** Interfaz: `POST /api/v1/solicitudes-vacaciones` y `POST /api/v1/solicitudes-vacaciones/{id}/decision` según E-11 y E-12. Una solicitud que excede el saldo se marca "excede saldo" y se deriva a RRHH sin rechazarse; la aprobación descuenta el saldo y registra la decisión. Quién aprueba y el ciclo de vida de la solicitud dependen de PREG-05 y PREG-12.

**Criterio de completitud:** con las decisiones tomadas, una solicitud de `25` días con saldo de `20` queda `pendiente` con alerta, y aprobar `8` días con saldo de `20` deja el saldo en `12` y crea una fila en `auditoria_decisiones`.

---

### T-045: [Features] Vacaciones del régimen MYPE
- **HU relacionada:** HU-026
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Should
- **Tamaño:** S
- **Dependencias:** T-043, T-034
- **Reglas de negocio:** RN-029
- **Estado:** BLOQUEADA por PREG-02, PREG-12

**Descripción:** Interfaz: para empleados del régimen MYPE, asignar 15 días calendario de vacaciones por año completo, sin mezclar con las reglas del régimen general. ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).

**Criterio de completitud:** con las decisiones tomadas, un empleado MYPE con un año completo gana `15` días y uno del régimen general conserva `30`.

---

### T-046: [Features] Cálculo de la gratificación de julio
- **HU relacionada:** HU-023
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Should
- **Tamaño:** M
- **Dependencias:** T-030
- **Reglas de negocio:** RN-030
- **Estado:** BLOQUEADA por PREG-11

**Descripción:** Interfaz: contar los meses completos laborados entre el `01/01` y el `30/06` para empleados del régimen general. La definición de "mes completo", el monto y el efecto de faltas y licencias dependen de PREG-11. ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).

**Criterio de completitud:** con las decisiones tomadas, un empleado que ingresó el `15/02/2026` cuenta `4` meses completos (marzo a junio).

---

### T-047: [Features] Cálculo y confirmación de la CTS de noviembre
- **HU relacionada:** HU-024, HU-025
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Should
- **Tamaño:** L
- **Dependencias:** T-030, T-028
- **Reglas de negocio:** RN-031, RN-032, RN-024
- **Estado:** BLOQUEADA por PREG-11

**Descripción:** Interfaz: calcular la CTS de noviembre con el período del `01/05` al `31/10` y la fecha límite `15/11`, y exigir la confirmación explícita de un `administrador_rrhh` antes de darla por aprobada, con registro en `auditoria_decisiones`. El monto y las reglas de mayo dependen de PREG-11. ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).

**Criterio de completitud:** con las decisiones tomadas, el período es `01/05/2026` a `31/10/2026` con límite `15/11/2026` y a las `00:00` del `15/11/2026` el cálculo no confirmado sigue sin aprobarse.

---

### T-048: [Features] Inasistencia injustificada con confirmación humana
- **HU relacionada:** HU-028
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Should
- **Tamaño:** M
- **Dependencias:** T-030, T-028
- **Reglas de negocio:** RN-033, RN-024
- **Estado:** BLOQUEADA por PREG-17

**Descripción:** Interfaz: marcar una inasistencia como injustificada solo con la confirmación de un `administrador_rrhh` y una justificación registrada; ningún proceso automático puede hacerlo. El alcance de asistencia y licencias depende de PREG-17.

**Criterio de completitud:** con la decisión tomada, un proceso nocturno que intenta marcar la inasistencia del `04/11/2026` no la modifica, y la marca confirmada por Ana Quispe con justificación queda registrada.

---

### T-049: [Testing] Prueba de las reglas del cierre de planilla
- **HU relacionada:** HU-011, HU-013
- **Componente:** C-04 Módulo de planilla y beneficios
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-037, T-038, T-028
- **Reglas de negocio:** RN-012, RN-014, RN-024
- **Estado:** LISTA

**Descripción:** Crear `api/pruebas/integracion/cierrePlanilla.test.js` con tres grupos: un proceso automático no puede cerrar la planilla; una planilla `cerrada` rechaza modificar un descuento; el cierre crea una fila en `auditoria_decisiones` con usuario, `timestamp` y justificación.

**Criterio de completitud:** la prueba pasa y falla si se elimina la confirmación humana o la guarda de inmutabilidad.

---

## C-05 Módulo de archivos SUNAT

### T-050: [Features] Validación previa de documentos de trabajadores
- **HU relacionada:** HU-018
- **Componente:** C-05 Módulo de archivos SUNAT
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-030, T-029
- **Reglas de negocio:** RN-019, RN-006
- **Estado:** LISTA

**Descripción:** Crear `api/src/modulos/sunat/reglas/validarDocumentos.js` con `validarTrabajadoresParaArchivo(empresa_id, ids_empleados)`, que devuelve `{valido, trabajadores_afectados}` con los nombres de quienes no tienen un documento válido según RN-006. Es independiente del layout y solo considera empleados de la empresa indicada.

**Criterio de completitud:** tests: tres trabajadores válidos devuelven `valido = true`; con Carlos Rojas sin DNI devuelve `valido = false` y `['Carlos Rojas']`; un empleado de otra empresa no se incluye.

---

### T-051: [Features] Layouts de SUNAT versionados
- **HU relacionada:** HU-016
- **Componente:** C-05 Módulo de archivos SUNAT
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-008
- **Reglas de negocio:** RN-017
- **Estado:** BLOQUEADA por PREG-10, ADR pendiente (ADR-0008)

**Descripción:** Interfaz: tabla `definicion_layout_sunat` (`tipo`, `version`, `vigente_desde`, `vigente_hasta`, `definicion` jsonb) y una función que elija la versión vigente según la fecha. La fuente de verdad del layout depende de PREG-10 y ADR-0008. ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).

**Criterio de completitud:** con las decisiones tomadas, para el `05/11/2026` la función devuelve la versión cuya vigencia incluye esa fecha y nunca una anterior ya reemplazada.

---

### T-052: [Features] Generación del archivo plano de T-Registro (E-09)
- **HU relacionada:** HU-016
- **Componente:** C-05 Módulo de archivos SUNAT
- **Prioridad:** Must
- **Tamaño:** L
- **Dependencias:** T-051, T-050
- **Reglas de negocio:** RN-017, RN-019
- **Estado:** BLOQUEADA por PREG-10

**Descripción:** Interfaz: generar en memoria el archivo de T-Registro con el layout vigente, tras `validarTrabajadoresParaArchivo`, y entregarlo sin guardarlo en disco. El alcance (altas y bajas) y el formato exacto dependen de PREG-10. ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).

**Criterio de completitud:** con las decisiones tomadas, el archivo generado coincide con un caso de prueba certificado por un contador y no se crea ningún archivo en disco.

---

### T-053: [Integración] Aprobación y exportación del archivo PLAME (E-09 y E-10)
- **HU relacionada:** HU-017
- **Componente:** C-05 Módulo de archivos SUNAT
- **Prioridad:** Must
- **Tamaño:** L
- **Dependencias:** T-051, T-050, T-037, T-028
- **Reglas de negocio:** RN-018, RN-024
- **Estado:** BLOQUEADA por PREG-08, PREG-10

**Descripción:** Interfaz: `POST /api/v1/archivos-sunat/exportaciones` y `POST .../{id}/aprobacion` según E-09 y E-10, que dejan la solicitud pendiente hasta que un `administrador_rrhh` la apruebe con justificación y entonces habilitan la descarga. La política de doble control y el layout de PLAME dependen de PREG-08 y PREG-10. ⚠️ Parámetro legal sujeto a validación por contador o abogado laboral (PRINCIPIO-009).

**Criterio de completitud:** con las decisiones tomadas, sin aprobación no se genera ni se descarga el archivo; tras la aprobación se habilita la descarga y queda una fila en `auditoria_decisiones`.

---

### T-054: [Testing] Prueba de reglas de documentos para archivos SUNAT
- **HU relacionada:** HU-018, HU-005
- **Componente:** C-05 Módulo de archivos SUNAT
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-050, T-029
- **Reglas de negocio:** RN-006, RN-019
- **Estado:** LISTA

**Descripción:** Crear `api/pruebas/integracion/documentosSunat.test.js` con una base de pruebas que contenga empleados ficticios: uno con DNI `71234567`, uno con `7123456` y Carlos Rojas sin documento, de la empresa A, y otro sin documento de la empresa B. Comprobar la lista de trabajadores afectados.

**Criterio de completitud:** la prueba pasa y confirma que la lista de afectados de la empresa A incluye solo a los de esa empresa.

---

## C-01 PWA del cliente

### T-055: [Setup] Crear el proyecto React como PWA
- **HU relacionada:** Infraestructura
- **Componente:** C-01 PWA del cliente
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-001, T-002
- **Reglas de negocio:** Ninguna
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0010)

**Descripción:** Interfaz: crear `cliente/` con React 18+ configurado como PWA (manifiesto y service worker mínimo) con idioma `es-PE`. El empaquetador y el ejecutor de pruebas del cliente dependen de ADR-0010.

**Criterio de completitud:** con el ADR aprobado, el comando de construcción termina sin errores y el manifiesto declara `lang: es-PE`.

---

### T-056: [Features] Utilidades de formato peruano en el cliente
- **HU relacionada:** Infraestructura
- **Componente:** C-01 PWA del cliente
- **Prioridad:** Must
- **Tamaño:** S
- **Dependencias:** T-055
- **Reglas de negocio:** RN-035, RN-036, RN-037
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0010)

**Descripción:** Crear `cliente/src/utilidades/formato.js` con `formatearMonto` (`Intl.NumberFormat('es-PE', { style: 'currency', currency: 'PEN' })`), `formatearFecha` (`DD/MM/AAAA`) y `formatearHora` (zona `America/Lima`).

**Criterio de completitud:** tests: `formatearMonto(1250.5)` devuelve `S/ 1,250.50`, una fecha del 15 de abril de 2026 devuelve `15/04/2026` y `20:30` en UTC devuelve `15:30`.

---

### T-057: [Integración] Pantalla de ingreso
- **HU relacionada:** HU-002
- **Componente:** C-01 PWA del cliente
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-055, T-021
- **Reglas de negocio:** RN-004
- **Estado:** BLOQUEADA por PREG-07, ADR pendiente (ADR-0010)

**Descripción:** Interfaz: pantalla de ingreso conectada a E-01 que muestra el bloqueo con la hora hasta la que rige. Los campos de credenciales dependen de PREG-07.

**Criterio de completitud:** con las decisiones tomadas, una respuesta `423` muestra el mensaje de cuenta bloqueada con la hora de desbloqueo y todos los controles son alcanzables con el teclado.

---

### T-058: [Integración] Formulario de legajo
- **HU relacionada:** HU-005, HU-006, HU-007
- **Componente:** C-01 PWA del cliente
- **Prioridad:** Must
- **Tamaño:** L
- **Dependencias:** T-055, T-056, T-031, T-032
- **Reglas de negocio:** RN-006, RN-008
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0010)

**Descripción:** Interfaz: pantalla `cliente/src/pantallas/LegajoEmpleado.jsx` conectada a E-03 y E-04, con campos de documento, nombre, teléfono, dirección, fecha de ingreso y régimen, validación del DNI de 8 dígitos, etiquetas asociadas a cada campo y muestra de los errores `codigo` del API.

**Criterio de completitud:** con DNI `7123456` se muestra el error y no se envía; con `71234567` se envía; todos los controles son alcanzables con la tecla Tab y muestran foco visible.

---

### T-059: [Integración] Pantalla de cierre de planilla
- **HU relacionada:** HU-011
- **Componente:** C-01 PWA del cliente
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-055, T-056, T-037
- **Reglas de negocio:** RN-012
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0010)

**Descripción:** Interfaz: pantalla `cliente/src/pantallas/CierrePlanilla.jsx` conectada a E-07, con un botón "Confirmar cierre" que exige una justificación no vacía y muestra el resultado o el error del API.

**Criterio de completitud:** sin justificación el botón no envía; con justificación llama a E-07; el contraste del botón es de al menos `4.5:1`.

---

### T-060: [Integración] Pantalla de boletas del empleado
- **HU relacionada:** HU-015
- **Componente:** C-01 PWA del cliente
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-055, T-056, T-041
- **Reglas de negocio:** RN-016
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0010 y ADR-0007)

**Descripción:** Interfaz: pantalla `cliente/src/pantallas/MisBoletas.jsx` conectada a E-08, que muestra los montos con `formatearMonto` y el período como `MM/AAAA`. Depende del contenido de la boleta (PREG-18).

**Criterio de completitud:** con las decisiones tomadas, una boleta con neto `2175.00` se muestra como `S/ 2,175.00` y una respuesta `403` muestra un mensaje de acceso no permitido.

---

### T-061: [Testing] Prueba de accesibilidad con axe-core
- **HU relacionada:** HU-005, HU-011
- **Componente:** C-01 PWA del cliente
- **Prioridad:** Must
- **Tamaño:** M
- **Dependencias:** T-058, T-059
- **Reglas de negocio:** RN-038
- **Estado:** BLOQUEADA por ADR pendiente (ADR-0010)

**Descripción:** Crear `cliente/pruebas/accesibilidad.test.js`, que ejecute axe-core (herramienta nombrada en la constitución; se confirma en ADR-0010) sobre las pantallas de legajo y de cierre de planilla y verifique el recorrido completo con teclado.

**Criterio de completitud:** cero violaciones de nivel AA y los formularios pueden completarse solo con el teclado.

---

## Tareas bloqueadas y decisiones que las desbloquean

| Decisión | Tareas que desbloquea |
| :--- | :--- |
| ADR-0010 (herramientas de desarrollo) | T-007, T-055, T-056, T-057, T-058, T-059, T-060, T-061 |
| ADR-0007 (montos e ingresos cifrados) | T-012, T-033, T-039, T-040, T-041 |
| PREG-12 (vacaciones) | T-043, T-044, T-045 |
| PREG-10 (archivos SUNAT) | T-051, T-052, T-053 |
| PREG-07 (credenciales y acceso) | T-015, T-021, T-057 |
| PREG-02 (regímenes) | T-034, T-045 |
| PREG-04 (roles) | T-015, T-022 |
| PREG-11 (gratificaciones y CTS) | T-046, T-047 |
| ADR-0009 (despliegue en VPS) | T-005, T-006 |
| PREG-01 (planilla) | T-039 |
| PREG-03 (eliminación y retención) | T-035 |
| PREG-05 (aprobador de vacaciones) | T-044 |
| PREG-08 (decisiones y doble control) | T-053 |
| PREG-13 (cifrado y claves) | T-026 |
| PREG-15 (importación) | T-036 |
| PREG-17 (asistencia) | T-048 |
| PREG-18 (boleta) | T-040 |
| ADR-0005, ADR-0006 y ADR-0008 | T-021, T-014 y T-051 respectivamente |

Algunas tareas dependen de más de una decisión (por ejemplo, T-039, T-040, T-044, T-045, T-053 y T-057).

## Verificación del grafo de dependencias

Un orden de ejecución válido, que respeta todas las dependencias y confirma que no hay ciclos:

T-001, T-002, T-003, T-004, T-005, T-008, T-009, T-010, T-011, T-012, T-013, T-014, T-015, T-016, T-017, T-018, T-019, T-006, T-020, T-021, T-022, T-023, T-025, T-026, T-028, T-029, T-030, T-027, T-031, T-032, T-024, T-033, T-034, T-035, T-036, T-037, T-038, T-039, T-040, T-041, T-042, T-043, T-044, T-045, T-046, T-047, T-048, T-049, T-050, T-051, T-052, T-053, T-054, T-055, T-056, T-057, T-058, T-059, T-060, T-061, T-007.
