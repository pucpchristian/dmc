"""Pantalla Streamlit de CaféDMC. Solo habla con la API por HTTP (nunca con SQLite).

Ejecutar (con la API levantada):
    poetry run fastapi dev app/main.py
    poetry run streamlit run ui/streamlit_app.py

La URL de la API se toma de CAFEDMC_API (por defecto http://127.0.0.1:8000).
"""

import os

import httpx
import streamlit as st

API = os.environ.get("CAFEDMC_API", "http://127.0.0.1:8000")

# Solo para mostrar los botones adecuados; la API es la que valida (409 si no).
SIGUIENTES = {
    "pendiente": ["en_preparacion", "cancelado"],
    "en_preparacion": ["listo", "cancelado"],
    "listo": ["entregado"],
    "entregado": [],
    "cancelado": [],
}
ESTADOS = list(SIGUIENTES)


# ============================================================
# Utilidades
# ============================================================


def soles(centimos: int) -> str:
    """1050 -> 'S/ 10.50'"""
    return f"S/ {centimos / 100:,.2f}"


def llamar(metodo: str, ruta: str, **kwargs) -> httpx.Response | None:
    """Llama a la API; si no responde, muestra el error y devuelve None."""
    try:
        return httpx.request(metodo, f"{API}{ruta}", timeout=5, **kwargs)
    except httpx.HTTPError:
        st.error(
            f"No se pudo conectar con la API en {API}. "
            "¿Está levantada? `poetry run fastapi dev app/main.py`"
        )
        return None


def detalle_error(r: httpx.Response) -> str:
    """Mensaje legible del error de la API (409/404 traen texto; 422, una lista).

    Algunos errores (p. ej. un 500 inesperado) no traen JSON: se muestra el texto.
    """
    try:
        detalle = r.json().get("detail", r.text)
    except ValueError:
        return f"Error {r.status_code} de la API: {r.text.strip()[:200] or 'sin detalle'}"
    if isinstance(detalle, list):
        return "; ".join(f"{'.'.join(map(str, e['loc'][1:]))}: {e['msg']}" for e in detalle)
    return str(detalle)


def obtener(ruta: str, **params) -> list[dict]:
    """GET a la API. Si falla, muestra el error (una sola vez) y devuelve []."""
    r = llamar("GET", ruta, params=params or None)
    if r is None:
        return []
    if r.status_code == 200:
        return r.json()
    mensaje = detalle_error(r)
    if mensaje not in st.session_state.setdefault("_errores_mostrados", set()):
        st.session_state["_errores_mostrados"].add(mensaje)
        st.error(mensaje)
    return []


# ============================================================
# Pestaña: Menú (historia 1)
# ============================================================


def pestana_menu() -> None:
    categorias = obtener("/categorias")
    opciones = {"Todas": None} | {c["nombre"]: c["id"] for c in categorias}
    elegida = st.selectbox("Categoría", list(opciones))

    productos = obtener("/productos", categoria_id=opciones[elegida]) if opciones[elegida] \
        else obtener("/productos")
    if not productos:
        st.info("No hay productos para mostrar.")
        return
    st.dataframe(
        [
            {"Producto": p["nombre"], "Categoría": p["categoria"],
             "Precio": soles(p["precio"]), "Stock": p["stock"]}
            for p in productos
        ],
        hide_index=True,
        use_container_width=True,
    )


# ============================================================
# Pestaña: Nuevo pedido (historias 2 y 3)
# ============================================================


def verificar_email() -> None:
    """Validación temprana: avisa apenas se escribe un email ya registrado."""
    email = st.session_state.get("email_nuevo", "").strip()
    st.session_state["aviso_email"] = None
    if email and obtener("/clientes", email=email):
        st.session_state["aviso_email"] = f"El email {email} ya está registrado."


def registrar_cliente() -> None:
    with st.expander("➕ Registrar cliente nuevo"):
        nombre = st.text_input("Nombre", key="nombre_nuevo")
        st.text_input("Email (opcional)", key="email_nuevo", on_change=verificar_email)
        if aviso := st.session_state.get("aviso_email"):
            st.warning(aviso)
        if st.button("Registrar cliente"):
            r = llamar("POST", "/clientes", json={
                "nombre": nombre, "email": st.session_state.get("email_nuevo") or None,
            })
            if r is None:
                return
            if r.status_code == 201:
                st.session_state["cliente_id"] = r.json()["id"]
                st.success(f"Cliente {r.json()['nombre']} registrado.")
            else:  # los datos escritos se conservan para corregir solo lo necesario
                st.error(detalle_error(r))


