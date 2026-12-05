# Project Brief — RH

**Versión:** 1.0.0  
**Fecha:** 05/11/2026  
**Estado:** Descubrimiento completado; supuestos pendientes de validación (ver Anexo A)  
**Documentos relacionados:** `00-constitucion.md`

> **Nota de lectura:** este brief sintetiza las respuestas de la fase de descubrimiento y las restricciones de `00-constitucion.md`. Es un ejercicio académico del Diploma en AI-First Software Architecture y **no cuenta con una empresa real de validación**. No contiene funcionalidades técnicas (eso corresponde al Product Manager). Lo que no fue confirmado figura como **supuesto por validar**.

---

## 1. Problema y Oportunidad

### Problema Real
Las empresas privadas pequeñas gestionan hoy a su personal con **hojas de Excel**. Según lo reportado en el descubrimiento, esta forma de trabajo les **hace perder dinero y tiempo**. Los problemas probables que se derivan de ello son:

1. **Errores y reprocesos en planilla y beneficios:** cálculo manual de remuneraciones, gratificaciones (julio y diciembre), CTS (mayo y noviembre) y vacaciones, con riesgo de pagos incorrectos y contingencias laborales.
2. **Carga operativa y dependencia de personas clave:** cada cierre de mes exige consolidar asistencia, licencias y descansos médicos a mano, y el conocimiento queda en pocas personas.
3. **Riesgo de incumplimiento normativo:** reportes ante SUNAT (T-Registro y PLAME), conservación de documentos laborales y tratamiento de datos personales conforme a la Ley N.° 29733 y su Reglamento (D.S. 016-2024-JUS).
4. **Poca visibilidad para el trabajador:** el empleado depende de RRHH o del contador para consultar boletas, saldo de vacaciones o constancias.

> *Supuesto por validar:* no existen cifras de horas perdidas, frecuencia de errores o multas. La pérdida de dinero y tiempo es un dato declarado, no medido.

### Origen de la demanda
El proyecto surge del pedido de **un conocido que tiene empresas**. Es una demanda real pero de **una sola fuente**: no demuestra por sí sola un mercado, aunque ofrece una vía concreta para validar este brief con alguien que conoce el problema.

### Oportunidad
Ofrecer una plataforma web progresiva (PWA) **multiempresa** que reemplace las hojas de Excel en la gestión de personal de empresas privadas pequeñas, con un portal de autoservicio para el empleado y un back-office para RRHH. La oportunidad está en combinar cumplimiento laboral y tributario peruano, protección estricta de datos personales y sensibles, y supervisión humana obligatoria sobre toda decisión que afecte derechos del trabajador.

---

## 2. Usuarios y Segmentos Objetivo

### Segmento de empresa objetivo
- **Sector:** empresas privadas (queda fuera el sector público).
- **Tamaño:** pequeñas. El número exacto de trabajadores queda **por definir**.
- **Régimen laboral:** el sistema debe soportar **cualquier régimen laboral**. No se acota un régimen prioritario para el piloto.
- **Situación actual:** gestión del personal en Excel.

### A. Jefe de RRHH / Administrador de Personal (Usuario Primario — Back-office y decisor de compra)
- **Perfil:** responsable de la gestión de personal de la empresa cliente. En empresas pequeñas, puede coincidir con el dueño u otro rol administrativo.
- **Necesidad:** reducir el tiempo de cierre de planilla, cumplir plazos con SUNAT y contar con trazabilidad de cada decisión sobre el personal.

### B. Contador (Usuario Primario o Secundario — pagador probable, por validar)
- **Perfil:** profesional interno o externo que revisa y presenta la planilla.
- **Necesidad:** cálculos verificables y archivos listos para SUNAT sin retrabajo.

### C. Empleado (Usuario Secundario — Autoservicio)
- **Perfil:** trabajador de la empresa cliente, con distintos niveles de habilidad digital.
- **Necesidad:** consultar boletas, vacaciones y documentos propios, y hacer solicitudes sin trámites presenciales.

