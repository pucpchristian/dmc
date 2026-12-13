"""Pantalla del Módulo de Asistencia Omnicanal. Consume la API (no toca la base directamente).

Pestañas (docs/requerimientos/09-ui-spec.md):
  - Mapa de monitoreo (P-004): acceso por enlace con token firmado, sin usuario/contraseña.
  - Marcación en campo (P-001…P-003): simulador de la App del supervisor.
  - Trabajadores y ARCO (P-005): consentimiento y solicitudes ARCO con verificación de identidad.
  - Auditoría (PRINCIPIO-009): últimos eventos del log inmutable.
"""
import os
from datetime import UTC, date, datetime, time, timedelta, timezone

import httpx
import pydeck as pdk
import streamlit as st

API = os.environ.get("FACIAL_API", "http://127.0.0.1:8000")
LIMA = timezone(timedelta(hours=-5))
PIN_RGB = {"GREEN": [21, 128, 61], "RED": [185, 28, 28], "AMBER": [180, 83, 9]}
GEOFENCE_LABEL = {"INSIDE_GEOFENCE": "Dentro", "OUTSIDE_GEOFENCE": "Fuera", "UNCERTAIN_GEOLOCATION": "Incierta"}

st.set_page_config(page_title="Asistencia Omnicanal", page_icon="📍", layout="wide")
st.markdown("""
<style>
    .block-container { max-width: 1250px; padding-top: 2.5rem; padding-bottom: 4rem; }
    .app-header { border-bottom: 1px solid #E2E8F0; padding-bottom: 1.2rem; margin-bottom: 1.5rem; }
    .app-brand { color: #1E40AF; font-size: .8rem; font-weight: 800; letter-spacing: .12em; }
    .app-header h1 { color: #0F172A; font-size: clamp(2rem, 4vw, 2.8rem); letter-spacing: -.04em; margin: .3rem 0; padding: 0; }
    .app-header p { color: #475569; margin: 0; }
    .section-label { color: #1E40AF; font-size: .75rem; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; }
    .badge { border-radius: 6px; padding: .15rem .5rem; font-size: .75rem; font-weight: 700; }
    div[data-testid="stForm"] { border: 1px solid #E2E8F0; border-radius: 10px; background: #FFFFFF; }
    div[data-testid="stFormSubmitButton"] button { background: #1E40AF; color: white; border: 0; min-height: 3rem; font-weight: 700; }
</style>
<div class="app-header">
    <div class="app-brand">MÓDULO OPERATIVO · ASISTENCIA OMNICANAL</div>
    <h1>Marcación facial con geocerca de 50 m</h1>
    <p>Prueba de vida, anti-fraude, auditoría inmutable y cumplimiento de la Ley N.° 29733.</p>
</div>
""", unsafe_allow_html=True)


# --- Comunicación con la API -------------------------------------------------------------------
def _answer(response: httpx.Response) -> tuple[int, object]:
    try:
        return response.status_code, response.json()
    except ValueError:
        return response.status_code, None


def api_get(path: str, token: str | None = None, params: dict | None = None) -> tuple[int | None, object]:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        return _answer(httpx.get(f"{API}{path}", params=params, headers=headers, timeout=10))
    except httpx.RequestError:
        return None, None


def api_post(path: str, body: dict, headers: dict | None = None) -> tuple[int | None, object]:
    try:
        return _answer(httpx.post(f"{API}{path}", json=body, headers=headers or {}, timeout=10))
    except httpx.RequestError:
        return None, None


def show_error(status: int | None, body: object, context: str) -> None:
    if status is None:
        st.error(f"No se pudo conectar con la API en {API} al {context}. Comprueba que uvicorn esté en ejecución.")
        return
    detail = body.get("detail") if isinstance(body, dict) else None
    if isinstance(detail, list):  # errores de validación de FastAPI
        detail = "; ".join(str(d.get("msg", d)) for d in detail)
    st.error(f"Error HTTP {status} al {context}: {detail or 'respuesta inesperada de la API'}")


def lima_time(iso: str) -> str:
    """Formato peruano DD/MM/AAAA HH:MM:SS en UTC-5 (09-ui-spec §4.4)."""
    return datetime.fromisoformat(iso).astimezone(LIMA).strftime("%d/%m/%Y %H:%M:%S")


# --- Token del Administrador (PRINCIPIO-002: sin usuario/contraseña) -------------------------
with st.sidebar:
    st.markdown('<div class="section-label">Acceso de administración</div>', unsafe_allow_html=True)
    pasted = st.text_input("Token de sesión", type="password",
                           help="Ábrelo con el enlace de scripts/issue_token.py o pega el token aquí.")
