"""Open-Meteo daily observations. Model rainfall is explicitly a 30-day sum."""
from datetime import date, timedelta
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import json
from database.db_connection import create_connection

MODEL_RAINFALL_DAYS=30


def fetch_daily_weather(latitude, longitude, start_date=None, end_date=None):
    start_date=start_date or (date.today()-timedelta(days=30))
    end_date=end_date or date.today()
    params=urlencode({"latitude":latitude,"longitude":longitude,"start_date":start_date,"end_date":end_date,
       "daily":"temperature_2m_mean,relative_humidity_2m_mean,precipitation_sum","timezone":"auto"})
    req=Request(f"https://archive-api.open-meteo.com/v1/archive?{params}",headers={"User-Agent":"SmartCropAI/1.0"})
    with urlopen(req,timeout=20) as response: data=json.loads(response.read().decode("utf-8"))
    daily=data.get("daily",{}); result=[]
    for i,day in enumerate(daily.get("time",[])):
        vals=[daily.get(k,[None]*len(daily["time"]))[i] for k in ("temperature_2m_mean","relative_humidity_2m_mean","precipitation_sum")]
        if any(v is None for v in vals): continue
        result.append({"observed_on":day,"temperature":vals[0],"humidity":vals[1],"precipitation_mm":vals[2],"source":"Open-Meteo Historical Weather API"})
    if not result: raise ValueError("Open-Meteo returned no complete daily weather records for this period.")
    return result


def store_weather(zone_id, records):
    conn=create_connection()
    if conn is None: raise RuntimeError("MySQL unavailable; apply database/area_schema.sql.")
    try:
        cur=conn.cursor()
        cur.executemany("""INSERT INTO weather_records(zone_id,observed_on,temperature,humidity,precipitation_mm,source)
          VALUES(%s,%s,%s,%s,%s,%s) ON DUPLICATE KEY UPDATE temperature=VALUES(temperature),humidity=VALUES(humidity),precipitation_mm=VALUES(precipitation_mm),source=VALUES(source)""",
          [(zone_id,r["observed_on"],r["temperature"],r["humidity"],r["precipitation_mm"],r["source"]) for r in records])
        conn.commit()
    except Exception: conn.rollback(); raise
    finally: cur.close(); conn.close()


def get_model_weather(zone_id):
    """Use the latest 30 complete days; don't pass a single day's rain to the model."""
    conn=create_connection()
    if conn is None: return None
    try:
        cur=conn.cursor(dictionary=True)
        cur.execute("""SELECT observed_on,temperature,humidity,precipitation_mm FROM weather_records
          WHERE zone_id=%s ORDER BY observed_on DESC LIMIT %s""",(zone_id,MODEL_RAINFALL_DAYS))
        rows=cur.fetchall()
    finally: cur.close(); conn.close()
    if len(rows)<MODEL_RAINFALL_DAYS: return None
    return {"temperature":sum(float(r["temperature"]) for r in rows)/len(rows),
      "humidity":sum(float(r["humidity"]) for r in rows)/len(rows),
      "rainfall":sum(float(r["precipitation_mm"]) for r in rows),
      "period_start":str(min(r["observed_on"] for r in rows)),"period_end":str(max(r["observed_on"] for r in rows)),"days":len(rows)}