### D. Jefe Directo / Aprobador (Usuario Secundario)
- **Perfil:** supervisor que valida solicitudes de su equipo.
- **Necesidad:** aprobar o rechazar solicitudes con información clara y sin carga administrativa.

### E. Oficial de Datos Personales (ODP) (Usuario de Control)
- **Perfil:** persona designada y registrada ante la autoridad de protección de datos.
- **Necesidad:** evidencia de cumplimiento, registro de accesos a datos sensibles y control de retención.

---

## 3. Propuesta de Valor

- **Salir de Excel:** centralizar en un solo sistema lo que hoy está disperso en hojas de cálculo, para ahorrar tiempo y reducir errores que cuestan dinero.
- **Cumplimiento peruano de origen:** alineación con T-Registro y PLAME mediante archivo plano con el formato vigente de SUNAT, y con la Ley N.° 29733.
- **Cálculos confiables:** reglas de planilla, vacaciones, gratificaciones, CTS y beneficios validadas contra casos legales certificados por contador o abogado laboral.
- **Cobertura de regímenes laborales:** una misma plataforma para empresas con distintos regímenes.
- **Datos protegidos:** cifrado de datos personales y sensibles, acceso por rol y auditoría de cada lectura de datos sensibles.
- **Decisiones humanas, no automáticas:** ninguna decisión que afecte derechos del trabajador se ejecuta sin confirmación humana explícita y registrada.
- **Datos en el Perú:** alojamiento en un VPS en un datacenter de Lima, sin transferencia internacional.
- **Aislamiento entre empresas:** espacio de datos, usuarios y roles propio por empresa cliente.
- **Acceso para todos:** interfaces accesibles (WCAG 2.1 AA) en autoservicio y back-office.

> *Pendiente de validar:* qué pesa más en la decisión de compra y por qué una empresa dejaría Excel.

---

## 4. Modelo de Negocio Preliminar

> Hipótesis de trabajo. No hay precios definidos; deben validarse con clientes potenciales.

1. **Quien decide la compra:** el jefe de RRHH.
2. **Quien paga:** **sin definir.** El supuesto de trabajo es que paga quien normalmente paga el software de gestión de personal en la empresa (se mencionó al contador). Debe confirmarse con el conocido que originó el pedido.
3. **Esquemas de cobro a evaluar:**
   * Suscripción mensual por empresa.
   * Suscripción por número de trabajadores activos.
   * Planes por módulos (por ejemplo, autoservicio vs. planilla completa).
   * Precio de referencia: **S/ [por definir]**.
4. **Canal alternativo a explorar:** contadores o estudios contables que administran varias empresas pequeñas.
5. **Costos relevantes:** VPS en Lima, soporte, certificación legal de reglas por contador o abogado laboral y actualizaciones normativas periódicas. El costo de certificar casos crece con la cantidad de regímenes soportados.

---

## 5. Métricas de Éxito (KPIs Medibles)

> Las metas son **hipótesis de piloto con datos ficticios o de prueba**, ya que no hay empresa real de validación (PRINCIPIO-007). Si se logra un piloto con el conocido que originó el pedido, el valor base se medirá en su empresa.

