# Catálogo de Reglas de Negocio — Proyecto FiaYa

---
**RN-001** | Categoría: Autenticación y Seguridad | Prioridad: MUST  
Patrón EARS: Event-driven  

Cuando el bodeguero registre una nueva cuenta de cliente, el sistema DEBE asociar obligatoriamente la cuenta al `bodega_id` del usuario autenticado y almacenar el número de DNI cifrado con el algoritmo AES-256 en la base de datos PostgreSQL.  

✅ Ejemplo: Registrar el cliente Juan Pérez asociándolo a la bodega `b_98765` con DNI `45678912` guardando el valor cifrado en la columna correspondiente.  
❌ Contraejemplo: Almacenar el número de DNI `45678912` en texto plano o crear la cuenta de cliente sin asociarle el identificador `bodega_id`.  
---

---
**RN-002** | Categoría: Aislamiento de Datos | Prioridad: MUST  
Patrón EARS: Ubiquitous  

El sistema DEBE incluir la condición `WHERE bodega_id = $1` en cada consulta SQL ejecutada, utilizando el identificador extraído del token de autenticación del bodeguero.  

✅ Ejemplo: Ejecutar la consulta `SELECT * FROM clientes WHERE bodega_id = 'b_98765'` tras autenticar al usuario de la bodega correspondiente.  
❌ Contraejemplo: Ejecutar una consulta `SELECT * FROM clientes` que devuelva los registros de clientes pertenecientes a múltiples bodegas sin filtrar por el identificador.  
---

---
**RN-003** | Categoría: Localización | Prioridad: MUST  
Patrón EARS: Ubiquitous  

El sistema DEBE formatear todos los montos monetarios utilizando la moneda Soles (`S/`), punto (`.`) como separador decimal y coma (`,`) como separador de miles.  

✅ Ejemplo: Mostrar el saldo pendiente de un cliente como `S/ 1,250.50` en la interfaz de la aplicación.  
❌ Contraejemplo: Mostrar el saldo pendiente de un cliente utilizando un formato extranjero como `$1250.50` o `1,250.50 USD`.  
---

---
**RN-004** | Categoría: Localización | Prioridad: MUST  
Patrón EARS: Ubiquitous  

El sistema DEBE registrar y mostrar todas las fechas bajo el formato `DD/MM/AAAA` utilizando la zona horaria `America/Lima` (UTC-5).  

✅ Ejemplo: Guardar la fecha de un fiado realizado el 28 de octubre de 2026 como `28/10/2026`.  
❌ Contraejemplo: Mostrar la fecha de la transacción utilizando el formato anglosajón `10/28/2026`.  
---

---
**RN-005** | Categoría: Gestión de Clientes | Prioridad: MUST  
Patrón EARS: Event-driven  

Cuando el bodeguero ingrese un nuevo cliente, el sistema DEBE validar que el número de teléfono móvil tenga exactamente 9 dígitos numéricos correspondientes al formato móvil peruano.  

✅ Ejemplo: Registrar un cliente con el número de teléfono móvil `987654321`.  
❌ Contraejemplo: Registrar un cliente omitiendo dígitos o ingresando un número de 7 cifras como `1234567`.  
---

---
**RN-006** | Categoría: Gestión de Fiados | Prioridad: MUST  
Patrón EARS: Event-driven  

Cuando el bodeguero registre una nueva venta al crédito, el sistema DEBE asociar obligatoriamente un monto numérico positivo mayor a `0.00` expresado en Soles.  

✅ Ejemplo: Registrar un fiado por un monto de `S/ 45.00` para un cliente existente.  
❌ Contraejemplo: Registrar un fiado con un monto de `S/ 0.00` o un valor negativo en la cuenta del cliente.  
---

---
**RN-007** | Categoría: Gestión de Fiados | Prioridad: MUST  
Patrón EARS: Event-driven  

Cuando el bodeguero registre un fiado, el sistema DEBE permitir ingresar una nota de texto libre con un máximo de `150` caracteres para describir el concepto.  

✅ Ejemplo: Registrar el fiado con la nota descriptiva `1 kilo de arroz y una botella de aceite`.  
❌ Contraejemplo: Registrar un fiado ingresando una cadena de texto descriptiva que supere los 150 caracteres permitidos.  
---