admin_token = st.query_params.get("token") or pasted or None

mapa, marcacion, cumplimiento, auditoria = st.tabs(
    ["🗺️ Mapa de monitoreo", "📱 Marcación en campo", "🔒 Trabajadores y ARCO", "📜 Auditoría"])

# --- P-004: Mapa de monitoreo ---------------------------------------------------------------
with mapa:
    if not admin_token:
        st.info("Abre el enlace firmado del dashboard (poetry run python scripts/issue_token.py) "
                "o pega el token en la barra lateral.")
    else:
        hoy = date.today()
        c1, c2, c3 = st.columns([2, 2, 2])
        rango = c1.date_input("Rango de fechas", value=(hoy - timedelta(days=7), hoy), format="DD/MM/YYYY")
        estado = c2.selectbox("Estado de geocerca", ["Todos", *GEOFENCE_LABEL.values()])
        status_w, trabajadores = api_get("/api/workers", admin_token)
        nombres = {w["full_name"]: w["id"] for w in trabajadores} if status_w == 200 else {}
        elegido = c3.selectbox("Trabajador", ["Todos", *nombres])
        inicio, fin = (rango if isinstance(rango, tuple) and len(rango) == 2 else (hoy, hoy))
        params = {"start_date": datetime.combine(inicio, time.min, tzinfo=LIMA).isoformat(),
                  "end_date": datetime.combine(fin, time.max, tzinfo=LIMA).isoformat()}
        if elegido != "Todos":
            params["worker_id"] = nombres[elegido]
        if estado != "Todos":
            params["geofence_status"] = {v: k for k, v in GEOFENCE_LABEL.items()}[estado]
        status, tablero = api_get("/api/dashboard/attendance", admin_token, params)
        if status == 401:
            st.warning("Sesión de entorno expirada o inválida. Solicite un nuevo enlace de acceso.")
        elif status != 200 or not isinstance(tablero, dict) or "data" not in tablero:
            show_error(status, tablero, "consultar el mapa")
        else:
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Marcaciones", tablero["total_records"])
            m2.metric("Dentro", tablero["inside"])
            m3.metric("Fuera", tablero["outside"])
            m4.metric("Inciertas", tablero["uncertain"])
            datos = tablero["data"]
            if not datos:
                st.info("No hay marcaciones para los filtros elegidos.")
            else:
                sedes = {d["site_id"]: {"lat": d["site_centroid"]["latitude"], "lon": d["site_centroid"]["longitude"],
                                        "radius": d["geofence_radius_meters"], "name": d["site_name"]} for d in datos}
                pines = [{"lat": d["captured_location"]["latitude"], "lon": d["captured_location"]["longitude"],
                          "color": PIN_RGB[d["pin_color"]], "worker": d["worker_full_name"], "site": d["site_name"],
                          "distance": d["distance_meters"]} for d in datos]
                st.pydeck_chart(pdk.Deck(
                    map_provider="carto", map_style="light",
                    initial_view_state=pdk.ViewState(latitude=pines[0]["lat"], longitude=pines[0]["lon"], zoom=15),
                    layers=[
                        pdk.Layer("ScatterplotLayer", data=list(sedes.values()), get_position="[lon, lat]",
                                  get_radius="radius", get_fill_color=[30, 64, 175, 35], stroked=True,
                                  get_line_color=[30, 64, 175, 200], line_width_min_pixels=2),
                        pdk.Layer("ScatterplotLayer", data=pines, get_position="[lon, lat]", get_radius=3,
                                  radius_min_pixels=6, get_fill_color="color", pickable=True),
                    ],
                    tooltip={"text": "{worker}\n{site}\n{distance} m del centroide"}))
                st.caption("Círculo azul: geocerca de la sede. Pin verde: dentro · rojo: fuera · ámbar: incierta.")
                st.dataframe([{
                    "Fecha y hora (UTC-5)": lima_time(d["timestamp_utc"]), "Trabajador": d["worker_full_name"],
                    "Sede": d["site_name"], "Distancia (m)": d["distance_meters"],
                    "Geocerca": GEOFENCE_LABEL[d["geofence_status"]], "Estado": d["sync_status"],
                    "Origen": d["source"]} for d in datos], width="stretch", hide_index=True)