| Indicador | Valor base | Meta propuesta (piloto) | Plazo | Método de medición |
| :--- | :--- | :--- | :--- | :--- |
| **Empresas piloto activas** | 0 | Por definir (p. ej., 1 a 3 empresas) | Por definir | Registro de empresas con planilla procesada |
| **Tiempo de cierre de planilla mensual** | Por medir | Reducción ≥ 50 % frente a Excel | Tras 3 cierres mensuales | Cronometraje antes y después |
| **Exactitud de cálculos** | N/A | 100 % de coincidencia con casos certificados por contador | Antes de cada despliegue | Suite de pruebas con casos legales certificados |
| **Regímenes laborales cubiertos con casos certificados** | 0 | Por definir según alcance | Por definir | Conteo de regímenes con suite de pruebas aprobada |
| **Archivos PLAME / T-Registro sin observaciones de formato** | Por medir | 100 % | Cada periodo mensual | Resultado de validación de SUNAT |
| **Adopción del autoservicio** | 0 % | ≥ 70 % de empleados con acceso al menos una vez al mes | 3 meses desde el lanzamiento | Telemetría de uso |
| **Cobertura de pruebas** | N/A | ≥ 80 % en reglas de negocio y ≥ 60 % general | Cada PR | Reporte de cobertura automatizado |
| **Accesibilidad** | N/A | 0 errores nivel AA en axe-core | Cada versión | Suite de accesibilidad automatizada |
| **Incidentes de seguridad de datos** | N/A | 0 filtraciones de datos personales o sensibles | Continuo | Registro de incidentes y auditoría de accesos |
| **Satisfacción del jefe de RRHH** | Por medir | NPS > 40 | 3 meses desde el lanzamiento | Encuesta in-app |

---

## 6. Riesgos Identificados y Supuestos

### Riesgos Principales
1. **Demanda no validada:** el pedido proviene de una sola persona y no hay empresa real para probar.
   * *Mitigación:* convertir al conocido que originó el pedido en primer contacto de validación y entrevistar a su equipo de RRHH.
2. **Alcance amplio por soportar cualquier régimen laboral:** cada régimen añade reglas de beneficios que deben implementarse, probarse y certificarse (PRINCIPIO-009).
   * *Mitigación:* decidir con el Product Manager el orden de cobertura de regímenes y registrar cada regla como RN-XXX.
3. **Quién paga sin definir:** la decisión recae en el jefe de RRHH, pero el pagador no está claro.
   * *Mitigación:* confirmarlo con clientes potenciales antes de fijar el modelo de cobro.
4. **Cambios normativos frecuentes:** modificaciones al formato de SUNAT, al régimen laboral o al reglamento de datos personales.
   * *Mitigación:* revisión normativa periódica, certificación por contador o abogado laboral y documentación de cada regla.
5. **Datos sensibles y salariales:** una filtración afectaría la confianza y expondría a sanciones.
   * *Mitigación:* AES-256 en reposo, TLS 1.3 en tránsito, acceso por rol y auditoría de lecturas (PRINCIPIO-004).
6. **Incumplimiento de la Ley N.° 29733:** falta de ODP designado, de política de retención o de contratos con encargados de tratamiento.
   * *Mitigación:* designar y registrar al ODP antes del piloto y mantener evidencia documental (PRINCIPIO-003).
7. **Uso indebido de IA en decisiones laborales:** automatizar acciones que afecten derechos del trabajador.
   * *Mitigación:* revisión humana obligatoria y registro de la decisión con usuario, fecha y justificación (PRINCIPIO-006).
8. **Error en cálculos de planilla:** consecuencias legales y económicas directas.
   * *Mitigación:* validación con casos certificados y cobertura mínima de pruebas (PRINCIPIO-009).
9. **Resistencia al cambio:** apego a Excel y desconfianza al migrar información de empleados.
   * *Mitigación:* por definir tras conocer el flujo real de trabajo de los clientes.

### Supuestos Clave (por validar)
- Existen empresas privadas pequeñas dispuestas a abandonar Excel por un sistema especializado.
- La pérdida de dinero y tiempo declarada es significativa y justifica el cambio.
- El jefe de RRHH es quien decide la compra en las empresas objetivo.
- Hay un pagador identificable (contador u otro) dispuesto a financiar el sistema.
- Los empleados cuentan con un dispositivo con navegador moderno capaz de ejecutar una PWA.
- La integración con SUNAT por archivo plano es suficiente para los clientes.
- Un contador o abogado laboral estará disponible para certificar los casos de prueba.
- Las empresas aceptarán la supervisión humana obligatoria en decisiones laborales.