---
**RN-008** | Categoría: Límite de Crédito | Prioridad: MUST  
Patrón EARS: Event-driven  

Cuando el saldo adeudado actual más el nuevo fiado supere el límite de crédito configurado para el cliente, el sistema DEBE desplegar una alerta visual requerida que exija al bodeguero confirmar explícitamente la sobreescritura antes de guardar la transacción.  

✅ Ejemplo: Intentar registrar un fiado de `S/ 50.00` a un cliente con saldo de `S/ 260.00` y límite de `S/ 300.00`, mostrando una alerta donde el bodeguero debe presionar "Confirmar Sobreescritura de Límite" para proceder.  
❌ Contraejemplo: Guardar directamente la transacción excedida sin advertencia o bloquear la venta automáticamente sin opción de aprobación por parte del bodeguero.  
---

---
**RN-009** | Categoría: Notificaciones y Cobranza | Prioridad: MUST  
Patrón EARS: Event-driven  

Cuando el bodeguero seleccione la opción de cobrar a un cliente, el sistema DEBE generar un enlace de WhatsApp con un mensaje pre-redactado que incluya el nombre del cliente y el saldo total adeudado.  

✅ Ejemplo: Generar el enlace `https://wa.me/51987654321?text=Hola%20Juan,%20tu%20saldo%20pendiente%20es%20S/%20150.00` al pulsar el botón de cobro.  
❌ Contraejemplo: Abrir un canal de mensajería genérico sin incluir el monto adeudado ni el nombre del cliente en el mensaje automático.  
---

---
**RN-010** | Categoría: Notificaciones y Cobranza | Prioridad: MUST  
Patrón EARS: Unwanted  

El sistema NO DEBE enviar ni permitir el envío automático de recordatorios de cobro por WhatsApp fuera del horario permitido comprendido entre las `09:00` y las `20:00` UTC-5.  

✅ Ejemplo: Bloquear el intento de envío masivo automático de recordatorios programados a las `22:30` UTC-5.  
❌ Contraejemplo: Enviar una notificación automática de cobranza por WhatsApp a las `23:15` UTC-5.  
---

---
**RN-011** | Categoría: Resumen de Cuenta | Prioridad: MUST  
Patrón EARS: Ubiquitous  

El sistema DEBE calcular y mostrar el saldo total adeudado de un cliente sumando la totalidad de los fiados registrados menos la sumatoria de todos sus abonos aprobados.  

✅ Ejemplo: Calcular un saldo adeudado de `S/ 85.00` para un cliente con fiados acumulados de `S/ 120.00` y abonos previos de `S/ 35.00`.  
❌ Contraejemplo: Mostrar únicamente el monto del último fiado registrado omitiendo los saldos anteriores acumulados.  
---

---
**RN-012** | Categoría: Registro de Abonos | Prioridad: SHOULD  
Patrón EARS: Event-driven  

Cuando el bodeguero registre un pago parcial o total realizado por un cliente, el sistema DEBE disminuir el saldo adeudado total en una cantidad exactamente igual al monto del abono ingresado.  

✅ Ejemplo: Registrar un abono de `S/ 50.00` a un cliente con una deuda de `S/ 150.00`, actualizando su saldo adeudado a `S/ 100.00`.  
❌ Contraejemplo: Registrar un abono de `S/ 50.00` y mantener el saldo adeudado del cliente intacto en `S/ 150.00`.  
---

---
**RN-013** | Categoría: Dashboard Financiero | Prioridad: SHOULD  
Patrón EARS: Ubiquitous  

El sistema DEBE mostrar en el Dashboard de Cuentas por Cobrar la lista completa de clientes con deudas pendientes ordenada de manera descendente según el monto total adeudado.  

✅ Ejemplo: Listar en primer lugar al cliente con una deuda de `S/ 450.00`, seguido por el cliente con `S/ 200.00` y finalmente el de `S/ 50.00`.  
❌ Contraejemplo: Mostrar la lista de clientes con deudas pendientes ordenada de forma aleatoria o alfabética sin atender al criterio de mayor monto adeudado.  
---

---
**RN-014** | Categoría: Autenticación y Acceso | Prioridad: SHOULD  
Patrón EARS: Event-driven  

