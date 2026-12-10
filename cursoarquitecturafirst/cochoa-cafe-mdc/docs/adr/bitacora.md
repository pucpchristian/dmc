# Bitácora de evidencias · <tu nombre>

## Sesión 1 · <2026-12-07 00:11142>
- Captura: `poetry run python --version` y `poetry env info --path`
- Captura: el agente responde el comando de pruebas
- Captura: diagrama de contenedores renderizado
- Error que tuve y cómo lo resolví:
- Qué corregí de lo que propuso el agente:

## Sesión 2 · 2026-12-10 · Códigos HTTP de `POST /pedidos` y qué capa responde

Datos de prueba de `scripts/crear_db.py`: Latte = id 4 (S/ 11.00), Torta de chocolate = id 8
(stock 19). Pegar cada *Body* en `/docs` → `POST /pedidos` → *Try it out* → *Execute*.

| Código | Body enviado | Respuesta | Capa que respondió |
|---|---|---|---|
| **201** | `{"cliente_id":1,"items":[{"producto_id":4,"cantidad":2}]}` | Pedido `pendiente`, `total: 2200` | Todas: Pydantic valida → servicio descuenta stock y calcula total → SQLite guarda (commit) → router responde |
| **404** | `{"cliente_id":1,"items":[{"producto_id":999,"cantidad":1}]}` | `"El producto 999 no existe"` | **Servicio** (`catalogo.obtener_producto` lanza `ProductoNoEncontrado`); el router lo traduce a 404 |
| **409** | `{"cliente_id":1,"items":[{"producto_id":4,"cantidad":1},{"producto_id":8,"cantidad":20}]}` | `"Stock insuficiente para el producto 8: pedido 20, disponible 19"` | **Servicio + base de datos** (`catalogo.descontar_stock`: el `UPDATE ... WHERE stock >= ?` no actualiza ninguna fila → `StockInsuficiente`); el router lo traduce a 409 |
| **422** | `{"cliente_id":1,"items":[{"producto_id":4,"cantidad":0}]}` | `"Input should be greater than 0"` en `body.items.0.cantidad` | **FastAPI/Pydantic** (`ItemCrear.cantidad = Field(gt=0)`); nuestro código no llega a ejecutarse |

- Captura 201: <pegar captura de /docs>
- Captura 404: <pegar captura de /docs>
- Captura 409: <pegar captura de /docs>
- Captura 422: <pegar captura de /docs>

**Qué aprendí**
- **Cada capa detiene un tipo de error:** Pydantic, la *forma* de los datos (422, antes de tocar la
  base); el servicio, las *reglas de negocio* (404, 409); y la base de datos, la *garantía final*
  (el `CHECK (stock >= 0)` es una red de seguridad que aquí no llegó a usarse).
- **El 409 no deja nada a medias:** el Latte (stock 77) se descontó primero, la Torta falló y el
  Latte volvió a 77. Toda la operación es una sola transacción con rollback.
- **El orden de las capas importa:** al pedir 500 Tortas para provocar el 409 obtuve un **422**,
  porque Pydantic limita cada ítem a 100 unidades (`le=100`) y rechaza el pedido antes de que el
  servicio mire el stock. Para el 409 hay que pedir más que el stock, pero ≤ 100.