# ADR 0001 — Stack tecnológico de CaféDMC

- **Estado:** Propuesto
- **Fecha:** 2026-12-06

## Contexto
- El equipo sabe Python.
- Cada alumno ejecuta el sistema en su laptop, sin Docker ni servicios externos.
- Los agentes de IA deben poder leer, probar y modificar el sistema con comandos simples.

## Decisión
Usar **Python 3.11+**, **Poetry** (package-mode = false) para las dependencias,
**FastAPI + Pydantic** para la API, **SQLite** como base de datos, **Streamlit**
para la pantalla, **pytest** para las pruebas y **ruff** para el estilo.

## Consecuencias
**+**
- Todo corre con `poetry install` y no hace falta instalar servidores aparte.
- SQLite es un solo archivo, viene incluido en Python y no requiere configuración.
- Pydantic valida los datos y FastAPI genera la documentación OpenAPI automáticamente.
- El `TestClient` de FastAPI facilita escribir una prueba por endpoint.
- Hay poco código y es explícito, así que un agente de IA lo entiende y modifica con facilidad.
- Streamlit permite hacer la pantalla en Python, sin HTML ni JavaScript.

**−**
- SQLite admite pocas escrituras concurrentes, lo que no sirve para producción con muchos usuarios.
- FastAPI no incluye ORM, migraciones ni panel de administración: hay que resolverlos a mano.
- Streamlit es limitado para interfaces complejas o con muchos usuarios.
- Pasar a producción requerirá un nuevo ADR (por ejemplo, para migrar a PostgreSQL).

## Alternativas consideradas
| Alternativa | Por qué no |
|---|---|
| **Django** (+ DRF) | Trae ORM, migraciones y panel de administración, pero es más pesado y tiene más convenciones implícitas que un alumno o un agente de IA debe aprender. Es más de lo que necesita un sistema de pedidos pequeño. |
| **PostgreSQL** | Es más robusto y escala mejor, pero exige instalar y configurar un servidor (o usar Docker) en cada laptop, lo que va contra el contexto. |
| Flask | Es ligero, pero no valida datos ni genera OpenAPI de forma nativa. |
| Frontend en React | Obliga a usar un segundo lenguaje y otras herramientas, y el equipo sabe Python. |
