"""Pruebas del evaluador geodésico (RN-002, RN-017, RN-017-A). Coordenadas sintéticas."""
import pytest

from app import geofence


def test_haversine_un_grado_de_latitud_mide_unos_111_km():
    assert geofence.haversine_m(-12.0, -77.0, -13.0, -77.0) == pytest.approx(111_195, rel=1e-4)


def test_haversine_mismo_punto_es_cero():
    assert geofence.haversine_m(-12.0, -77.0, -12.0, -77.0) == 0


@pytest.mark.parametrize(("distancia", "esperado"), [
    (34.2, geofence.INSIDE),
    (50.00, geofence.INSIDE),      # RN-017: el borde cuenta como dentro
    (50.005, geofence.INSIDE),     # RN-017-A: epsilon de 0.01 m
    (50.0000001, geofence.INSIDE),
    (50.02, geofence.OUTSIDE),
    (52.0, geofence.OUTSIDE),
])
def test_evaluar_distancia_con_epsilon(distancia, esperado):
    assert geofence.evaluate(distancia, 50.0, accuracy_m=8) == esperado


@pytest.mark.parametrize(("precision", "esperado"), [
    (25.0, geofence.INSIDE),
    (25.1, geofence.UNCERTAIN),
    (45.0, geofence.UNCERTAIN),    # RN-002: no se rechaza como OUTSIDE sin veredicto
])
def test_precision_gps_mayor_a_25_m_es_incierta(precision, esperado):
    assert geofence.evaluate(10.0, 50.0, accuracy_m=precision) == esperado
