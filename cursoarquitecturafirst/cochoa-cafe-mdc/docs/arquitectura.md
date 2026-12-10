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

## 3. Componentes de la API (C4 nivel 3)

Monolito modular (ver [ADR 0002](adr/0002-estilo-arquitectura.md)): cada contexto
tiene las mismas cuatro capas y la petición siempre fluye en un solo sentido.

```mermaid
flowchart LR
    cliente_http["Pantalla Streamlit<br/>o Agente IA"]
    db[("SQLite")]

    subgraph api["API FastAPI"]
        main["main.py<br/>App y routers"]
        conexion["db.py<br/>Conexión SQLite"]

        subgraph ctx_catalogo["Contexto Catálogo"]
            r_cat["Router<br/>/productos"]
            m_cat["Modelos Pydantic<br/>Producto"]
            s_cat["Servicio<br/>Reglas de stock"]
            d_cat["Repositorio<br/>SQL parametrizado"]
        end

        subgraph ctx_pedidos["Contexto Pedidos"]
            r_ped["Router<br/>/pedidos"]
            m_ped["Modelos Pydantic<br/>Pedido, Ítem"]
            s_ped["Servicio<br/>Transiciones de estado"]
            d_ped["Repositorio<br/>SQL parametrizado"]
        end
    end

    cliente_http -- "HTTP/JSON" --> main
    main --> r_cat
    main --> r_ped

    r_cat -- "Valida con" --> m_cat
    r_cat -- "Llama" --> s_cat
    s_cat -- "Usa" --> d_cat

    r_ped -- "Valida con" --> m_ped
    r_ped -- "Llama" --> s_ped
    s_ped -- "Usa" --> d_ped
    s_ped -- "Consulta y descuenta stock" --> s_cat

    d_cat --> conexion
    d_ped --> conexion
    conexion -- "SQL" --> db
```

| Componente | Responsabilidad | No debe |
|---|---|---|
| Router | Recibe la petición HTTP, valida con Pydantic y devuelve la respuesta | Contener reglas de negocio ni SQL |
| Modelos Pydantic | Definen la entrada y salida de cada endpoint | Acceder a la base de datos |
| Servicio | Aplica las reglas de negocio (stock ≥ 0, transiciones de estado) | Conocer HTTP ni escribir SQL |
| Repositorio | Lee y escribe sus propias tablas con SQL parametrizado | Tocar tablas del otro contexto |

**Regla entre contextos:** Pedidos solo habla con Catálogo a través de su servicio,
nunca leyendo o escribiendo directamente sus tablas.
