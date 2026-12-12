# ADR 0003 — Catálogo como servicio independiente

- **Estado:** Aceptado (reemplaza parcialmente a [ADR 0002](0002-estilo-arquitectura.md))
- **Fecha:** 2026-12-10

## Contexto
- El [ADR 0002](0002-estilo-arquitectura.md) eligió un monolito modular. Pedidos llamaba
  en el mismo proceso a las funciones de Catálogo para precio, nombre y stock, y guardaba
  pedido y stock en **una sola transacción**.
- Como ejercicio del curso, se extrae el Catálogo a un proceso propio para medir qué
  cuesta pasar de módulos a servicios.
- Ninguna de las condiciones de cambio del ADR 0002 se cumple: no hay picos de carga
  distintos, ni equipos separados, ni otra tecnología. **La motivación es didáctica,
  no una necesidad del negocio.**

## Decisión
- **Catálogo** corre aparte: `app/catalogo_main.py`, en el **puerto 8001**. Expone el menú
  (`/categorias`, `/productos`) y una API interna de stock: `POST /stock/descontar`, que
  descuenta todo o nada y devuelve los precios, y `POST /stock/reponer`.
- **Pedidos** (`app/main.py`, puerto 8000) ya no importa `app.catalogo` ni lee la tabla
  `productos`. Pide precio, nombre y stock **por HTTP** (`app/catalogo_cliente.py`). La URL
  se toma de `CAFEDMC_CATALOGO`.
- **Sin transacción común**, cada paso se confirma por separado y se **compensa** si falla
  el siguiente:
  - Crear pedido: Catálogo descuenta → Pedidos guarda. Si falla el guardado, se repone el stock.
  - Anular: Pedidos cambia el estado (solo si sigue siendo el leído) → Catálogo repone. Si el
    Catálogo no responde, el pedido vuelve a su estado anterior y se responde 503.
- **Idempotencia** (agregada el mismo día tras analizar los fallos):
  - Cada movimiento de stock lleva una cabecera `Idempotency-Key` y el Catálogo lo
    registra en `movimientos_stock`, **en la misma transacción** que cambia el stock. Una
    clave repetida devuelve el resultado guardado sin tocar el stock.
  - La compensación de un pedido es `POST /stock/revertir/{clave}`: deshace *ese* descuento
    una sola vez. Si llega antes que el descuento, lo bloquea.
  - Pedidos **reintenta** las llamadas de stock (2 reintentos) con la misma clave.
  - `POST /pedidos` acepta `Idempotency-Key`, se guarda en `pedidos.clave_idempotencia`, y
    la pantalla la envía.
- Si el Catálogo está caído, Pedidos responde **503** con un mensaje, no un 500.
- **Ambos servicios siguen usando el mismo archivo SQLite.** Nunca se llama al Catálogo con
  una transacción de Pedidos abierta: los dos escriben en el mismo archivo y se bloquearían
  mutuamente hasta agotar el tiempo de espera.

## Consecuencias

**+ Lo que ganamos**
- **Límite real entre contextos.** Pedidos no puede usar los detalles internos del Catálogo,
  y unas pruebas (`test_servicios.py`) verifican que no lo importa ni lee su tabla. En el
  monolito, ese límite dependía solo de la disciplina del equipo.
- **Despliegue y escalado separados.** El Catálogo se puede reiniciar, actualizar o
  replicar sin tocar Pedidos.
- **Contrato explícito.** El menú y el stock tienen una API documentada (`/docs` en el 8001)
  que podría usar otro cliente, por ejemplo una app móvil.
- **Corregimos una carrera de datos al rediseñar.** Anular ahora usa
  `UPDATE ... WHERE estado = <leído>`, y dos anulaciones simultáneas ya no reponen el stock
  dos veces. Era el riesgo #1 de la revisión del 2026-12-10.

