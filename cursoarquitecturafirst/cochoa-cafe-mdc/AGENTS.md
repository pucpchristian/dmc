# AGENTS.md — CaféDMC

## 1. Qué es el sistema
Sistema de pedidos de una cafetería: API en FastAPI, pantalla en Streamlit y base SQLite.
Proyecto gestionado con Poetry en modo sin paquete (package-mode = false).

## 2. Comandos (ejecutar desde la raíz del proyecto)
- Instalar dependencias: `poetry install`
- Pruebas: `poetry run pytest -q`
- Estilo: `poetry run ruff check .`

## 3. Arquitectura
- `app/`      código de la aplicación (API FastAPI y pantalla Streamlit)
- `tests/`    pruebas automatizadas con pytest
- `scripts/`  scripts de apoyo (inicializar datos, tareas puntuales)
- `db/`       esquema y archivos de la base SQLite
- `docs/adr/` registros de decisiones de arquitectura (ADR)

## 4. Reglas
- Agrega dependencias solo con `poetry add` (y `poetry add --group dev` para
  herramientas de desarrollo). No edites `pyproject.toml` a mano ni uses `pip install`.
- Todo SQL va parametrizado (`?` con sqlite3). Nunca armes consultas
  concatenando texto ni con f-strings.
- Cada endpoint de la API tiene al menos una prueba en `tests/`.
- No leas, abras ni muestres `.env` ni nada dentro de `data/`.
- Antes de dar algo por terminado, deben pasar las pruebas y el estilo.
