# AGENTS.md — CaféDMC

## 1. Qué es el sistema
Sistema de pedidos de una cafetería: API en FastAPI, pantalla en Streamlit y base SQLite.
Proyecto gestionado con Poetry en modo sin paquete (package-mode = false).

## 2. Comandos (ejecutar desde la raíz del proyecto)
- Instalar dependencias: `poetry install`
- Pruebas: `poetry run pytest -q`
- Estilo: `poetry run ruff check .`
- Crear base con datos de prueba: `poetry run python scripts/crear_db.py` (`--reset` la recrea)
- Servicios (ADR-0003): `poetry run fastapi dev app/catalogo_main.py --port 8001` y `poetry run fastapi dev app/main.py`

## 3. Arquitectura
- `app/`      código de la aplicación (API FastAPI y pantalla Streamlit)
- `tests/`    pruebas automatizadas con pytest
- `scripts/`  scripts de apoyo (inicializar datos, tareas puntuales)
- `db/`       esquema y archivos de la base SQLite
- `docs/adr/` registros de decisiones de arquitectura (ADR)

## 4. Reglas
- Agrega dependencias solo con `poetry add` (y `poetry add --group dev` para
  herramientas de desarrollo). No edites `pyproject.toml` a mano ni uses `pip install`.
- Todo comando o script de Python se ejecuta con `poetry run`, nunca con `python` directo.
- Todo SQL va parametrizado (`?` con sqlite3). Nunca armes consultas
  concatenando texto ni con f-strings.
- Cada endpoint de la API tiene al menos una prueba en `tests/`.
- La API rechaza transiciones de estado inválidas (ver Glosario) y cada una tiene prueba.
- No leas, abras ni muestres `.env` ni nada dentro de `data/`.
- Antes de dar algo por terminado, deben pasar las pruebas y el estilo.

## 5. Glosario
- **Cliente:** persona que hace un pedido en la cafetería.
- **Pedido:** solicitud de un cliente con uno o más ítems; tiene un estado.
- **Ítem:** producto del catálogo dentro de un pedido, con cantidad y precio unitario.
- **Stock:** unidades disponibles de un producto; no puede ser negativo.
- **Estado del pedido:** `pendiente` → `pagado` → `entregado`; `anulado` solo desde
  `pendiente` o `pagado` (devuelve el stock). Ninguna otra transición es válida.