# --- P-001…P-003: Marcación en campo (simulador de la App del supervisor) -------------------
with marcacion:
    sesion = st.session_state.get("supervisor")
    if sesion is None:
        st.markdown('<div class="section-label">P-001 · Autenticación del supervisor</div>', unsafe_allow_html=True)
        with st.form("sesion_supervisor"):
            supervisor_id = st.number_input("ID de supervisor", min_value=1, value=1)
            pin = st.text_input("PIN de 4 dígitos", type="password", max_chars=4)
            dispositivo = st.text_input("UUID del dispositivo", value="dev-sintetico-001")
            biometria = st.checkbox("Biometría del dispositivo validada", value=True)
            if st.form_submit_button("Iniciar jornada"):
                status, cuerpo = api_post("/api/supervisors/session",
                                          {"supervisor_id": int(supervisor_id), "pin": pin,
                                           "platform_biometric_ok": biometria},
                                          {"X-Device-UUID": dispositivo})
                if status == 200 and isinstance(cuerpo, dict) and "session_token" in cuerpo:
                    st.session_state["supervisor"] = cuerpo
                    st.rerun()
                else:
                    show_error(status, cuerpo, "autenticar al supervisor")
    else:
        st.success(f"Supervisor #{sesion['supervisor_id']} autenticado en {sesion['device_uuid']}.")
        if st.button("Cerrar jornada"):
            del st.session_state["supervisor"]
            st.rerun()
        status_s, sedes = api_get("/api/sites")
        if status_s != 200 or not isinstance(sedes, list) or not sedes:
            show_error(status_s, sedes, "consultar las sedes")
        else:
            st.markdown('<div class="section-label">P-002 · Captura facial y prueba de vida</div>',
                        unsafe_allow_html=True)
            por_nombre = {s["name"]: s for s in sedes}
            with st.form("marcacion"):
                c1, c2 = st.columns(2)
                trabajador = c1.number_input("ID de trabajador", min_value=1, value=1)
                sede = por_nombre[c2.selectbox("Sede", list(por_nombre))]
                c3, c4, c5 = st.columns(3)
                lat = c3.number_input("Latitud", value=float(sede["latitude"]) - 0.0001, format="%.6f")
                lon = c4.number_input("Longitud", value=float(sede["longitude"]), format="%.6f")
                precision = c5.number_input("Precisión GPS (m)", min_value=0.0, value=6.0)
                c6, c7, c8 = st.columns(3)
                vida = c6.slider("Liveness score", 0.0, 1.0, 0.98)
                gesto = c7.selectbox("Gesto aleatorio", ["DOUBLE_BLINK", "LEFT_WINK", "RIGHT_WINK", "HEAD_TILT"])
                duracion = c8.number_input("Duración del gesto (ms)", min_value=0, value=3000, step=100)
                coincidencia = st.slider("Coincidencia facial 1:1 (client_match_score)", 0.0, 1.0, 0.95)
                f1, f2, f3 = st.columns(3)
                simulada = f1.checkbox("Ubicación simulada (mock)")
                root = f2.checkbox("Android con root")
                jailbreak = f3.checkbox("iOS con jailbreak")
                if st.form_submit_button("Registrar marcación"):
                    status, cuerpo = api_post("/api/attendance/mark", {
                        "worker_id": int(trabajador), "site_id": sede["id"],
                        "capture_timestamp": datetime.now(UTC).isoformat(),
                        "gps": {"latitude": lat, "longitude": lon, "accuracy_meters": precision,
                                "is_mock_provider": simulada},
                        "liveness": {"score": vida, "gesture_type": gesto, "duration_ms": int(duracion)},
                        "client_match_score": coincidencia,
                        "integrity": {"is_rooted": root, "is_jailbroken": jailbreak},
                        "device_info": {"os_version": "Simulador", "app_version": "ui-0.1", "model": "Streamlit"},
                    }, {"Authorization": f"Bearer {sesion['session_token']}", "X-Device-UUID": sesion["device_uuid"]})
                    st.markdown('<div class="section-label">P-003 · Resultado</div>', unsafe_allow_html=True)
                    if status in (200, 201) and isinstance(cuerpo, dict) and "geofence_status" in cuerpo:
                        texto = (f"{GEOFENCE_LABEL[cuerpo['geofence_status']]} de la geocerca · "
                                 f"{cuerpo['distance_meters']} m · {cuerpo['sync_status']}")
                        if cuerpo.get("duplicate"):
                            st.info(f"Marcación duplicada ignorada (idempotencia 60 s). {texto}")
                        elif cuerpo["status"] == "SUCCESS":
                            st.success(f"Marcación registrada. {texto}")
                        else:
                            st.warning(f"Marcación registrada con observación: {texto}")
                    elif status == 401:
                        del st.session_state["supervisor"]
                        st.warning("La sesión del supervisor expiró. Vuelve a autenticarte.")
                    else:
                        show_error(status, cuerpo, "registrar la marcación")

