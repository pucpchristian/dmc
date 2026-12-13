-- Esquema del Módulo Operativo y Control de Asistencia Omnicanal (SQLite)
-- Contexto "maestros":     tenants, sites, workers, supervisors, devices, zkteco_devices
-- Contexto "asistencia":   attendance_events
-- Contexto "cumplimiento": consents, encryption_keys, arco_otps, arco_requests
-- Transversal:             audit_logs (solo inserción, PRINCIPIO-009)
-- Identificadores en inglés y comentarios en español (PRINCIPIO-001).
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS tenants (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT NOT NULL,
    ruc   TEXT NOT NULL UNIQUE CHECK (length(ruc) = 11),
    salt  TEXT NOT NULL  -- per_tenant_salt para worker_hash (RN-033-D)
);

-- RN-010: toda sede exige coordenadas WGS84 y geocerca de 50 m por defecto
CREATE TABLE IF NOT EXISTS sites (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    tenant_id               INTEGER NOT NULL REFERENCES tenants(id),
    name                    TEXT    NOT NULL,
    latitude                REAL    NOT NULL CHECK (latitude BETWEEN -90 AND 90),
    longitude               REAL    NOT NULL CHECK (longitude BETWEEN -180 AND 180),
    geofence_radius_meters  REAL    NOT NULL DEFAULT 50 CHECK (geofence_radius_meters > 0),
    has_zkteco              INTEGER NOT NULL DEFAULT 0 CHECK (has_zkteco IN (0, 1)),
    is_active               INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    UNIQUE (tenant_id, name)
);

CREATE TABLE IF NOT EXISTS workers (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    tenant_id             INTEGER NOT NULL REFERENCES tenants(id),
    site_id               INTEGER REFERENCES sites(id),
    full_name             TEXT    NOT NULL,
    document_number       TEXT    NOT NULL UNIQUE,  -- identidad legal mínima (RN-033-E)
    email                 TEXT    NOT NULL,
    consent_status        TEXT    NOT NULL DEFAULT 'PENDING_CONSENT'
                          CHECK (consent_status IN ('PENDING_CONSENT', 'CONSENTED', 'REVOKED')),
    biometric_status      TEXT    NOT NULL DEFAULT 'NOT_ENROLLED'
                          CHECK (biometric_status IN ('NOT_ENROLLED', 'ENROLLED', 'SUSPENDED', 'DELETED')),
    reference_embedding   BLOB,  -- vector facial cifrado con AES-256-GCM (RN-009)
    biometric_delete_at   TEXT,  -- RN-033-A: programado a las 24 h de la cancelación ARCO
    biometric_deleted_at  TEXT,
    purge_at              TEXT   -- RN-033-C: eliminación física a los 30 días
);

-- RN-030: consentimiento versionado con consent_hash
CREATE TABLE IF NOT EXISTS consents (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    worker_id               INTEGER NOT NULL REFERENCES workers(id),
    privacy_policy_version  TEXT    NOT NULL,
    method                  TEXT    NOT NULL CHECK (method IN ('OTP', 'DIGITAL_SIGNATURE')),
    consent_timestamp       TEXT    NOT NULL,
    consent_hash            TEXT    NOT NULL UNIQUE
);

-- KMS simulado: una clave AES-256 por trabajador; revocarla es el crypto-shred (RN-033-B)
CREATE TABLE IF NOT EXISTS encryption_keys (
    worker_id     INTEGER PRIMARY KEY REFERENCES workers(id),
    key_material  BLOB,
    status        TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'REVOKED')),
    created_at    TEXT NOT NULL,
    revoked_at    TEXT
);

CREATE TABLE IF NOT EXISTS supervisors (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    tenant_id  INTEGER NOT NULL REFERENCES tenants(id),
    full_name  TEXT    NOT NULL,
    email      TEXT    NOT NULL UNIQUE,
    pin_salt   TEXT    NOT NULL,
    pin_hash   TEXT    NOT NULL  -- PBKDF2; el PIN nunca se guarda en claro (M-10)
);

-- RN-012-A: un dispositivo primario y uno de respaldo por supervisor
CREATE TABLE IF NOT EXISTS devices (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    supervisor_id        INTEGER NOT NULL UNIQUE REFERENCES supervisors(id),
    primary_device_uuid  TEXT    NOT NULL UNIQUE,
    backup_device_uuid   TEXT    UNIQUE,
    status               TEXT    NOT NULL DEFAULT 'AUTHORIZED'
                         CHECK (status IN ('AUTHORIZED', 'UNAUTHORIZED', 'TEMPORARILY_BLOCKED', 'LOST_OR_DESTROYED'))
);

-- Relojes ZKTeco registrados por sede (RN-011, RN-018)
CREATE TABLE IF NOT EXISTS zkteco_devices (
    serial_number      TEXT PRIMARY KEY,
    site_id            INTEGER NOT NULL REFERENCES sites(id),
    last_heartbeat_at  TEXT
);