---

## 7. Restricciones Conocidas

**Alcance definido en descubrimiento:**
- Solo empresas **privadas**; el sector público queda fuera.
- Segmento inicial: empresas **pequeñas**.
- El sistema debe soportar **cualquier régimen laboral**.
- Ejercicio académico: sin empresa real de validación; los datos de prueba deben ser ficticios.

**Derivadas de `00-constitucion.md`, de cumplimiento obligatorio:**
- **Idioma (PRINCIPIO-001):** código, documentación e interfaz en español latinoamericano neutro.
- **Stack (PRINCIPIO-002):** React 18+ como PWA, Node.js 20+ con Express y PostgreSQL 16+. Cualquier cambio requiere ADR aprobado por el equipo humano titular.
- **Normativa peruana (PRINCIPIO-003):**
  * Ley N.° 29733 y D.S. 016-2024-JUS.
  * T-Registro y PLAME por archivo plano.
  * VPS en un datacenter de Lima, sin transferencia internacional de datos.
  * Retención de documentos laborales según cada empresa cliente, con mínimo de 5 años.
  * Oficial de Datos Personales obligatorio, designado y registrado.
- **Seguridad (PRINCIPIO-004):** AES-256 en reposo, TLS 1.3 en tránsito, acceso por rol y auditoría de lecturas de datos sensibles.
- **Accesibilidad (PRINCIPIO-005):** WCAG 2.1 AA, contraste ≥ 4.5:1 y navegación completa por teclado.
- **IA y derechos del trabajador (PRINCIPIO-006):** prohibidas las decisiones automatizadas sin confirmación humana registrada.
- **Datos hacia terceros (PRINCIPIO-007):** prohibido enviar datos de empleados a servicios de IA externos sin contrato de encargado y anonimización verificable.
- **Acciones destructivas (PRINCIPIO-008):** ningún agente de IA modifica el stack, elimina datos críticos ni exporta datos masivamente sin aprobación humana.
- **Pruebas (PRINCIPIO-009):** cobertura ≥ 80 % en reglas de negocio y ≥ 60 % general, validadas con casos certificados.
- **Localización (PRINCIPIO-010):**
  * **Moneda:** Soles peruanos (`PEN` / `S/`).
  * **Formato de Fechas:** `DD/MM/AAAA`.
  * **Zona Horaria:** `America/Lima` (UTC-5).
  * **Formato Numérico:** punto (`.`) para decimales y coma (`,`) para miles (ejemplo: `S/ 1,250.50`).
- **Multiempresa (PRINCIPIO-011):** aislamiento total de datos entre empresas clientes.
- **Documentación (PRINCIPIO-012):** Markdown estructurado, ADRs y OpenAPI versionados en el repositorio.

---

## Anexo A — Resumen del descubrimiento y puntos pendientes

### Respuestas recogidas
| Tema | Respuesta |
| :--- | :--- |
| Quién sufre el problema | Empresas privadas |
| Motivación | Hay bastantes empresas privadas que requieren el sistema |
| Gestión actual | Excel |
| Pérdidas | Dinero y tiempo (sin cifras) |
| Tamaño objetivo | Empresas pequeñas |
| Régimen laboral | El sistema debe soportar cualquier régimen |
| Empresa real para validar | No hay |
| Origen del pedido | Un conocido que tiene empresas |
| Quién decide | Jefe de RRHH |
| Quién paga | Sin definir (supuesto: quien normalmente paga; se mencionó al contador) |

### Pendientes para validar con el conocido que originó el pedido
1. Cantidad aproximada de trabajadores y régimen o regímenes de sus empresas.
2. Cómo llevan hoy la planilla en Excel y cuánto tiempo toma cada cierre.
3. Quién paga el software de gestión de personal en sus empresas.
4. Disposición a probar el sistema como piloto.
5. Por qué lo necesita ahora (cambio normativo, fiscalización, crecimiento).
# Project Brief — RH

