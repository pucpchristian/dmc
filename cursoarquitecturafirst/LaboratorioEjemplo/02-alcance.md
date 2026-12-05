# Documento de Alcance: FiaYa

## 1. IN-SCOPE (Priorización MoSCoW)

### Must-have (M) — Imprescindibles para el MVP
- **M-01: Registro de Clientes:** Creación de perfiles básicos de clientes con nombre, DNI cifrado y número de teléfono móvil de 9 dígitos, vinculados explícitamente a la bodega activa.
- **M-02: Registro de Fiados (Ventas al Crédito):** Asignar monto, fecha y concepto de texto libre (ej. "Arroz y aceite") a la cuenta de un cliente.
- **M-03: Límite de Crédito por Cliente:** Definir un tope máximo de endeudamiento; alerta visual en la interfaz que requiera confirmación si se supera el límite.
- **M-04: Recordatorios de Cobro por WhatsApp:** Generación automática de un enlace de WhatsApp con un mensaje pre-redactado y profesional para cobrar el saldo pendiente al cliente.
- **M-05: Resumen de Cuenta Individual:** Visualización rápida del saldo total adeudado y el historial básico de transacciones por cliente.

### Should-have (S) — Altamente valiosos (Post-MVP inicial)
- **S-01: Registro de Abonos/Pagos:** Registrar pagos parciales o totales que realiza el cliente para disminuir su deuda.
- **S-02: Dashboard de Cuentas por Cobrar:** Vista consolidada de todos los clientes con deudas pendientes, ordenados por monto adeudado.
- **S-03: Autenticación Básica:** Ingreso seguro del bodeguero mediante número de celular y contraseña/PIN de 4 dígitos.
- **S-04: Anulación/Corrección de Transacciones:** Permitir la anulación de un fiado o abono registrado por error mediante un flujo de doble confirmación.

### Could-have (C) — Deseables (Si el tiempo lo permite)
- **C-01: Exportación de Reportes:** Generación de un resumen básico en formato texto/PDF para el control personal del bodeguero.
- **C-02: Filtros por Antigüedad:** Identificar qué clientes tienen deudas con mayor tiempo de retraso.

---

## 2. OUT-OF-SCOPE (Exclusiones Explícitas)

1. **Control de Inventario de Productos:** FiaYa no gestionará stock, precios de catálogo de productos ni merma de la bodega. Es strictly un cuaderno de fiados, no un ERP.
2. **Pasarela de Pagos Transaccional Integrada:** No procesaremos pagos directos (Yape, Plin o tarjetas) dentro de la aplicación. El cobro y su validación ocurren por fuera o se registran de forma manual como "Abono".
3. **Multi-cajero o Múltiples Usuarios:** La aplicación está diseñada para un único usuario por bodega (el dueño o bodeguero principal).
4. **Historial de Compras por SKU:** No se registrarán marcas, cantidades exactas ni códigos de barras de los productos fiados; solo importes y notas de texto libre.
5. **Programas de Fidelización o Puntos:** Quedan totalmente fuera herramientas de marketing, descuentos automáticos o recompensas para clientes cumplidos.

---

## 3. Descripción del MVP (Minimum Viable Product)

El MVP de FiaYa permite al bodeguero de barrio registrarse en la aplicación web progresiva (PWA) y gestionar su libreta de fiados digitalmente desde su smartphone Android. Con solo los elementos *Must-have*, el bodeguero podrá dar de alta a sus clientes habituales asignándoles un límite de crédito de seguridad, registrar rápidamente los fiados diarios con una nota corta, revisar en segundos quiénes le deben más dinero y enviar un recordatorio formal de cobro directamente por WhatsApp con un solo toque, reduciendo la fricción y la pena al cobrar.

---

## 4. Supuestos (Assumptions)

- Los bodegueros disponen de un teléfono inteligente (Android preferentemente) con navegador web moderno con soporte PWA.
- Los clientes de las bodegas utilizan WhatsApp activamente y están acostumbrados a recibir comunicaciones comerciales o de cobranza por este medio.
- Los bodegueros están dispuestos a migrar su libreta de papel tradicional a una interfaz digital móvil si esta es más rápida y evita pérdidas de información.

---

## 5. Restricciones (Constraints)

- **Legales:** Cumplimiento de los principios de la Ley de Protección de Datos Personales (Ley N° 29733 de Perú) en el tratamiento de nombres, DNI y números telefónicos de terceros.
- **Técnicas / UX:** La interfaz debe ser extremadamente ligera, intuitiva y rápida, optimizada para ser operada con una sola mano en medio de la atención en el mostrador.
- **Proyecto:** Restricción de tiempo y alcance derivada del contexto del Diploma en AI-First Software Architecture.

---

## 6. Dependencias (Dependencies)

- Aplicación de WhatsApp (o WhatsApp Business) instalada en el dispositivo del bodeguero para ejecutar el protocolo de envío de mensajes de cobro.
- Infraestructura backend y base de datos PostgreSQL en la nube para la persistencia segura de los registros de clientes y transacciones.