**− Lo que perdimos**
- **Atomicidad y aislamiento.** Antes había una sola transacción ACID; ahora hay pasos
  confirmados por separado y compensaciones. Estado de cada escenario de fallo:

  | # | Escenario | Sin idempotencia | Con idempotencia |
  |---|---|---|---|
  | 1 | El Catálogo rechaza (sin stock / no existe) | ✅ no pasa nada | ✅ |
  | 2 | Falla guardar el pedido | ✅ se repone | ✅ se revierte ese descuento |
  | 3 | Falla guardar **y** el Catálogo cae antes de compensar | ❌ stock perdido | ❌ **sigue igual**: hay que reintentar más tarde (no hay *outbox*) |
  | 4 | El Catálogo descontó pero se perdió la respuesta | ❌ stock perdido | ✅ el reintento recibe el resultado guardado |
  | 5 | El usuario repite `POST /pedidos` | ❌ doble pedido y doble descuento | ✅ mismo pedido (con `Idempotency-Key`) |
  | 6 | Pedidos se cae entre descontar y guardar | ❌ stock perdido | ❌ **sigue igual**: haría falta una reserva con expiración |
  | 7 | Otro cliente ve el stock entre los pasos | ❌ sin aislamiento | ❌ **sigue igual** (inherente a no tener transacción común) |
  | 8 | Anular: el Catálogo repuso pero se perdió la respuesta | ❌ reposición doble al anular de nuevo | ✅ clave fija por pedido |

  Con la idempotencia, los **reintentos son seguros**. Lo que sigue faltando es *quién*
  reintenta cuando el proceso cae o el Catálogo no vuelve (casos 3 y 6). La siguiente
  mitigación sería una reserva con expiración (*Try-Confirm-Cancel*) o un *outbox* con
  reintentos.
- **Rendimiento: llamadas por red.** Medido con los datos de prueba (con caché de productos
  por petición):

  | Operación | Llamadas HTTP al Catálogo |
  |---|---|
  | `POST /pedidos` con 2 productos | 3 |
  | `GET /pedidos` (6 pedidos, 9 ítems) | 7, una por producto distinto |
  | `GET /reportes/mas-vendidos` | 5 |
  | `PATCH .../estado` → anulado | 3 |

  En el monolito eran 0 llamadas de red. `GET /pedidos` crece con el número de productos
  distintos.
- **Disponibilidad.** Pedidos depende de que el Catálogo esté levantado: si cae, no se
  pueden crear, listar ni anular pedidos (503).
- **Operación más compleja.** Hay que levantar dos procesos más la pantalla. Además, la
  pantalla conoce dos URLs (`CAFEDMC_API` y `CAFEDMC_CATALOGO`) y el código suma
  compensaciones y un cliente HTTP.
- **Pruebas más complejas.** Hizo falta `tests/conftest.py`, que redirige las llamadas HTTP
  al Catálogo dentro del mismo proceso; un transporte que simula respuestas perdidas; y la
  pantalla ahora se prueba con dos servidores.
- **Más estado que mantener.** La tabla `movimientos_stock` crece con cada operación y no
  tiene limpieza. Hay una columna nueva en `pedidos`, y la clave de idempotencia es parte
  del contrato de la API.
- **Independencia incompleta.** La base sigue siendo compartida, y la FK
  `items_pedido → productos` aún cruza servicios. Separar los datos de verdad exigiría una
  base por servicio y eliminar esa FK.

## Alternativas consideradas
| Alternativa | Por qué no |
|---|---|
| Mantener el monolito modular (ADR 0002) | Es lo técnicamente recomendable con la carga actual; se descarta solo por el objetivo didáctico del ejercicio. |
| Una base por servicio | Más fiel a los microservicios, pero obliga a quitar la FK y a duplicar datos. Queda como siguiente paso, en un ADR aparte, si se mantiene esta línea. |
| Mensajería asíncrona (cola de eventos) en vez de HTTP | Daría consistencia eventual y tolerancia a caídas, pero requiere un broker: va contra el contexto del ADR 0001 (sin Docker ni servicios externos). |
| Guardar el nombre del producto en `items_pedido` | Evitaría las llamadas al listar pedidos, porque el nombre quedaría fijo, como ya se hace con el precio. Es una mejora pendiente de bajo costo que requiere cambiar el esquema. |

## Cuándo revertir
Volver al monolito modular si las compensaciones fallidas o las caídas del Catálogo causan
inconsistencias de stock en la práctica, o si la latencia de `GET /pedidos` se vuelve
perceptible. Mientras la motivación siga siendo didáctica, el monolito es la opción más
simple y robusta.