**Versión:** 1.0.0  
**Fecha:** 05/11/2026  
**Estado:** Descubrimiento completado; supuestos pendientes de validación (ver Anexo A)  
**Documentos relacionados:** `00-constitucion.md`

> **Nota de lectura:** este brief sintetiza las respuestas de la fase de descubrimiento y las restricciones de `00-constitucion.md`. Es un ejercicio académico del Diploma en AI-First Software Architecture y **no cuenta con una empresa real de validación**. No contiene funcionalidades técnicas (eso corresponde al Product Manager). Lo que no fue confirmado figura como **supuesto por validar**.

---

## 1. Problema y Oportunidad

### Problema Real
Las empresas privadas pequeñas gestionan hoy a su personal con **hojas de Excel**. Según lo reportado en el descubrimiento, esta forma de trabajo les **hace perder dinero y tiempo**. Los problemas probables que se derivan de ello son:

1. **Errores y reprocesos en planilla y beneficios:** cálculo manual de remuneraciones, gratificaciones (julio y diciembre), CTS (mayo y noviembre) y vacaciones, con riesgo de pagos incorrectos y contingencias laborales.
2. **Carga operativa y dependencia de personas clave:** cada cierre de mes exige consolidar asistencia, licencias y descansos médicos a mano, y el conocimiento queda en pocas personas.
3. **Riesgo de incumplimiento normativo:** reportes ante SUNAT (T-Registro y PLAME), conservación de documentos laborales y tratamiento de datos personales conforme a la Ley N.° 29733 y su Reglamento (D.S. 016-2024-JUS).
4. **Poca visibilidad para el trabajador:** el empleado depende de RRHH o del contador para consultar boletas, saldo de vacaciones o constancias.

> *Supuesto por validar:* no existen cifras de horas perdidas, frecuencia de errores o multas. La pérdida de dinero y tiempo es un dato declarado, no medido.

### Origen de la demanda
El proyecto surge del pedido de **un conocido que tiene empresas**. Es una demanda real pero de **una sola fuente**: no demuestra por sí sola un mercado, aunque ofrece una vía concreta para validar este brief con alguien que conoce el problema.

### Oportunidad
Ofrecer una plataforma web progresiva (PWA) **multiempresa** que reemplace las hojas de Excel en la gestión de personal de empresas privadas pequeñas, con un portal de autoservicio para el empleado y un back-office para RRHH. La oportunidad está en combinar cumplimiento laboral y tributario peruano, protección estricta de datos personales y sensibles, y supervisión humana obligatoria sobre toda decisión que afecte derechos del trabajador.

---

## 2. Usuarios y Segmentos Objetivo

### Segmento de empresa objetivo
- **Sector:** empresas privadas (queda fuera el sector público).
- **Tamaño:** pequeñas. El número exacto de trabajadores queda **por definir**.
- **Régimen laboral:** el sistema debe soportar **cualquier régimen laboral**. No se acota un régimen prioritario para el piloto.
- **Situación actual:** gestión del personal en Excel.

### A. Jefe de RRHH / Administrador de Personal (Usuario Primario — Back-office y decisor de compra)
- **Perfil:** responsable de la gestión de personal de la empresa cliente. En empresas pequeñas, puede coincidir con el dueño u otro rol administrativo.
- **Necesidad:** reducir el tiempo de cierre de planilla, cumplir plazos con SUNAT y contar con trazabilidad de cada decisión sobre el personal.

### B. Contador (Usuario Primario o Secundario — pagador probable, por validar)
- **Perfil:** profesional interno o externo que revisa y presenta la planilla.
- **Necesidad:** cálculos verificables y archivos listos para SUNAT sin retrabajo.

### C. Empleado (Usuario Secundario — Autoservicio)
- **Perfil:** trabajador de la empresa cliente, con distintos niveles de habilidad digital.
- **Necesidad:** consultar boletas, vacaciones y documentos propios, y hacer solicitudes sin trámites presenciales.

