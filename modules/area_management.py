"""Parameterized CRUD and status operations for FasalMitra farming zones."""
from mysql.connector import IntegrityError

from database.db_connection import create_connection
from modules.geographical_service import distance_km, validate_coordinates


def _connection():
    conn = create_connection()
    if conn is None:
        raise RuntimeError("MySQL unavailable. Check MYSQL_PASSWORD and apply the area schema.")
    return conn


def register_zone(name, state, district, block, locality, latitude, longitude,
                  verified=False, boundary_geojson=None, notes=None,
                  coverage_description=None):
    """Create a zone in Pending status. `verified` is retained for old callers and ignored."""
    lat, lon = validate_coordinates(latitude, longitude)
    fields = [str(v).strip() for v in (name, state, district, locality)]
    if not all(fields):
        raise ValueError("Zone name, state, district, and locality are required.")
    if len(fields[0]) > 160 or len(fields[3]) > 160:
        raise ValueError("Zone name and locality must be 160 characters or fewer.")
    conn = _connection()
    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""INSERT INTO farming_zones
          (zone_name,state_name,district_name,block_name,locality_name,latitude,longitude,
           is_verified,is_active,boundary_geojson,notes,coverage_description)
          VALUES (%s,%s,%s,%s,%s,%s,%s,0,1,%s,%s,%s)""",
          (fields[0], fields[1], fields[2], str(block or "").strip(), fields[3], lat, lon,
           boundary_geojson, notes, coverage_description))
        conn.commit()
        return cur.lastrowid
    except IntegrityError as exc:
        conn.rollback()
        raise ValueError("An area with this state, district, locality, and zone name already exists.") from exc
    except Exception:
        conn.rollback()
        raise
    finally:
        if cur: cur.close()
        conn.close()


def update_zone(zone_id, name, state, district, block, locality, latitude, longitude,
                coverage_description=None, notes=None):
    lat, lon = validate_coordinates(latitude, longitude)
    fields = [str(v).strip() for v in (name, state, district, locality)]
    if not all(fields):
        raise ValueError("Zone name, state, district, and locality are required.")
    conn = _connection()
    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""UPDATE farming_zones SET zone_name=%s,state_name=%s,district_name=%s,
          block_name=%s,locality_name=%s,latitude=%s,longitude=%s,
          coverage_description=%s,notes=%s WHERE zone_id=%s""",
          (fields[0], fields[1], fields[2], str(block or "").strip(), fields[3], lat, lon,
           coverage_description, notes, zone_id))
        # MySQL reports rowcount=0 when the record exists but submitted details
        # are identical. The following status update is still allowed to run.
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        if cur: cur.close()
        conn.close()


def set_zone_status(zone_id, status):
    mapping = {"Pending": (0, 1), "Verified": (1, 1), "Inactive": (0, 0)}
    if status not in mapping:
        raise ValueError("Status must be Pending, Verified, or Inactive.")
    verified, active = mapping[status]
    return _write("UPDATE farming_zones SET is_verified=%s,is_active=%s WHERE zone_id=%s",
                  (verified, active, zone_id))


def set_zone_verified(zone_id, verified):
    return set_zone_status(zone_id, "Verified" if verified else "Pending")


def _write(sql, values):
    conn = _connection()
    cur = None
    try:
        cur = conn.cursor()
        cur.execute(sql, values)
        conn.commit()
        return cur.rowcount
    except Exception:
        conn.rollback()
        raise
    finally:
        if cur: cur.close()
        conn.close()


def list_zones(state=None, district=None, verified_only=False, reference=None, radius_km=None,
               include_inactive=False, search=None):
    conn = _connection()
    cur = None
    try:
        cur = conn.cursor(dictionary=True)
        clauses, args = [], []
        if not include_inactive:
            clauses.append("is_active=1")
        if verified_only:
            clauses.append("is_verified=1 AND is_active=1")
        if state:
            clauses.append("state_name=%s"); args.append(state)
        if district:
            clauses.append("district_name=%s"); args.append(district)
        if search:
            clauses.append("(zone_name LIKE %s OR locality_name LIKE %s OR district_name LIKE %s)")
            term = f"%{search.strip()}%"; args.extend([term, term, term])
        sql = "SELECT * FROM farming_zones"
        if clauses: sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY district_name,locality_name,zone_name"
        cur.execute(sql, args)
        rows = cur.fetchall()
        for row in rows:
            row["status"] = "Inactive" if not row["is_active"] else ("Verified" if row["is_verified"] else "Pending")
        if reference:
            for row in rows:
                row["distance_km"] = distance_km(*reference, row["latitude"], row["longitude"])
            if radius_km is not None:
                rows = [row for row in rows if row["distance_km"] <= radius_km]
            rows.sort(key=lambda row: row["distance_km"])
        return rows
    finally:
        if cur: cur.close()
        conn.close()


def deactivate_zone(zone_id):
    return set_zone_status(zone_id, "Inactive")
