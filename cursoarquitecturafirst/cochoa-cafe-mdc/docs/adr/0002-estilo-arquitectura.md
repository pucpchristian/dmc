# ADR 0002 — Estilo de arquitectura: monolito modular

- **Estado:** Aceptado · reemplazado parcialmente por [ADR 0003](0003-catalogo-servicio-independiente.md) (Catálogo como servicio independiente)
- **Fecha:** 2026-12-07

## Contexto
- CaféDMC tiene dos contextos: **Catálogo** y **Pedidos** (ver [arquitectura](../arquitectura.md)).
- Cada alumno lo ejecuta en su laptop, sin Docker (ver [ADR 0001](0001-stack.md)).
- El volumen de uso es bajo: una cafetería y un equipo pequeño.
- Los agentes de IA deben poder leer, probar y modificar el sistema con comandos simples.

## Decisión
CaféDMC empieza como **monolito modular**: un solo proceso FastAPI y una sola
base SQLite, con un módulo por contexto (`app/catalogo/`, `app/pedidos/`).
- Cada módulo expone una interfaz pública; los demás módulos no usan sus detalles internos.
- Cada contexto es dueño de sus tablas; el otro contexto no las escribe directamente.

## Consecuencias
**+**
- Un solo comando para levantar y otro para probar (`poetry run pytest -q`).
- Sin red entre contextos: no hay latencia, reintentos ni fallos parciales.
- Las transacciones son simples; por ejemplo, crear un pedido y descontar stock en una sola operación.
- Un agente de IA ve todo el sistema en un solo repositorio y en un solo proceso.
- Los límites entre módulos dejan la puerta abierta a separar servicios más adelante.

**−**
- Todo se despliega junto: un error en un módulo puede tumbar todo el proceso.
- No se puede escalar un contexto por separado.
- Los límites entre módulos dependen de la disciplina del equipo, no de la red.

## Alternativas consideradas
| Alternativa | Por qué no (por ahora) |
|---|---|
| **Microservicios** (un proceso por contexto) | Varios procesos, puertos y bases de datos que levantar en cada laptop; comunicación por HTTP con fallos parciales; consistencia eventual entre pedido y stock; más difícil de probar y de entender para alumnos y agentes. Es demasiado costo para dos contextos pequeños. |
| Monolito sin módulos | Más simple al inicio, pero los contextos se mezclan y luego separarlos cuesta mucho. |

## Cuándo cambiaríamos de decisión
Evaluar extraer un contexto a un servicio propio (nuevo ADR) si ocurre **alguno** de estos casos:
- Un contexto necesita escalar distinto al otro; por ejemplo, picos de pedidos que no afectan al catálogo.
- Equipos distintos se encargan de cada contexto y necesitan desplegar por separado.
- Un contexto necesita otra tecnología o tiene otros requisitos de disponibilidad.
- Los fallos de un módulo afectan a todo el sistema de forma repetida.
- SQLite deja de ser suficiente y la migración a otra base de datos es una oportunidad para separar los datos por contexto.

Mientras ninguna de estas condiciones se cumpla, se mantiene el monolito modular.