### D. Jefe Directo / Aprobador (Usuario Secundario)
- **Perfil:** supervisor que valida solicitudes de su equipo.
- **Necesidad:** aprobar o rechazar solicitudes con información clara y sin carga administrativa.

### E. Oficial de Datos Personales (ODP) (Usuario de Control)
- **Perfil:** persona designada y registrada ante la autoridad de protección de datos.
- **Necesidad:** evidencia de cumplimiento, registro de accesos a datos sensibles y control de retención.

---

## 3. Propuesta de Valor

- **Salir de Excel:** centralizar en un solo sistema lo que hoy está disperso en hojas de cálculo, para ahorrar tiempo y reducir errores que cuestan dinero.
- **Cumplimiento peruano de origen:** alineación con T-Registro y PLAME mediante archivo plano con el formato vigente de SUNAT, y con la Ley N.° 29733.
- **Cálculos confiables:** reglas de planilla, vacaciones, gratificaciones, CTS y beneficios validadas contra casos legales certificados por contador o abogado laboral.
- **Cobertura de regímenes laborales:** una misma plataforma para empresas con distintos regímenes.
- **Datos protegidos:** cifrado de datos personales y sensibles, acceso por rol y auditoría de cada lectura de datos sensibles.
- **Decisiones humanas, no automáticas:** ninguna decisión que afecte derechos del trabajador se ejecuta sin confirmación humana explícita y registrada.
- **Datos en el Perú:** alojamiento en un VPS en un datacenter de Lima, sin transferencia internacional.
- **Aislamiento entre empresas:** espacio de datos, usuarios y roles propio por empresa cliente.
- **Acceso para todos:** interfaces accesibles (WCAG 2.1 AA) en autoservicio y back-office.

> *Pendiente de validar:* qué pesa más en la decisión de compra y por qué una empresa dejaría Excel.

---

## 4. Modelo de Negocio Preliminar

> Hipótesis de trabajo. No hay precios definidos; deben validarse con clientes potenciales.

1. **Quien decide la compra:** el jefe de RRHH.
2. **Quien paga:** **sin definir.** El supuesto de trabajo es que paga quien normalmente paga el software de gestión de personal en la empresa (se mencionó al contador). Debe confirmarse con el conocido que originó el pedido.
3. **Esquemas de cobro a evaluar:**
   * Suscripción mensual por empresa.
   * Suscripción por número de trabajadores activos.
   * Planes por módulos (por ejemplo, autoservicio vs. planilla completa).
   * Precio de referencia: **S/ [por definir]**.
4. **Canal alternativo a explorar:** contadores o estudios contables que administran varias empresas pequeñas.
5. **Costos relevantes:** VPS en Lima, soporte, certificación legal de reglas por contador o abogado laboral y actualizaciones normativas periódicas. El costo de certificar casos crece con la cantidad de regímenes soportados.

---

## 5. Métricas de Éxito (KPIs Medibles)

> Las metas son **hipótesis de piloto con datos ficticios o de prueba**, ya que no hay empresa real de validación (PRINCIPIO-007). Si se logra un piloto con el conocido que originó el pedido, el valor base se medirá en su empresa.

