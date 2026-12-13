# ADR 0001: Stack tecnológico del MVP

## Estado
Propuesto.

## Fecha
2026-12-12.

## Contexto
La arquitectura objetivo (`docs/requerimientos/07-arquitecture.md`) usa NestJS, PostgreSQL con PostGIS, Redis/BullMQ, un KMS en la nube y una App móvil nativa. Para el trabajo final, cada alumno ejecuta el sistema en su laptop, sin Docker, y los agentes de IA deben poder leer, probar y modificar el sistema. Se necesita demostrar las reglas de negocio críticas (prueba de vida, geocerca, anti-fraude, auditoría inmutable, ARCO) sin montar esa infraestructura.

## Decisión
Usar Python 3.11+, Poetry, FastAPI con Pydantic, SQLite, Streamlit, pytest y ruff. La App móvil se reemplaza por un simulador en Streamlit que envía a la API el mismo contrato que enviaría el SDK biométrico del dispositivo (`liveness`, `client_match_score`, `gps`, `integrity`). La cola asíncrona de ZKTeco se reemplaza por `BackgroundTasks` de FastAPI.

## Consecuencias (+/−)
- **+** Un solo lenguaje y herramientas accesibles; todo corre con `poetry install`.
- **+** Las reglas de negocio viven en funciones puras (`geofence.py`, `biometrics.py`) fáciles de probar y de portar.
- **+** SQLite evita instalar un servidor de base de datos.
- **−** No hay captura facial real: la extracción del vector y la prueba de vida ocurren en el dispositivo (fuera del MVP).
- **−** SQLite y `BackgroundTasks` no alcanzan los 500 RPS de RNF-003; el endpoint ZKTeco demuestra el contrato (413, 429, desduplicación), no la capacidad.
- **−** Las distancias se calculan en Python en lugar de PostGIS.

## Alternativas consideradas
- **Stack objetivo (NestJS + PostgreSQL + Redis):** fiel a la arquitectura, pero exige Docker o instalar tres servidores y sale del stack del curso.
- **Django:** ofrece administración integrada, pero añade estructura que no hace falta para una API y una pantalla Streamlit.
