"""Evaluador geodésico de geocerca (RN-002, RN-017, RN-017-A). Funciones puras, sin base de datos."""
import math

EARTH_RADIUS_M = 6_371_000.0  # esfera WGS84 de radio medio (glosario, término 17)
EPSILON_M = 0.01              # RN-017-A
MAX_GPS_ACCURACY_M = 25.0     # RN-002: con más error no hay veredicto definitivo

INSIDE = "INSIDE_GEOFENCE"
OUTSIDE = "OUTSIDE_GEOFENCE"
UNCERTAIN = "UNCERTAIN_GEOLOCATION"


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distancia en metros entre dos coordenadas WGS84 (EPSG:4326)."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(a))


def evaluate(distance_m: float, radius_m: float, accuracy_m: float) -> str:
    """Devuelve INSIDE, OUTSIDE o UNCERTAIN según precisión del GPS y distancia al centroide."""
    if accuracy_m > MAX_GPS_ACCURACY_M:
        return UNCERTAIN
    return INSIDE if distance_m <= radius_m + EPSILON_M else OUTSIDE
