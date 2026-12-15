"""Area-level model inference and recommendation history persistence."""
from database.db_connection import create_connection
from modules.prediction_engine import recommend_crop
from modules.explanation import explain_prediction


def recommend_for_area(zone_id, measurements, weather):
    prediction, ranking=recommend_crop(measurements["nitrogen"]["mean"],measurements["phosphorus"]["mean"],
       measurements["potassium"]["mean"],weather["temperature"],weather["humidity"],measurements["ph"]["mean"],weather["rainfall"])
    _, explanation=explain_prediction(measurements["nitrogen"]["mean"],measurements["phosphorus"]["mean"],
       measurements["potassium"]["mean"],weather["temperature"],weather["humidity"],measurements["ph"]["mean"],weather["rainfall"])
    conn=create_connection()
    if conn is None: raise RuntimeError("Prediction created, but MySQL is unavailable for history persistence.")
    try:
        cur=conn.cursor()
        cur.execute("""INSERT INTO area_recommendations(zone_id,soil_sample_count,soil_period_start,soil_period_end,
          nitrogen,phosphorus,potassium,ph,temperature,humidity,rainfall,rainfall_period_days,recommended_crop,ranking_json)
          VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
          (zone_id,measurements["sample_count"],min(measurements["sample_dates"]),max(measurements["sample_dates"]),
           measurements["nitrogen"]["mean"],measurements["phosphorus"]["mean"],measurements["potassium"]["mean"],measurements["ph"]["mean"],
           weather["temperature"],weather["humidity"],weather["rainfall"],weather["days"],prediction,
           __import__("json").dumps([(str(c),float(p)) for c,p in ranking])))
        conn.commit()
    except Exception: conn.rollback(); raise
    finally: cur.close(); conn.close()
    return prediction,ranking,explanation
