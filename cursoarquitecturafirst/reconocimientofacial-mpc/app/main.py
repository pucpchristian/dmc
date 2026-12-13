"""API del Módulo Operativo y Control de Asistencia Omnicanal.

Monolito modular con cuatro contextos: maestros (sedes, trabajadores), asistencia
(supervisor, marcación), monitoreo (dashboard, auditoría) y cumplimiento (ARCO, retención),
más la integración con relojes ZKTeco.
"""
from fastapi import FastAPI

from app import attendance, audit, compliance, dashboard, sites, supervisors, workers, zkteco

app = FastAPI(title="Asistencia Omnicanal API", version="0.1.0",
              description="Marcación facial con prueba de vida, geocerca de 50 m y cumplimiento Ley 29733.")
app.include_router(sites.router)
app.include_router(workers.router)
app.include_router(supervisors.router)
app.include_router(attendance.router)
app.include_router(dashboard.router)
app.include_router(audit.router)
app.include_router(compliance.router)
app.include_router(zkteco.router)


@app.get("/health", tags=["sistema"])
def health():
    return {"status": "ok"}