| Indicador | Valor base | Meta propuesta (piloto) | Plazo | Método de medición |
| :--- | :--- | :--- | :--- | :--- |
| **Empresas piloto activas** | 0 | Por definir (p. ej., 1 a 3 empresas) | Por definir | Registro de empresas con planilla procesada |
| **Tiempo de cierre de planilla mensual** | Por medir | Reducción ≥ 50 % frente a Excel | Tras 3 cierres mensuales | Cronometraje antes y después |
| **Exactitud de cálculos** | N/A | 100 % de coincidencia con casos certificados por contador | Antes de cada despliegue | Suite de pruebas con casos legales certificados |
| **Regímenes laborales cubiertos con casos certificados** | 0 | Por definir según alcance | Por definir | Conteo de regímenes con suite de pruebas aprobada |
| **Archivos PLAME / T-Registro sin observaciones de formato** | Por medir | 100 % | Cada periodo mensual | Resultado de validación de SUNAT |
| **Adopción del autoservicio** | 0 % | ≥ 70 % de empleados con acceso al menos una vez al mes | 3 meses desde el lanzamiento | Telemetría de uso |
| **Cobertura de pruebas** | N/A | ≥ 80 % en reglas de negocio y ≥ 60 % general | Cada PR | Reporte de cobertura automatizado |
| **Accesibilidad** | N/A | 0 errores nivel AA en axe-core | Cada versión | Suite de accesibilidad automatizada |
| **Incidentes de seguridad de datos** | N/A | 0 filtraciones de datos personales o sensibles | Continuo | Registro de incidentes y auditoría de accesos |
| **Satisfacción del jefe de RRHH** | Por medir | NPS > 40 | 3 meses desde el lanzamiento | Encuesta in-app |

---

## 6. Riesgos Identificados y Supuestos

### Riesgos Principales
1. **Demanda no validada:** el pedido proviene de una sola persona y no hay empresa real para probar.
   * *Mitigación:* convertir al conocido que originó el pedido en primer contacto de validación y entrevistar a su equipo de RRHH.
2. **Alcance amplio por soportar cualquier régimen laboral:** cada régimen añade reglas de beneficios que deben implementarse, probarse y certificarse (PRINCIPIO-009).
   * *Mitigación:* decidir con el Product Manager el orden de cobertura de regímenes y registrar cada regla como RN-XXX.
3. **Quién paga sin definir:** la decisión recae en el jefe de RRHH, pero el pagador no está claro.
   * *Mitigación:* confirmarlo con clientes potenciales antes de fijar el modelo de cobro.
4. **Cambios normativos frecuentes:** modificaciones al formato de SUNAT, al régimen laboral o al reglamento de datos personales.
   * *Mitigación:* revisión normativa periódica, certificación por contador o abogado laboral y documentación de cada regla.
5. **Datos sensibles y salariales:** una filtración afectaría la confianza y expondría a sanciones.
   * *Mitigación:* AES-256 en reposo, TLS 1.3 en tránsito, acceso por rol y auditoría de lecturas (PRINCIPIO-004).
6. **Incumplimiento de la Ley N.° 29733:** falta de ODP designado, de política de retención o de contratos con encargados de tratamiento.
   * *Mitigación:* designar y registrar al ODP antes del piloto y mantener evidencia documental (PRINCIPIO-003).
7. **Uso indebido de IA en decisiones laborales:** automatizar acciones que afecten derechos del trabajador.
   * *Mitigación:* revisión humana obligatoria y registro de la decisión con usuario, fecha y justificación (PRINCIPIO-006).
8. **Error en cálculos de planilla:** consecuencias legales y económicas directas.
   * *Mitigación:* validación con casos certificados y cobertura mínima de pruebas (PRINCIPIO-009).
9. **Resistencia al cambio:** apego a Excel y desconfianza al migrar información de empleados.
   * *Mitigación:* por definir tras conocer el flujo real de trabajo de los clientes.

### Supuestos Clave (por validar)
- Existen empresas privadas pequeñas dispuestas a abandonar Excel por un sistema especializado.
- La pérdida de dinero y tiempo declarada es significativa y justifica el cambio.
- El jefe de RRHH es quien decide la compra en las empresas objetivo.
- Hay un pagador identificable (contador u otro) dispuesto a financiar el sistema.
- Los empleados cuentan con un dispositivo con navegador moderno capaz de ejecutar una PWA.
- La integración con SUNAT por archivo plano es suficiente para los clientes.
- Un contador o abogado laboral estará disponible para certificar los casos de prueba.
- Las empresas aceptarán la supervisión humana obligatoria en decisiones laborales.

