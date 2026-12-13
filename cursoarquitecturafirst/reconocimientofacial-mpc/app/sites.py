"""Contexto MAESTROS: sedes con coordenadas WGS84 y geocerca (RN-010, M-06)."""
import sqlite3

from fastapi import APIRouter, HTTPException

from app.db import Connection
from app.models import Site, SiteIn
from app.security import AdminSession

router = APIRouter(prefix="/api/sites", tags=["maestros"])

SQL_SITE = ("SELECT id, tenant_id, name, latitude, longitude, geofence_radius_meters, has_zkteco"
            " FROM sites WHERE is_active = 1")


def _to_site(row: sqlite3.Row) -> dict:
    return {**dict(row), "has_zkteco": bool(row["has_zkteco"])}


def find_site(con: sqlite3.Connection, site_id: int) -> sqlite3.Row:
    row = con.execute(SQL_SITE + " AND id = ?", (site_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Sede no encontrada")
    return row


@router.get("", response_model=list[Site])
def list_sites(con: Connection):
    return [_to_site(r) for r in con.execute(SQL_SITE + " ORDER BY id").fetchall()]


@router.get("/{site_id}", response_model=Site)
def get_site(site_id: int, con: Connection):
    return _to_site(find_site(con, site_id))


@router.post("", response_model=Site, status_code=201)
def create_site(data: SiteIn, con: Connection, _: AdminSession):
    if con.execute("SELECT 1 FROM tenants WHERE id = ?", (data.tenant_id,)).fetchone() is None:
        raise HTTPException(status_code=404, detail="Empresa (tenant) no encontrada")
    try:
        with con:
            cur = con.execute(
                "INSERT INTO sites(tenant_id, name, latitude, longitude, geofence_radius_meters, has_zkteco)"
                " VALUES (?,?,?,?,?,?)",
                (data.tenant_id, data.name, round(data.latitude, 6), round(data.longitude, 6),
                 data.geofence_radius_meters, int(data.has_zkteco)))
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=409, detail="Ya existe una sede con ese nombre") from error
    return _to_site(find_site(con, cur.lastrowid))