CREATE TABLE IF NOT EXISTS attendance_events (
    id                   TEXT    PRIMARY KEY,  -- UUID v4
    tenant_id            INTEGER NOT NULL REFERENCES tenants(id),
    worker_id            INTEGER NOT NULL REFERENCES workers(id),
    site_id              INTEGER NOT NULL REFERENCES sites(id),
    source               TEXT    NOT NULL CHECK (source IN ('MOBILE', 'ZKTECO')),
    device_uuid          TEXT    NOT NULL,
    capture_timestamp    TEXT    NOT NULL,  -- ISO 8601 UTC
    ntp_timestamp        TEXT    NOT NULL,  -- ISO 8601 UTC (RN-004)
    gps_latitude         REAL    NOT NULL,
    gps_longitude        REAL    NOT NULL,
    gps_accuracy_meters  REAL    NOT NULL,
    distance_meters      REAL,
    geofence_status      TEXT    NOT NULL
                         CHECK (geofence_status IN ('INSIDE_GEOFENCE', 'OUTSIDE_GEOFENCE', 'UNCERTAIN_GEOLOCATION')),
    sync_status          TEXT    NOT NULL
                         CHECK (sync_status IN ('SYNCHRONIZED', 'PENDING_TEMPORAL_VALIDATION', 'REQUIRES_MANUAL_APPROVAL')),
    liveness_score       REAL,
    client_match_score   REAL,
    server_match_score   REAL,
    attempt_count        INTEGER NOT NULL DEFAULT 1 CHECK (attempt_count BETWEEN 1 AND 3)
);

-- OTP simulado para la verificación de identidad ARCO (RN-037)
CREATE TABLE IF NOT EXISTS arco_otps (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    worker_id   INTEGER NOT NULL REFERENCES workers(id),
    otp_hash    TEXT    NOT NULL,
    expires_at  TEXT    NOT NULL,
    used        INTEGER NOT NULL DEFAULT 0 CHECK (used IN (0, 1))
);

CREATE TABLE IF NOT EXISTS arco_requests (
    id            TEXT    PRIMARY KEY,
    worker_id     INTEGER NOT NULL REFERENCES workers(id),
    request_type  TEXT    NOT NULL CHECK (request_type IN ('ACCESS', 'RECTIFICATION', 'CANCELLATION', 'OPPOSITION')),
    action_taken  TEXT    NOT NULL,
    created_at    TEXT    NOT NULL
);

-- PRINCIPIO-009 / RN-016: log de auditoría inmutable con los 8 campos obligatorios
CREATE TABLE IF NOT EXISTS audit_logs (
    event_id         TEXT    PRIMARY KEY,
    tenant_id        INTEGER NOT NULL REFERENCES tenants(id),  -- RN-035-A: tenant original
    worker_id        INTEGER,
    worker_hash      TEXT,
    event_type       TEXT    NOT NULL CHECK (event_type IN (
        'APP_REINSTALL_DATA_LOSS', 'ARCO_CANCELLATION', 'ARCO_IDENTITY_UNVERIFIED', 'ARCO_OPPOSITION',
        'ARCO_RECTIFICATION', 'ATTENDANCE_LOSS_CONSTANCY', 'BIOMETRIC_INCONSISTENCY',
        'BIOMETRIC_SDK_UNAVAILABLE', 'CONSENT_REVOKED', 'DATA_LOST_DEVICE_LOST', 'DATA_PURGED',
        'DEVICE_UNAUTHORIZED', 'FAKE_LOCATION_DETECTED', 'JAILBREAK_DETECTED', 'LIVENESS_FAILED',
        'MANUAL_CANCELLATION', 'OUTSIDE_GEOFENCE', 'ROOT_DETECTED', 'SUCCESS',
        'UNCERTAIN_GEOLOCATION', 'UNTRUSTWORTHY_TIME', 'WORKER_NOT_ENROLLED')),
    gps_coordinates  TEXT    NOT NULL,
    geofence_status  TEXT    NOT NULL,
    ip_address       TEXT    NOT NULL,
    device_info      TEXT    NOT NULL,  -- JSON {device_uuid, os_version, app_version, model}
    details          TEXT,              -- JSON con datos de contexto (intentos, puntajes...)
    utc_timestamp    TEXT    NOT NULL
);

-- Solo inserción: se prohíbe borrar y modificar. La única excepción es la seudonimización
-- de RN-033-D: quitar worker_id cuando ya existe worker_hash, sin tocar ninguna otra columna.
CREATE TRIGGER IF NOT EXISTS audit_logs_no_delete
BEFORE DELETE ON audit_logs
BEGIN
    SELECT RAISE(ABORT, 'audit_logs es de solo inserción');
END;

CREATE TRIGGER IF NOT EXISTS audit_logs_no_update
BEFORE UPDATE ON audit_logs
WHEN NOT (
    NEW.worker_id IS NULL AND OLD.worker_hash IS NOT NULL
    AND NEW.event_id IS OLD.event_id AND NEW.tenant_id IS OLD.tenant_id
    AND NEW.worker_hash IS OLD.worker_hash AND NEW.event_type IS OLD.event_type
    AND NEW.gps_coordinates IS OLD.gps_coordinates AND NEW.geofence_status IS OLD.geofence_status
    AND NEW.ip_address IS OLD.ip_address AND NEW.device_info IS OLD.device_info
    AND NEW.details IS OLD.details AND NEW.utc_timestamp IS OLD.utc_timestamp
)
BEGIN
    SELECT RAISE(ABORT, 'audit_logs es de solo inserción');
END;

-- RN-013: filtros del dashboard por fecha y trabajador sin recorrer toda la tabla
CREATE INDEX IF NOT EXISTS idx_attendance_ntp          ON attendance_events(ntp_timestamp);
CREATE INDEX IF NOT EXISTS idx_attendance_worker_ntp   ON attendance_events(worker_id, ntp_timestamp);
CREATE INDEX IF NOT EXISTS idx_attendance_dedup        ON attendance_events(worker_id, device_uuid, capture_timestamp);
CREATE INDEX IF NOT EXISTS idx_workers_site            ON workers(site_id);
CREATE INDEX IF NOT EXISTS idx_consents_worker         ON consents(worker_id);
CREATE INDEX IF NOT EXISTS idx_audit_tenant_time_type  ON audit_logs(tenant_id, utc_timestamp, event_type);
CREATE INDEX IF NOT EXISTS idx_audit_worker            ON audit_logs(worker_id);
