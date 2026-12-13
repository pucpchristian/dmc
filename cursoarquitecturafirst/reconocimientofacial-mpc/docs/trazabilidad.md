# Trazabilidad: reglas de negocio → código → pruebas

Estado de cada requisito del Spec Pack (`docs/requerimientos/`) en este MVP.
✅ implementado y probado · 🟡 implementado de forma simplificada · ⏳ pendiente.

## Must-have

| Req. | Reglas | Estado | Implementación | Pruebas |
|---|---|---|---|---|
| M-01 Marcación facial con prueba de vida | RN-001A, RN-001B, RN-001C | ✅ | `app/attendance.py`, `app/biometrics.py` | `test_fraude_se_rechaza_con_422_y_queda_auditado`, `test_reverificacion_en_servidor_*` |
| | RN-001D (SDK no disponible) | ⏳ | — | — |
| M-02 Geocerca de 50 m | RN-002, RN-017, RN-017-A, RN-010 | ✅ | `app/geofence.py`, `app/sites.py` | `tests/test_geofence.py`, `test_marcar_dentro_de_geocerca`, `test_marcar_fuera_*` |
| | RN-002-A/B/C (re-capturas) | 🟡 | La App hace las 3 re-capturas; la API recibe `attempt_accuracies`, audita cada intento y deriva a aprobación manual | `test_gps_impreciso_requiere_aprobacion_manual_y_audita_intentos` |
| M-03 Anti-fraude | RN-003, RN-003-B, RN-003-C | ✅ | Banderas `is_mock_provider`, `is_rooted`, `is_jailbroken` que envía la App → 422 + auditoría | `test_fraude_se_rechaza_con_422_y_queda_auditado` |
| | RN-003-A-1…A-6 (heurísticas iOS) | ⏳ | Se ejecutan en el dispositivo | — |
| | RN-004, RN-020 (sello de tiempo) | 🟡 | Reloj UTC del servidor como sello NTP; captura futura > 5 s → `UNTRUSTWORTHY_TIME` | `test_hora_de_captura_en_el_futuro_no_es_confiable` |
| M-04 Recepción y sincronización offline | RN-006 (idempotencia 60 s) | ✅ | `app/attendance.py`, `app/zkteco.py` | `test_marcacion_repetida_es_idempotente`, `test_push_desduplica_en_ventana_de_60_s` |
| | RN-019 (validez 72 h) | ✅ | `app/attendance.py` | `test_marcacion_offline_de_*` |
| | RN-005, RN-005-G/H, RN-021, RN-021-A (cifrado local, banner) | ⏳ | Son de la App móvil | — |
| M-05 Dashboard GPS sin login | RN-007, RN-008, RN-013 | ✅ | `app/dashboard.py`, `app/security.py`, pestaña "Mapa" | `test_dashboard_*`, `test_mapa_muestra_metricas_y_tabla` |
| M-06 Personas y sedes | RN-010 | ✅ | `app/sites.py`, `app/workers.py` | `test_crear_sede_*`, `test_crear_trabajador_*` |
| M-07 ZKTeco | RN-011, RN-011-A, RN-011-B, RN-018 | 🟡 | `app/zkteco.py` (contrato 413/429/latido; sin prueba de carga de 500 RPS) | `tests/test_zkteco.py` |
| M-08 Vinculación de dispositivo | RN-012, RN-012-B | ✅ | `app/supervisors.py`, `app/attendance.py` | `test_sesion_desde_dispositivo_no_autorizado_se_audita`, `test_marcar_desde_otro_dispositivo` |
| | RN-012-A (backup con OTP), RN-012-C/D | ⏳ | — | — |
| M-09 ARCO y consentimiento | RN-030, RN-036-A…D | ✅ | `app/workers.py` | `test_enrolar_sin_consentimiento_es_rechazado`, `test_revocar_consentimiento_*` |
| | RN-031, RN-032, RN-033-A…E, RN-034, RN-037 | ✅ | `app/compliance.py`, `scripts/apply_retention.py` | `tests/test_compliance.py` |
| | RN-030-A/B/C (plazos de re-consentimiento), RN-030-D, RN-035-A/B | ⏳ | — | — |
| M-10 Autenticación del supervisor | PIN + biometría de plataforma | ✅ | `app/supervisors.py` | `test_sesion_supervisor_rechaza_credenciales_invalidas` |

## Transversales

| Principio | Estado | Dónde |
|---|---|---|
| PRINCIPIO-001 Idioma | ✅ | Identificadores en inglés; docs, UI y mensajes en español |
| PRINCIPIO-003 Cifrado | 🟡 | AES-256-GCM de vectores (ADR 0002); TLS 1.3 depende del despliegue |
| PRINCIPIO-007 Agentes de IA | ✅ | `AGENTS.md`, MCP de solo lectura con columnas ocultas, sin secretos en el código |
| PRINCIPIO-008 / RN-015 Datos sintéticos | ✅ | `scripts/create_db.py` (nombres, DNI `0000000X`, coordenadas `-12.0, -77.0`) |
| PRINCIPIO-009 / RN-016 Auditoría inmutable | ✅ | `db/schema.sql` (triggers), `app/audit.py` — `test_auditoria_es_de_solo_insercion` |

## Should-have

| Req. | Estado |
|---|---|
| S-01 Alertas en tiempo real | 🟡 El mapa resalta pines rojos; no hay WebSocket |
| S-02 Consolidación de tareo | ⏳ |
| S-03 Exportación de reportes | ⏳ |
| S-04 `server_side_reverification` | ✅ Se activa al enviar `face_embedding` |
| S-05 Bloqueo temporal de terminal | ⏳ |
