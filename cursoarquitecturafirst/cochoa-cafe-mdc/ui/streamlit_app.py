"""Pantalla Streamlit de CaféDMC. Solo habla con los servicios por HTTP (nunca con SQLite).

Ejecutar (con los dos servicios levantados, ADR-0003):
    poetry run fastapi dev app/catalogo_main.py --port 8001
    poetry run fastapi dev app/main.py
    poetry run streamlit run ui/streamlit_app.py

URLs: CAFEDMC_API (Pedidos, por defecto http://127.0.0.1:8000) y
      CAFEDMC_CATALOGO (Catálogo, por defecto http://127.0.0.1:8001).
"""

import os
import uuid

import httpx
import streamlit as st

API = os.environ.get("CAFEDMC_API", "http://127.0.0.1:8000")
CATALOGO = os.environ.get("CAFEDMC_CATALOGO", "http://127.0.0.1:8001")
RUTAS_CATALOGO = ("/productos", "/categorias")  # el resto va al servicio Pedidos

# Solo para mostrar los botones adecuados; la API es la que valida (409 si no).
SIGUIENTES = {
    "pendiente": ["pagado", "anulado"],
    "pagado": ["entregado", "anulado"],
    "entregado": [],
    "anulado": [],
}
ESTADOS = list(SIGUIENTES)


# ============================================================
# Utilidades
# ============================================================


def soles(centimos: int) -> str:
    """1050 -> 'S/ 10.50'"""
    return f"S/ {centimos / 100:,.2f}"


def llamar(metodo: str, ruta: str, **kwargs) -> httpx.Response | None:
    """Llama al servicio que corresponde; si no responde, muestra el error y devuelve None."""
    if ruta.startswith(RUTAS_CATALOGO):
        base, comando = CATALOGO, "poetry run fastapi dev app/catalogo_main.py --port 8001"
    else:
        base, comando = API, "poetry run fastapi dev app/main.py"
    try:
        return httpx.request(metodo, f"{base}{ruta}", timeout=5, **kwargs)
    except httpx.HTTPError:
        mensaje = f"No se pudo conectar con {base}. ¿Está levantado? `{comando}`"
        if mensaje not in st.session_state.setdefault("_errores_mostrados", set()):
            st.session_state["_errores_mostrados"].add(mensaje)
            st.error(mensaje)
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
    # Misma clave mientras no haya respuesta: si la red falla y se reintenta, no se
    # duplica el pedido. Con cualquier respuesta, el siguiente pedido usa otra clave.
    clave = st.session_state.setdefault("clave_pedido", uuid.uuid4().hex)
    r = llamar(
        "POST", "/pedidos", json={"cliente_id": cliente_id, "items": items},
        headers={"Idempotency-Key": clave},
    )
    if r is None:
        return
    st.session_state["clave_pedido"] = uuid.uuid4().hex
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
# Pestaña: Mis pedidos
# ============================================================


def pestana_mis_pedidos() -> None:
    cliente_id = st.number_input("ID de cliente", min_value=1, step=1, key="mis_pedidos_id")
    if not st.button("Ver mis pedidos", key="ver_mis_pedidos"):
        return

    r = llamar("GET", f"/clientes/{cliente_id}")
    if r is None:
        return
    if r.status_code != 200:
        st.error(detalle_error(r))
        return
    cliente = r.json()

    r = llamar("GET", f"/clientes/{cliente_id}/pedidos")
    if r is None:
        return
    if r.status_code != 200:
        st.error(detalle_error(r))
        return
    pedidos = r.json()
    if not pedidos:
        st.info(f"{cliente['nombre']} aún no tiene pedidos.")
        return

    st.markdown(f"**{len(pedidos)} pedido(s) de {cliente['nombre']}**")
    for pedido in pedidos:
        with st.expander(f"#{pedido['id']} · {pedido['estado']} · {soles(pedido['total'])}"):
            st.caption(pedido["creado_en"])
            mostrar_items(pedido)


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
    st.caption("No incluye pedidos anulados.")


# ============================================================
# Página
# ============================================================


def main() -> None:
    st.set_page_config(page_title="CaféDMC", page_icon="☕", layout="wide")
    st.title("☕ CaféDMC")
    st.session_state["_errores_mostrados"] = set()  # se reinicia en cada recarga
    menu, nuevo, lista, mis_pedidos, reportes = st.tabs(
        ["Menú", "Nuevo pedido", "Pedidos", "Mis pedidos", "Más vendidos"]
    )
    with menu:
        pestana_menu()
    with nuevo:
        pestana_nuevo_pedido()
    with lista:
        pestana_pedidos()
    with mis_pedidos:
        pestana_mis_pedidos()
    with reportes:
        pestana_reportes()


main()
