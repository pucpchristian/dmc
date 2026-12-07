# Arquitectura de CaféDMC

Ver la decisión de stack en [ADR 0001](adr/0001-stack.md).

## 1. Contexto (C4 nivel 1)

```mermaid
flowchart LR
    cliente["👤 Cliente<br/>de la cafetería"]
    dev["👤 Desarrollador"]
    agente["🤖 Agente IA"]
    sistema["☕ CaféDMC<br/>Sistema de pedidos"]

    cliente -- "Ve menú y hace pedidos" --> sistema
    dev -- "Desarrolla y prueba" --> sistema
    dev -- "Da instrucciones" --> agente
    agente -- "Lee, prueba y modifica" --> sistema
```

## 2. Contenedores (C4 nivel 2)

```mermaid
flowchart LR
    cliente["👤 Cliente"]
    agente["🤖 Agente IA"]

    subgraph cafedmc["☕ CaféDMC"]
        ui["Pantalla<br/>Streamlit"]
        subgraph api["API FastAPI"]
            catalogo["Catálogo"]
            pedidos["Pedidos"]
        end
        db[("SQLite")]
        mcp["Servidores<br/>MCP"]
    end

    cliente -- "Usa" --> ui
    ui -- "HTTP/JSON" --> catalogo
    ui -- "HTTP/JSON" --> pedidos
    catalogo -- "SQL" --> db
    pedidos -- "SQL" --> db

    agente -- "Consulta" --> mcp
    mcp -. "Solo lectura" .-> db
    agente -- "Escrituras<br/>HTTP/JSON" --> api
```

**Reglas clave**
- Solo la API escribe en SQLite. El agente IA escribe siempre a través de la API, que valida los datos.
- Los servidores MCP abren SQLite en modo solo lectura.
- Catálogo y Pedidos son contextos separados dentro de la misma API.
