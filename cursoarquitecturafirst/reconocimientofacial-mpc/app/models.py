"""Contratos (Pydantic) de la API. Son la 'especificación' que lee el agente.

Siguen los contratos de docs/requerimientos/07-arquitecture.md §4, adaptados al MVP.
"""
from typing import Literal

from pydantic import AwareDatetime, BaseModel, EmailStr, Field

EventType = Literal[
    "APP_REINSTALL_DATA_LOSS", "ARCO_CANCELLATION", "ARCO_IDENTITY_UNVERIFIED", "ARCO_OPPOSITION",
    "ARCO_RECTIFICATION", "ATTENDANCE_LOSS_CONSTANCY", "BIOMETRIC_INCONSISTENCY",
    "BIOMETRIC_SDK_UNAVAILABLE", "CONSENT_REVOKED", "DATA_LOST_DEVICE_LOST", "DATA_PURGED",
    "DEVICE_UNAUTHORIZED", "FAKE_LOCATION_DETECTED", "JAILBREAK_DETECTED", "LIVENESS_FAILED",
    "MANUAL_CANCELLATION", "OUTSIDE_GEOFENCE", "ROOT_DETECTED", "SUCCESS",
    "UNCERTAIN_GEOLOCATION", "UNTRUSTWORTHY_TIME", "WORKER_NOT_ENROLLED",
]
GeofenceStatus = Literal["INSIDE_GEOFENCE", "OUTSIDE_GEOFENCE", "UNCERTAIN_GEOLOCATION"]
SyncStatus = Literal["SYNCHRONIZED", "PENDING_TEMPORAL_VALIDATION", "REQUIRES_MANUAL_APPROVAL"]
ConsentStatus = Literal["PENDING_CONSENT", "CONSENTED", "REVOKED"]
BiometricStatus = Literal["NOT_ENROLLED", "ENROLLED", "SUSPENDED", "DELETED"]
GestureType = Literal["DOUBLE_BLINK", "LEFT_WINK", "RIGHT_WINK", "HEAD_TILT"]


# --- Sedes (RN-010) -----------------------------------------------------------------
class SiteIn(BaseModel):
    tenant_id: int = 1
    name: str = Field(min_length=3, max_length=200)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    geofence_radius_meters: float = Field(default=50.0, gt=0, le=500)
    has_zkteco: bool = False


class Site(SiteIn):
    id: int


# --- Trabajadores, consentimiento y biometría (RN-030, RN-036) --------------------------
class WorkerIn(BaseModel):
    tenant_id: int = 1
    site_id: int | None = None
    full_name: str = Field(min_length=3, max_length=150)
    document_number: str = Field(pattern=r"^\d{8}$")
    email: EmailStr


class Worker(BaseModel):
    id: int
    tenant_id: int
    site_id: int | None
    full_name: str
    document_number_masked: str
    consent_status: ConsentStatus
    biometric_status: BiometricStatus


class ConsentIn(BaseModel):
    privacy_policy_version: str = Field(min_length=1, max_length=20)
    method: Literal["OTP", "DIGITAL_SIGNATURE"]
    proof: str = Field(min_length=4, max_length=200, description="Código OTP o token de firma digital")


class Consent(BaseModel):
    worker_id: int
    privacy_policy_version: str
    consent_timestamp: str
    consent_hash: str


class BiometricEnrollment(BaseModel):
    reference_embedding: list[float] = Field(min_length=4, max_length=512)


class ReasonIn(BaseModel):
    reason: str = Field(min_length=10, max_length=500)


# --- Supervisor y dispositivo (M-10, RN-012) -------------------------------------------
class SupervisorSessionIn(BaseModel):
    supervisor_id: int
    pin: str = Field(pattern=r"^\d{4}$")
    platform_biometric_ok: bool = Field(description="Resultado de la biometría del sistema operativo")


class SupervisorSession(BaseModel):
    session_token: str
    supervisor_id: int
    device_uuid: str
    expires_at: str