Cuando el bodeguero ingrese a la aplicación por primera vez en el día o la sesión haya expirado tras 15 minutos de inactividad, el sistema DEBE solicitar la autenticación mediante número de celular y un PIN de 4 dígitos. TRAS 3 intentos fallidos consecutivos, el sistema DEBE bloquear la sesión por 15 minutos.  

✅ Ejemplo: Requerir el PIN de 4 dígitos al abrir la app e inhabilitar el acceso tras 3 intentos erróneos.  
❌ Contraejemplo: Permitir accesos ilimitados por fuerza bruta o dejar la sesión abierta indefinidamente sin solicitar PIN.  
---

---
**RN-015** | Categoría: Reportes y Exportación | Prioridad: COULD  
Patrón EARS: Event-driven  

Cuando el bodeguero solicite la exportación de su información, el sistema PUEDE generar un reporte en formato texto o PDF que consolide el listado de clientes y sus saldos adeudados.  

✅ Ejemplo: Generar un archivo exportable en formato PDF que contenga el resumen de cuentas de los clientes activos de la bodega al finalizar el mes.  
❌ Contraejemplo: Denegar por completo cualquier tipo de consulta externa o reporte textual impidiendo al bodeguero obtener un respaldo de su información.  
---

---
**RN-016** | Categoría: Gestión de Riesgo | Prioridad: MUST  
Patrón EARS: Unwanted  

El sistema NO DEBE permitir que ningún agente de inteligencia artificial modifique de forma autónoma los límites de crédito asignados a los clientes de las bodegas sin la validación del bodeguero.  

✅ Ejemplo: Un agente de IA detecta un patrón de consumo y genera una sugerencia en pantalla requiriendo que el bodeguero apruebe manualmente el cambio del límite de crédito.  
❌ Contraejemplo: Un agente de IA modifica automáticamente y sin aviso previo el límite de crédito de un cliente de `S/ 200.00` a `S/ 500.00`.  
---

---
**RN-017** | Categoría: Integridad y Corrección de Datos | Prioridad: MUST  
Patrón EARS: Unwanted  

El sistema NO DEBE permitir la eliminación definitiva ni la anulación de registros históricos de ventas, pagos, abonos o auditorías sin la doble confirmación explícita del bodeguero titular. Toda anulación DEBE dejar un registro en la tabla de auditoría.  

✅ Ejemplo: Solicitar una confirmación adicional para anular un fiado mal digitado y registrar el motivo de anulación en la auditoría.  
❌ Contraejemplo: Permitir la eliminación directa de registros de fiados en la base de datos sin dejar rastro ni requerir doble confirmación.  
---

---
**RN-018** | Categoría: Accesibilidad de Interfaz | Prioridad: MUST  
Patrón EARS: Ubiquitous  

La interfaz de usuario del sistema DEBE mantener un ratio de contraste para todo el texto de al menos `4.5:1` cumpliendo con el nivel AA del estándar WCAG 2.1.  

✅ Ejemplo: Utilizar combinaciones de colores tipográficos y de fondo que alcancen un contraste verificado de `5.0:1` en los botones principales.  
❌ Contraejemplo: Diseñar botones de acción crítica con un texto gris claro sobre fondo blanco cuyo ratio de contraste sea de `2.1:1`.  
---

---
**RN-019** | Categoría: Cobertura de Pruebas | Prioridad: MUST  
Patrón EARS: Ubiquitous  

Todo cambio en el código fuente del sistema DEBE contar con al menos un `80%` de cobertura de código en reglas de negocio y estar respaldado por pruebas unitarias específicas para cada regla.  

✅ Ejemplo: Adjuntar una suite de tests unitarios que asegure el `85%` de cobertura sobre el módulo de cálculo de saldos y morosidad.  
❌ Contraejemplo: Integrar código nuevo en la rama principal con una cobertura del módulo de negocio del `65%` y sin tests asociados.  
---

---
**RN-020** | Categoría: Tecnologías Base | Prioridad: MUST  
Patrón EARS: Unwanted  

El sistema NO DEBE utilizar librerías, frameworks o motores de base de datos ajenos al stack tecnológico aprobado compuesto por React (PWA), Node.js con Express y PostgreSQL.  

✅ Ejemplo: Desarrollar el frontend React PWA y el backend con Node.js y Express sobre PostgreSQL 16.  
❌ Contraejemplo: Introducir una base de datos NoSQL como MongoDB o reemplazar Express por otro framework web sin autorización explícita.  
---