# --- P-005: Trabajadores, consentimiento y ARCO -------------------------------------------------
with cumplimiento:
    st.markdown('<div class="section-label">Trabajadores y consentimiento Ley 29733</div>', unsafe_allow_html=True)
    if not admin_token:
        st.info("La lista de trabajadores requiere el token de administración.")
    else:
        status, trabajadores = api_get("/api/workers", admin_token)
        if status == 200 and isinstance(trabajadores, list):
            st.dataframe([{"ID": w["id"], "Nombre": w["full_name"], "DNI": w["document_number_masked"],
                           "Consentimiento": w["consent_status"], "Biometría": w["biometric_status"]}
                          for w in trabajadores], width="stretch", hide_index=True)
            st.caption("🔒 Vectores faciales cifrados en reposo con AES-256 (Ley N.° 29733); se conservan durante "
                       "la relación laboral + 30 días y luego se aplica crypto-shredding.")
        else:
            show_error(status, trabajadores, "consultar los trabajadores")

    st.markdown('<div class="section-label">Solicitud ARCO del titular (RN-037)</div>', unsafe_allow_html=True)
    titular = st.number_input("ID del titular", min_value=1, value=1, key="arco_worker")
    if st.button("Enviar OTP al correo del titular"):
        status, cuerpo = api_post("/api/arco/otp", {"worker_id": int(titular)})
        if status == 201 and isinstance(cuerpo, dict):
            st.info(f"OTP enviado a {cuerpo['sent_to']} (simulado en el MVP: {cuerpo['simulated_otp']}).")
        else:
            show_error(status, cuerpo, "emitir el OTP")
    with st.form("arco"):
        tipo = st.selectbox("Derecho", ["ACCESS", "RECTIFICATION", "CANCELLATION", "OPPOSITION"],
                            format_func={"ACCESS": "Acceso", "RECTIFICATION": "Rectificación",
                                         "CANCELLATION": "Cancelación (crypto-shred)",
                                         "OPPOSITION": "Oposición"}.get)
        c1, c2, c3 = st.columns(3)
        dni = c1.text_input("DNI del titular", max_chars=8)
        codigo = c2.text_input("Código OTP", max_chars=6)
        verificacion = c3.slider("Verificación biométrica en vivo", 0.0, 1.0, 0.96)
        nuevo_nombre = st.text_input("Nuevo nombre (solo rectificación)")
        if st.form_submit_button("Procesar solicitud ARCO"):
            cuerpo_arco = {"request_type": tipo, "worker_id": int(titular),
                           "identity_verification": {"document_number": dni, "otp_code": codigo,
                                                     "biometric_match_score": verificacion}}
            if nuevo_nombre:
                cuerpo_arco["new_full_name"] = nuevo_nombre
            status, cuerpo = api_post("/api/arco/operations", cuerpo_arco)
            if status == 200 and isinstance(cuerpo, dict):
                st.success(f"Solicitud {cuerpo['request_id']} procesada: {cuerpo['action_taken']}")
                st.json(cuerpo["details"], expanded=False)
            elif status == 401:
                st.error("No se pudo verificar la identidad del solicitante. Proceso abortado y registrado en "
                         "el log de auditoría.")
            else:
                show_error(status, cuerpo, "procesar la solicitud ARCO")

# --- Auditoría inmutable ------------------------------------------------------------------------------
with auditoria:
    if not admin_token:
        st.info("El log de auditoría requiere el token de administración.")
    else:
        status, eventos = api_get("/api/audit-logs", admin_token, {"limit": 50})
        if status == 200 and isinstance(eventos, list):
            st.dataframe([{"Fecha y hora (UTC-5)": lima_time(e["utc_timestamp"]), "Evento": e["event_type"],
                           "Trabajador": e["worker_id"] if e["worker_id"] is not None else "seudonimizado",
                           "Coordenadas": e["gps_coordinates"], "Geocerca": e["geofence_status"],
                           "Dispositivo": e["device_info"].get("device_uuid"), "IP": e["ip_address"]}
                          for e in eventos], width="stretch", hide_index=True)
        else:
            show_error(status, eventos, "consultar la auditoría")
