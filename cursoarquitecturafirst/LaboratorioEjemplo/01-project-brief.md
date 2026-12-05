# Project Brief — FiaYa

**Versión:** 1.0.1  
**Fecha:** 28/10/2026  
**Estado:** Aprobado para Fase de Arquitectura y Especificación  

---

## 1. Problema y Oportunidad

### Problema Real
En el Perú existen más de 400,000 bodegas de barrio, de las cuales la gran mayoría utiliza un cuaderno físico o la memoria para gestionar las ventas al fiado (crédito directo al cliente del vecindario). El fiado representa entre el **20% y el 40% de las ventas diarias** de una bodega típica en Lima Metropolitana.

Esta gestión analógica genera tres problemas críticos:
1. **Falta de liquidez y morosidad acumulada:** Tasa de cobro cercana al 60% debido a olvidos de anotación, disputas por montos no registrados y falta de seguimiento estructurado de cobro.
2. **Ineficiencia operativa y pérdida de tiempo:** El bodeguero invierte tiempo considerable al día hojeando cuadernos, sumando deudas a mano y realizando cobranzas presenciales incómodas.
3. **Ceguera de flujo de caja:** Imposibilidad de prever el capital de trabajo disponible para reabastecimiento con distribuidores mayoristas.

### Oportunidad
Digitalizar el cuaderno de fiados mediante una aplicación web progresiva (PWA) optimizada para dispositivos móviles Android enfocada en el bodeguero, conectada con WhatsApp para la interacción de cobro y consulta con el cliente final. Esto permite profesionalizar el canal tradicional minorista más importante del Perú sin romper la relación de confianza interpersonal del barrio.

---

## 2. Usuarios y Segmentos Objetivo

### A. Bodeguero / Dueño (Usuario Primario - Administrador)
- **Perfil:** Dueño de bodega de barrio en Lima Metropolitana, entre 30 y 55 años. Sin formación técnica avanzada, usuario habitual de WhatsApp y Yape/Plin. Opera dispositivos smartphone Android de gama baja/media.
- **Necesidad:** Registrar fiados en menos de 30 segundos durante la atención en mostrador, controlar el tope de deuda por vecino y automatizar el cobro sin deteriorar la relación vecinal.

### B. Ayudante de Bodega (Usuario Primario - Operador)
- **Perfil:** Familiar o empleado contratado para atender por turnos.
- **Necesidad:** Registrar ventas al crédito de forma rápida sin acceso a la configuración financiera global de la bodega ni a los reportes consolidados del dueño.

### C. Cliente Vecino (Usuario Secundario - Pasivo / Interactivo vía WhatsApp)
- **Perfil:** Residente del barrio que compra insumos diarios al crédito.
- **Necesidad:** Transparencia en sus cuentas, resúmenes claros de compras y facilidades de pago digital (Yape/Plin) sin necesidad de instalar apps adicionales.

---

## 3. Propuesta de Valor

- **Agilidad Operativa:** Registro de ventas al crédito en menos de 30 segundos, adaptado a la dinámica acelerada del mostrador.
- **Cobranza Automatizada y Empática:** Recordatorios periódicos por WhatsApp con detalle de compras e integración de enlaces directos para pago vía Yape/Plin.
- **Control de Riesgo de Crédito:** Configuración de límites máximos de fiado por cliente con alertas automáticas ante sobreendeudamiento.
- **Garantía de Privacidad y Continuidad:** Aislamiento total de datos entre bodegas, cifrado estricto de información personal (DNI, teléfono) y tolerancia a caídas temporales de conectividad (modo offline básico PWA).

---

## 4. Modelo de Negocio Preliminar

1. **Freemium (Adopción Inicial):**
   * Gratuito hasta 30 clientes registrados con crédito activo.
2. **Suscripción Plan Pro:**
   * **S/ 19.90 / mes:** Clientes ilimitados, reportes analíticos de flujo de caja, recordatorios automatizados masivos y soporte prioritario.
3. **Monetización Secundaria (Fase Posterior):**
   * Comisión del 1% por la facilitación e integración directa de pasarela de pagos digitales (Yape/Plin).
   * Generación de reportes agregados y anónimos de tendencias de consumo para marcas de consumo masivo y distribuidores mayoristas.

---

## 5. Métricas de Éxito (KPIs Medibles)

| Indicador | Meta Inicial (Piloto) | Método de Medición |
| :--- | :--- | :--- |
| **Bodegas Activas** | 500 bodegas registradas con al menos 5 fiados/semana | Telemetría de la plataforma |
| **Penetración del Registro** | >70% de las ventas al fiado registradas en FiaYa vs. cuaderno | Auditoría por muestreo en bodegas piloto |
| **Efectividad de Cobro** | Tasa de cobro exitoso >85% (vs. ~60% histórico) | Promedio mensual de facturas saldadas sobre emitidas |
| **Velocidad de Registro** | Tiempo de registro por transacción <30 segundos | Pruebas de usabilidad y logs de interfaz |
| **Satisfacción del Usuario** | NPS del bodeguero > 40 | Encuestas de satisfacción in-app / WhatsApp |

---

## 6. Riesgos Identificados y Supuestos

### Riesgos Principales
1. **Resistencia a la Digitalización:** Preferencia por el cuaderno tradicional por hábito o desconfianza técnica.
   * *Mitigación:* Interfaz ultra-simplificada que imite la estructura mental del cuaderno.
2. **Temor a la Fiscalización Tributaria (SUNAT):** Percepción de que registrar datos de crédito expone sus ingresos a auditorías impositivas.
   * *Mitigación:* Garantía explícita de privacidad y aislamiento de datos; el sistema funciona como herramienta interna de gestión privada.
3. **Dependencia de WhatsApp Business API:** Cambios unilaterales en costos de mensajería o políticas de uso por parte de Meta.
   * *Mitigación:* Diseño de plantilla de mensajes optimizado para minimizar conversaciones tarifadas e integración con SMS/fallback.
4. **Sensibilidad de Datos de Deuda:** Fugas de información de saldos adeudados por vecinos que generen conflictos comunitarios.
   * *Mitigación:* Cifrado AES-256 en reposo y estricto aislamiento *multi-tenant*.

### Supuestos Clave
- La penetración de Yape y Plin en Lima Metropolitana continuará facilitando la adopción de cobranza digital.
- Los bodegueros cuentan con al menos un dispositivo smartphone Android operativo en la tienda capaz de ejecutar una PWA moderna.

---

## 7. Restricciones Conocidas

- **Normativa Legal:** Cumplimiento obligatorio con la Ley N.° 29733 de Protección de Datos Personales del Perú (Cifrado AES-256 en reposo, TLS 1.3 en tránsito).
- **Restricciones Hardware/SW:** Compatibilidad obligatoria con Android 10+ (navegadores basados en Chromium/Firefox con soporte de Service Workers y almacenamiento local PWA en dispositivos de 2GB RAM o superior).
- **Restricciones de Red:** Soporte para funcionamiento con conectividad intermitente (almacenamiento local temporal PWA y sincronización posterior).
- **Localización Peruana:**
  * **Moneda:** Soles peruanos (`PEN` / `S/`).
  * **Formato de Fechas:** `DD/MM/AAAA`.
  * **Zona Horaria:** `America/Lima` (UTC-5).
  * **Formato Numérico:** Punto (`.`) para decimales y coma (`,`) para separador de miles.