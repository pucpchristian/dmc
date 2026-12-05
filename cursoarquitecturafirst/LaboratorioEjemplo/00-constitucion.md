# Constitución del Proyecto FiaYa
**Versión:** 1.0.1  
**Ámbito:** Obligatorio y vinculante para todos los desarrolladores humanos y agentes de inteligencia artificial que colaboren en el proyecto.

---

### PRINCIPIO-001: Uniformidad Lingüística Total
Todo el código fuente, nombres de variables, funciones, comentarios, documentación técnica y de usuario debe redactarse estrictamente en español latinoamericano.
- **Ejemplo de cumplimiento:** Una variable llamada `limite_credito_cliente` y documentación explicativa íntegramente en español.
- **Ejemplo de violación:** Una función nombrada `fetchCreditLimit()` o comentarios en inglés dentro del código base.

### PRINCIPIO-002: Inmutabilidad del Stack Tecnológico Base
El stack tecnológico compuesto por React 18+ estructurado como Aplicación Web Progresiva / PWA (frontend), Node.js 20+ con Express (backend) y PostgreSQL 16+ (base de datos) no puede ser modificado ni sustituido sin aprobación explícita y documentada del equipo humano titular.
- **Ejemplo de cumplimiento:** Desarrollar la PWA cliente en React 18+ y un nuevo módulo backend utilizando Express sobre Node.js 20.
- **Ejemplo de violación:** Reemplazar Express por otro framework web, utilizar Flutter o introducir una base de datos NoSQL sin autorización explícita.

### PRINCIPIO-003: Cumplimiento Riguroso de Protección de Datos Personales
Toda recolección y tratamiento de datos personales debe alinearse con la Ley N.° 29733 de Protección de Datos Personales del Perú. Los datos sensibles (nombre, DNI, teléfono, dirección) deben cifrarse en reposo mediante AES-256 y en tránsito con TLS 1.3.
- **Ejemplo de cumplimiento:** Transmitir los datos mediante un canal TLS 1.3 y almacenar el campo del DNI del cliente cifrado con el algoritmo AES-256 en la base de datos PostgreSQL.
- **Ejemplo de violación:** Guardar el número de DNI o el teléfono del cliente en texto plano dentro de tablas o logs del sistema.

### PRINCIPIO-004: Aislamiento Multitenant Estricto entre Bodegas
El sistema debe garantizar la segregación lógica absoluta de la información, permitiendo que cada bodeguero consulte y manipule únicamente los registros pertenecientes a su propia bodega.
- **Ejemplo de cumplimiento:** Incluir la condición `WHERE bodega_id = $1` extraída del token autenticado en cada consulta SQL.
- **Ejemplo de violación:** Un endpoint de búsqueda de clientes o inserción de registros que omita la validación e inclusión del identificador de la bodega.

### PRINCIPIO-005: Accesibilidad Universal de Interfaz (WCAG 2.1 AA)
Las interfaces de usuario deben cumplir estrictamente como mínimo con el nivel AA del estándar WCAG 2.1, garantizando un ratio de contraste para texto de al menos 4.5:1 y navegabilidad completa mediante teclado.
- **Ejemplo de cumplimiento:** Utilizar colores que mantengan una relación de contraste superior a 4.5:1 y proveer etiquetas de texto alternativo (`alt`) en todas las imágenes interactivas.
- **Ejemplo de violación:** Diseñar botones de acción críticos cuyo contraste de color respecto al fondo sea inferior a 4.5:1 o que no respondan al foco del teclado.

### PRINCIPIO-006: Restricciones Absolutas y Líneas Rojas para Agentes de IA
Los agentes de inteligencia artificial tienen categóricamente prohibido tomar decisiones estructurales, destruir datos o eludir validaciones humanas. Ningún agente autónomo o asistido puede bajo ninguna circunstancia:
1. **Modificar el stack tecnológico:** Cambiar, actualizar o introducir librerías o frameworks fuera del stack aprobado (React PWA, Node.js, PostgreSQL).
2. **Eliminar datos críticos:** Borrar o anular registros de ventas, pagos, abonos o auditorías sin la doble confirmación explícita del bodeguero titular.
3. **Alterar límites de crédito:** Modificar de forma autónoma los topes de crédito asignados a los clientes de las bodegas.
4. **Violar ventanas de comunicación:** Enviar recordatorios o notificaciones por WhatsApp fuera del horario permitido (09:00–20:00 UTC-5).
- **Ejemplo de cumplimiento:** El agente detecta una inconsistencia en la base de datos, se detiene y genera una alerta solicitando intervención humana obligatoria.
- **Ejemplo de violación:** El agente decide unilateralmente purgar registros antiguos de la tabla de fiados o instala un ORM alternativo en el backend sin aprobación.

### PRINCIPIO-007: Garantía de Calidad y Cobertura de Pruebas Automatizadas
Todo cambio en la lógica del sistema debe contar con un mínimo de 80% de cobertura de código en reglas de negocio y un 60% de cobertura general. Adicionalmente, cada regla definida en `03-reglas-de-negocio.md` debe estar respaldada por al menos un test unitario.
- **Ejemplo de cumplimiento:** Un pull request que incorpora la regla de cálculo de morosidad e incluye una suite de pruebas unitarias que otorga un 85% de cobertura sobre el módulo.
- **Ejemplo de violación:** Mergear código a la rama principal que reduzca la cobertura del módulo de negocio por debajo del 80% o carezca de un test específico para una regla documentada.

### PRINCIPIO-008: Estandarización de Formatos de Localización Peruana
Todos los montos monetarios, fechas y números mostrados o procesados por la aplicación deben formatearse de acuerdo con las convenciones locales del Perú: moneda en Soles (PEN / S/), fechas en formato `DD/MM/AAAA`, zona horaria `America/Lima` (UTC-5), con punto (`.`) como separador decimal y coma (`,`) como separador de miles.
- **Ejemplo de cumplimiento:** Formatear una deuda registrada como `S/ 1,250.50` con fecha de emisión `15/04/2026`.
- **Ejemplo de violación:** Desplegar en la interfaz un monto con formato en dólares `$1250.50` o una fecha en formato anglosajón `04/15/2026`.