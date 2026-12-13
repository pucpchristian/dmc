"""Pruebas de la pantalla Streamlit con la API simulada (la UI solo habla con la API)."""
from pathlib import Path

import httpx
import pytest
from streamlit.testing.v1 import AppTest

APP = "../ui/streamlit_app.py"
EVENTO = {
    "event_id": "e1", "worker_id": 1, "worker_full_name": "Ana Sintética Ruiz", "site_id": 1,
    "site_name": "Sede Central Sintética", "site_centroid": {"latitude": -12.0, "longitude": -77.0},
    "geofence_radius_meters": 50.0, "captured_location": {"latitude": -12.0001, "longitude": -77.0},
    "distance_meters": 11.12, "geofence_status": "INSIDE_GEOFENCE", "sync_status": "SYNCHRONIZED",
    "source": "MOBILE", "pin_color": "GREEN", "timestamp_utc": "2026-11-10T14:30:00.000Z",
}
TABLERO = {"total_records": 1, "inside": 1, "outside": 0, "uncertain": 0, "data": [EVENTO]}
SEDES = [{"id": 1, "tenant_id": 1, "name": "Sede Central Sintética", "latitude": -12.0, "longitude": -77.0,
          "geofence_radius_meters": 50.0, "has_zkteco": True}]


def api_falsa(monkeypatch, respuestas: dict[str, httpx.Response], post: httpx.Response | None = None):
    """Responde según el final de la ruta; lo no previsto devuelve una lista vacía."""
    def get(url, *args, **kwargs):
        for ruta, respuesta in respuestas.items():
            if url.endswith(ruta):
                respuesta.request = httpx.Request("GET", url)
                return respuesta
        return httpx.Response(200, json=[], request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx, "get", get)
    if post is not None:
        monkeypatch.setattr(httpx, "post", lambda url, *a, **kw: post)


def abrir(token: str | None = None) -> AppTest:
    pantalla = AppTest.from_file(APP, default_timeout=10)
    if token:
        pantalla.query_params["token"] = token
    return pantalla.run()


def test_sin_token_pide_el_enlace_firmado(monkeypatch):
    api_falsa(monkeypatch, {"/api/sites": httpx.Response(200, json=SEDES)})
    pantalla = abrir()
    assert not pantalla.exception
    assert "issue_token.py" in pantalla.info[0].value


def test_mapa_muestra_metricas_y_tabla(monkeypatch):
    api_falsa(monkeypatch, {"/api/dashboard/attendance": httpx.Response(200, json=TABLERO)})
    pantalla = abrir("token-de-prueba")
    assert not pantalla.exception
    assert [m.value for m in pantalla.metric] == ["1", "1", "0", "0"]
    tabla = pantalla.dataframe[0].value
    assert list(tabla["Geocerca"]) == ["Dentro"]
    assert list(tabla["Fecha y hora (UTC-5)"]) == ["10/11/2026 09:30:00"]


def test_token_expirado_muestra_aviso(monkeypatch):
    api_falsa(monkeypatch, {"/api/dashboard/attendance": httpx.Response(401, json={"detail": "expirado"})})
    pantalla = abrir("token-vencido")
    assert not pantalla.exception
    assert "Solicite un nuevo enlace" in pantalla.warning[0].value


def test_api_caida_muestra_error_de_conexion(monkeypatch):
    def get(*args, **kwargs):
        raise httpx.ConnectError("sin conexión")

    monkeypatch.setattr(httpx, "get", get)
    pantalla = abrir("token")
    assert not pantalla.exception
    assert any("No se pudo conectar" in e.value for e in pantalla.error)


def test_login_de_supervisor_rechazado(monkeypatch):
    api_falsa(monkeypatch, {}, post=httpx.Response(401, json={"detail": "Autenticación del supervisor fallida"}))
    pantalla = abrir()
    next(b for b in pantalla.button if b.label == "Iniciar jornada").click().run()
    assert not pantalla.exception
    assert any("HTTP 401" in e.value for e in pantalla.error)


def test_marcacion_exitosa_tras_iniciar_jornada(monkeypatch):
    sesion = {"session_token": "t", "supervisor_id": 1, "device_uuid": "dev-sintetico-001",
              "expires_at": "2026-11-10T20:00:00.000Z"}
    api_falsa(monkeypatch, {"/api/sites": httpx.Response(200, json=SEDES)},
              post=httpx.Response(200, json=sesion))
    pantalla = abrir()
    next(b for b in pantalla.button if b.label == "Iniciar jornada").click().run()
    resultado = {"status": "SUCCESS", "event_id": "e1", "geofence_status": "INSIDE_GEOFENCE",
                 "sync_status": "SYNCHRONIZED", "distance_meters": 11.12, "server_match_score": None,
                 "processed_at": "2026-11-10T14:30:00.000Z", "duplicate": False}
    monkeypatch.setattr(httpx, "post", lambda *a, **kw: httpx.Response(201, json=resultado))
    next(b for b in pantalla.button if b.label == "Registrar marcación").click().run()
    assert not pantalla.exception
    assert "Dentro de la geocerca" in pantalla.success[-1].value


@pytest.mark.parametrize(("estado", "mensaje"), [(401, "No se pudo verificar la identidad"), (500, "HTTP 500")])
def test_arco_muestra_errores(monkeypatch, estado, mensaje):
    api_falsa(monkeypatch, {}, post=httpx.Response(estado, json={"detail": "x"}))
    pantalla = abrir()
    next(b for b in pantalla.button if b.label == "Procesar solicitud ARCO").click().run()
    assert not pantalla.exception
    assert any(mensaje in e.value for e in pantalla.error)


def test_la_pantalla_no_toca_sqlite():
    """Regla de AGENTS.md: la pantalla solo habla con la API."""
    codigo = (Path(__file__).parent.parent / "ui" / "streamlit_app.py").read_text(encoding="utf-8")
    assert "sqlite3" not in codigo