---

## 7. Restricciones Conocidas

**Alcance definido en descubrimiento:**
- Solo empresas **privadas**; el sector público queda fuera.
- Segmento inicial: empresas **pequeñas**.
- El sistema debe soportar **cualquier régimen laboral**.
- Ejercicio académico: sin empresa real de validación; los datos de prueba deben ser ficticios.

**Derivadas de `00-constitucion.md`, de cumplimiento obligatorio:**
- **Idioma (PRINCIPIO-001):** código, documentación e interfaz en español latinoamericano neutro.
- **Stack (PRINCIPIO-002):** React 18+ como PWA, Node.js 20+ con Express y PostgreSQL 16+. Cualquier cambio requiere ADR aprobado por el equipo humano titular.
- **Normativa peruana (PRINCIPIO-003):**
  * Ley N.° 29733 y D.S. 016-2024-JUS.
  * T-Registro y PLAME por archivo plano.
  * VPS en un datacenter de Lima, sin transferencia internacional de datos.
  * Retención de documentos laborales según cada empresa cliente, con mínimo de 5 años.
  * Oficial de Datos Personales obligatorio, designado y registrado.
- **Seguridad (PRINCIPIO-004):** AES-256 en reposo, TLS 1.3 en tránsito, acceso por rol y auditoría de lecturas de datos sensibles.
- **Accesibilidad (PRINCIPIO-005):** WCAG 2.1 AA, contraste ≥ 4.5:1 y navegación completa por teclado.
- **IA y derechos del trabajador (PRINCIPIO-006):** prohibidas las decisiones automatizadas sin confirmación humana registrada.
- **Datos hacia terceros (PRINCIPIO-007):** prohibido enviar datos de empleados a servicios de IA externos sin contrato de encargado y anonimización verificable.
- **Acciones destructivas (PRINCIPIO-008):** ningún agente de IA modifica el stack, elimina datos críticos ni exporta datos masivamente sin aprobación humana.
- **Pruebas (PRINCIPIO-009):** cobertura ≥ 80 % en reglas de negocio y ≥ 60 % general, validadas con casos certificados.
- **Localización (PRINCIPIO-010):**
  * **Moneda:** Soles peruanos (`PEN` / `S/`).
  * **Formato de Fechas:** `DD/MM/AAAA`.
  * **Zona Horaria:** `America/Lima` (UTC-5).
  * **Formato Numérico:** punto (`.`) para decimales y coma (`,`) para miles (ejemplo: `S/ 1,250.50`).
- **Multiempresa (PRINCIPIO-011):** aislamiento total de datos entre empresas clientes.
- **Documentación (PRINCIPIO-012):** Markdown estructurado, ADRs y OpenAPI versionados en el repositorio.

---

## Anexo A — Resumen del descubrimiento y puntos pendientes

### Respuestas recogidas
| Tema | Respuesta |
| :--- | :--- |
| Quién sufre el problema | Empresas privadas |
| Motivación | Hay bastantes empresas privadas que requieren el sistema |
| Gestión actual | Excel |
| Pérdidas | Dinero y tiempo (sin cifras) |
| Tamaño objetivo | Empresas pequeñas |
| Régimen laboral | El sistema debe soportar cualquier régimen |
| Empresa real para validar | No hay |
| Origen del pedido | Un conocido que tiene empresas |
| Quién decide | Jefe de RRHH |
| Quién paga | Sin definir (supuesto: quien normalmente paga; se mencionó al contador) |

### Pendientes para validar con el conocido que originó el pedido
1. Cantidad aproximada de trabajadores y régimen o regímenes de sus empresas.
2. Cómo llevan hoy la planilla en Excel y cuánto tiempo toma cada cierre.
3. Quién paga el software de gestión de personal en sus empresas.
4. Disposición a probar el sistema como piloto.
5. Por qué lo necesita ahora (cambio normativo, fiscalización, crecimiento).