# --- Marcación móvil (M-01…M-04) ---------------------------------------------------------
class GpsIn(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    accuracy_meters: float = Field(ge=0)
    is_mock_provider: bool = False


class LivenessIn(BaseModel):
    score: float = Field(ge=0, le=1)
    gesture_type: GestureType
    duration_ms: int = Field(ge=0)


class DeviceIntegrityIn(BaseModel):
    is_rooted: bool = False
    is_jailbroken: bool = False


class DeviceInfoIn(BaseModel):
    os_version: str = "desconocido"
    app_version: str = "desconocido"
    model: str = "desconocido"


class MarkAttendanceIn(BaseModel):
    worker_id: int
    site_id: int
    capture_timestamp: AwareDatetime
    gps: GpsIn
    liveness: LivenessIn
    client_match_score: float = Field(ge=0, le=1)
    face_embedding: list[float] | None = Field(default=None, min_length=4, max_length=512)
    integrity: DeviceIntegrityIn = DeviceIntegrityIn()
    device_info: DeviceInfoIn = DeviceInfoIn()
    attempt_accuracies: list[float] = Field(default_factory=list, max_length=3,
                                            description="gps_accuracy de cada re-captura (RN-002-C)")


class MarkAttendanceOut(BaseModel):
    status: str
    event_id: str
    geofence_status: GeofenceStatus
    sync_status: SyncStatus
    distance_meters: float | None
    server_match_score: float | None
    processed_at: str
    duplicate: bool = False


# --- Dashboard (M-05) ----------------------------------------------------------------
class Coordinates(BaseModel):
    latitude: float
    longitude: float


class DashboardEvent(BaseModel):
    event_id: str
    worker_id: int
    worker_full_name: str
    site_id: int
    site_name: str
    site_centroid: Coordinates
    geofence_radius_meters: float
    captured_location: Coordinates
    distance_meters: float | None
    geofence_status: GeofenceStatus
    sync_status: SyncStatus
    source: Literal["MOBILE", "ZKTECO"]
    pin_color: Literal["GREEN", "RED", "AMBER"]
    timestamp_utc: str


class DashboardResponse(BaseModel):
    total_records: int
    inside: int
    outside: int
    uncertain: int
    data: list[DashboardEvent]


class AuditLog(BaseModel):
    event_id: str
    tenant_id: int
    worker_id: int | None
    worker_hash: str | None
    event_type: EventType
    gps_coordinates: str
    geofence_status: str
    ip_address: str
    device_info: dict
    details: dict | None
    utc_timestamp: str


# --- ARCO (RN-031…RN-037) --------------------------------------------------------------
class OtpRequestIn(BaseModel):
    worker_id: int


class OtpRequestOut(BaseModel):
    sent_to: str
    expires_at: str
    simulated_otp: str = Field(description="Solo en el MVP: reemplaza el correo corporativo")


class IdentityVerificationIn(BaseModel):
    document_number: str = Field(pattern=r"^\d{8}$")
    otp_code: str = Field(pattern=r"^\d{6}$")
    biometric_match_score: float = Field(ge=0, le=1)


class ArcoRequestIn(BaseModel):
    request_type: Literal["ACCESS", "RECTIFICATION", "CANCELLATION", "OPPOSITION"]
    worker_id: int
    identity_verification: IdentityVerificationIn
    new_full_name: str | None = Field(default=None, min_length=3, max_length=150)
    new_email: EmailStr | None = None


class ArcoResponse(BaseModel):
    status: str
    request_id: str
    action_taken: str
    details: dict


# --- ZKTeco (M-07, RN-018) -----------------------------------------------------------------
class ZktecoDevice(BaseModel):
    serial_number: str
    site_id: int
    last_heartbeat_at: str | None
    status: Literal["BIOMETRIC_DEVICE_ONLINE", "BIOMETRIC_DEVICE_OFFLINE"]
    mobile_contingency_enabled: bool
