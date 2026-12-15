"""Soil sampling and representative zone summaries. pH is averaged in hydrogen-ion space."""
import math
from database.db_connection import create_connection


def add_sample(zone_id, point_id, latitude, longitude, nitrogen, phosphorus, potassium,
               ph, collected_on, source=None, remarks=None):
    if not -90<=float(latitude)<=90 or not -180<=float(longitude)<=180: raise ValueError("Invalid sampling coordinates.")
    if float(ph)<0 or float(ph)>14: raise ValueError("pH must be between 0 and 14.")
    conn=create_connection()
    if conn is None: raise RuntimeError("MySQL unavailable; apply database/area_schema.sql.")
    try:
        cur=conn.cursor()
        cur.execute("""INSERT INTO soil_samples(zone_id,point_identifier,latitude,longitude,nitrogen,phosphorus,potassium,ph,collected_on,source,remarks,is_current)
          VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,1)
          ON DUPLICATE KEY UPDATE latitude=VALUES(latitude),longitude=VALUES(longitude),
          nitrogen=VALUES(nitrogen),phosphorus=VALUES(phosphorus),potassium=VALUES(potassium),
          ph=VALUES(ph),source=VALUES(source),remarks=VALUES(remarks),is_current=1""",
          (zone_id,point_id,float(latitude),float(longitude),float(nitrogen),float(phosphorus),float(potassium),float(ph),collected_on,source,remarks))
        conn.commit(); return cur.lastrowid
    except Exception: conn.rollback(); raise
    finally: cur.close(); conn.close()


def get_samples(zone_id):
    conn=create_connection()
    if conn is None: return []
    try:
        cur=conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM soil_samples WHERE zone_id=%s ORDER BY collected_on DESC,sample_id DESC",(zone_id,))
        return cur.fetchall()
    finally: cur.close(); conn.close()


def representative_measurements(zone_id):
    rows=[row for row in get_samples(zone_id) if row.get("is_current", True)]
    if not rows: return None
    out={"sample_count":len(rows),"sample_dates":[str(r["collected_on"]) for r in rows]}
    for key in ("nitrogen","phosphorus","potassium"):
        vals=[float(r[key]) for r in rows]
        out[key]={"mean":sum(vals)/len(vals),"min":min(vals),"max":max(vals),"stddev":(sum((x-sum(vals)/len(vals))**2 for x in vals)/len(vals))**.5}
    phs=[float(r["ph"]) for r in rows]
    out["ph"]={"mean":-math.log10(sum(10**(-x) for x in phs)/len(phs)),"min":min(phs),"max":max(phs),"stddev":(sum((x-sum(phs)/len(phs))**2 for x in phs)/len(phs))**.5}
    return out
