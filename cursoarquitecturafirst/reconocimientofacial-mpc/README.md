# Módulo Operativo y Control de Asistencia Omnicanal (MVP)

Marcación de asistencia con **reconocimiento facial y prueba de vida**, **geocerca GPS de 50 m**,
detección de fraude, **auditoría inmutable** y **derechos ARCO** (Ley N.° 29733), con integración
de relojes ZKTeco.

Stack: FastAPI · Streamlit · SQLite · Poetry · pytest · ruff · servidores MCP · RAG con Chroma.

## Puesta en marcha

```bash
poetry install
poetry run python scripts/create_db.py      # anota el PIN de demostración que muestra
poetry run uvicorn app.main:app --reload    # API en http://127.0.0.1:8000/docs
poetry run python scripts/issue_token.py    # enlace firmado del dashboard
poetry run streamlit run ui/streamlit_app.py
```

Abre el enlace que imprime `issue_token.py`. En la pestaña **Marcación en campo** usa el
supervisor `1`, el PIN anotado y el dispositivo `dev-sintetico-001`.

## Documentación

- `AGENTS.md`: comandos, reglas del proyecto y herramientas MCP.
- `docs/arquitectura.md`: diagramas C4, componentes y correspondencia con la arquitectura objetivo.
- `docs/adr/`: decisiones de arquitectura.
- `docs/trazabilidad.md`: qué regla de negocio está implementada, dónde y con qué prueba.
- `docs/requerimientos/` y `docs/prototipos/`: Spec Pack original (constitución, reglas, HU, UI).

Todos los datos son sintéticos (RN-015).