def pestana_nuevo_pedido() -> None:
    registrar_cliente()

    clientes = obtener("/clientes")
    if not clientes:
        st.info("Registra un cliente para poder hacer pedidos.")
        return
    ids = [c["id"] for c in clientes]
    nombres = {c["id"]: f"{c['nombre']} ({c['email'] or 'sin email'})" for c in clientes}
    preseleccion = st.session_state.get("cliente_id")
    cliente_id = st.selectbox(
        "Cliente", ids, format_func=nombres.get,
        index=ids.index(preseleccion) if preseleccion in ids else 0,
    )

    productos = obtener("/productos")
    with st.form("pedido", clear_on_submit=True):
        st.write("Cantidades (deja en 0 lo que no se pide):")
        cantidades = {}
        for p in productos:
            cantidades[p["id"]] = st.number_input(
                f"{p['nombre']} — {soles(p['precio'])} (stock {p['stock']})",
                min_value=0, step=1, key=f"cant_{p['id']}",
            )
        enviado = st.form_submit_button("Confirmar pedido")

    if not enviado:
        return
    items = [{"producto_id": pid, "cantidad": c} for pid, c in cantidades.items() if c > 0]
    if not items:
        st.warning("Elige al menos un producto.")
        return
    r = llamar("POST", "/pedidos", json={"cliente_id": cliente_id, "items": items})
    if r is None:
        return
    if r.status_code == 201:
        pedido = r.json()
        st.success(f"Pedido #{pedido['id']} registrado. Total: {soles(pedido['total'])}")
        mostrar_items(pedido)
    else:
        st.error(detalle_error(r))


# ============================================================
# Pestaña: Pedidos
# ============================================================


def mostrar_items(pedido: dict) -> None:
    st.dataframe(
        [
            {"Producto": i["nombre"], "Cantidad": i["cantidad"],
             "Precio": soles(i["precio_unitario"]), "Subtotal": soles(i["subtotal"])}
            for i in pedido["items"]
        ],
        hide_index=True,
        use_container_width=True,
    )


def pestana_pedidos() -> None:
    filtro = st.selectbox("Estado", ["Todos", *ESTADOS])
    pedidos = obtener("/pedidos", estado=filtro) if filtro != "Todos" else obtener("/pedidos")
    if not pedidos:
        st.info("No hay pedidos.")
        return

    for pedido in pedidos:
        titulo = f"#{pedido['id']} · {pedido['estado']} · {soles(pedido['total'])}"
        with st.expander(titulo):
            st.caption(f"Cliente {pedido['cliente_id']} · {pedido['creado_en']}")
            mostrar_items(pedido)
            siguientes = SIGUIENTES[pedido["estado"]]
            for col, estado in zip(st.columns(max(len(siguientes), 1)), siguientes):
                if col.button(f"→ {estado}", key=f"{pedido['id']}_{estado}"):
                    r = llamar("PATCH", f"/pedidos/{pedido['id']}/estado",
                               json={"estado": estado})
                    if r is not None and r.status_code == 200:
                        st.rerun()
                    elif r is not None:
                        st.error(detalle_error(r))


# ============================================================
# Pestaña: Más vendidos (historia 4)
# ============================================================


def pestana_reportes() -> None:
    limite = st.slider("Cuántos productos mostrar", 1, 20, 5)
    ranking = obtener("/reportes/mas-vendidos", limite=limite)
    if not ranking:
        st.info("Aún no hay ventas.")
        return
    st.bar_chart(
        {p["nombre"]: p["cantidad_vendida"] for p in ranking},
        x_label="Producto", y_label="Unidades vendidas", horizontal=True,
    )
    st.caption("No incluye pedidos cancelados.")


# ============================================================
# Página
# ============================================================


def main() -> None:
    st.set_page_config(page_title="CaféDMC", page_icon="☕", layout="wide")
    st.title("☕ CaféDMC")
    st.session_state["_errores_mostrados"] = set()  # se reinicia en cada recarga
    menu, nuevo, lista, reportes = st.tabs(["Menú", "Nuevo pedido", "Pedidos", "Más vendidos"])
    with menu:
        pestana_menu()
    with nuevo:
        pestana_nuevo_pedido()
    with lista:
        pestana_pedidos()
    with reportes:
        pestana_reportes()


main()
