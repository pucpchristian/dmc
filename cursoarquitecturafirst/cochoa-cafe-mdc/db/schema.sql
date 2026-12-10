-- Esquema SQLite de CaféDMC
-- Importante: SQLite no aplica claves foráneas por defecto.
-- Cada conexión debe ejecutar: PRAGMA foreign_keys = ON;
-- Dinero en céntimos (INTEGER) para evitar errores de redondeo.

-- ============================================================
-- Contexto Catálogo
-- ============================================================

CREATE TABLE IF NOT EXISTS categorias (
    id      INTEGER PRIMARY KEY,
    nombre  TEXT    NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS productos (
    id               INTEGER PRIMARY KEY,
    categoria_id     INTEGER NOT NULL REFERENCES categorias (id) ON DELETE RESTRICT,
    nombre           TEXT    NOT NULL UNIQUE,
    precio  INTEGER NOT NULL CHECK (precio > 0),
    stock            INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    activo           INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1))
);

CREATE INDEX IF NOT EXISTS ix_productos_categoria ON productos (categoria_id);

-- ============================================================
-- Contexto Pedidos
-- ============================================================

CREATE TABLE IF NOT EXISTS clientes (
    id         INTEGER PRIMARY KEY,
    nombre     TEXT    NOT NULL,
    -- Opcional pero único; varios clientes pueden no tener email (NULL).
    email      TEXT    UNIQUE COLLATE NOCASE CHECK (email <> ''),
    creado_en  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS pedidos (
    id              INTEGER PRIMARY KEY,
    cliente_id      INTEGER NOT NULL REFERENCES clientes (id) ON DELETE RESTRICT,
    estado          TEXT    NOT NULL DEFAULT 'pendiente'
                    CHECK (estado IN ('pendiente', 'en_preparacion', 'listo',
                                      'entregado', 'cancelado')),
    total  INTEGER NOT NULL CHECK (total >= 0),
    creado_en       TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS ix_pedidos_cliente ON pedidos (cliente_id);
CREATE INDEX IF NOT EXISTS ix_pedidos_estado  ON pedidos (estado);

CREATE TABLE IF NOT EXISTS items_pedido (
    id                        INTEGER PRIMARY KEY,
    pedido_id                 INTEGER NOT NULL REFERENCES pedidos (id) ON DELETE CASCADE,
    -- Única FK entre contextos; Pedidos modifica stock solo vía el servicio de Catálogo.
    producto_id               INTEGER NOT NULL REFERENCES productos (id) ON DELETE RESTRICT,
    cantidad                  INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario  INTEGER NOT NULL CHECK (precio_unitario > 0),
    UNIQUE (pedido_id, producto_id)
);

CREATE INDEX IF NOT EXISTS ix_items_pedido_producto ON items_pedido (producto_id);
