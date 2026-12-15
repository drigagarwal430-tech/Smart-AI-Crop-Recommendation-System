
from database.db_connection import create_connection
from mysql.connector import Error


def _get_or_create_farmer(cursor, farmer_name, location):
    cursor.execute("""SELECT farmer_id FROM farmers
        WHERE LOWER(TRIM(farmer_name))=LOWER(TRIM(%s))
          AND LOWER(TRIM(location))=LOWER(TRIM(%s))
        ORDER BY farmer_id LIMIT 1 FOR UPDATE""", (farmer_name, location))
    row = cursor.fetchone()
    if row:
        farmer_id = row[0]
        cursor.execute(
            "UPDATE farmers SET farmer_name=%s,location=%s WHERE farmer_id=%s",
            (farmer_name, location, farmer_id)
        )
        return farmer_id

    cursor.execute(
        "INSERT INTO farmers (farmer_name,location,land_area) VALUES (%s,%s,NULL)",
        (farmer_name, location)
    )
    return cursor.lastrowid


def save_farmer_details(farmer_name, location):
    connection = create_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()
        _get_or_create_farmer(cursor, farmer_name, location)
        connection.commit()
        return True

    except Error as e:
        connection.rollback()
        print("Error saving farmer details:", e)
        return False

    finally:
        if cursor:
            cursor.close()

        connection.close()


def save_farmer_record(
    farmer_name,
    location,
    nitrogen,
    phosphorus,
    potassium,
    temperature,
    humidity,
    ph,
    rainfall,
    recommended_crop
):
    connection = create_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        farmer_id = _get_or_create_farmer(cursor, farmer_name, location)

        # Keep one current soil/weather row per farmer; update it when inputs change.
        cursor.execute("""SELECT soil_weather_id FROM soil_weather
            WHERE farmer_id=%s ORDER BY created_at DESC, soil_weather_id DESC LIMIT 1 FOR UPDATE""", (farmer_id,))
        soil_row = cursor.fetchone()
        measurements = (nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall)
        if soil_row:
            cursor.execute("""UPDATE soil_weather SET nitrogen=%s,phosphorus=%s,potassium=%s,
                temperature=%s,humidity=%s,ph=%s,rainfall=%s WHERE soil_weather_id=%s""",
                (*measurements, soil_row[0]))
        else:
            cursor.execute("""INSERT INTO soil_weather
                (farmer_id,nitrogen,phosphorus,potassium,temperature,humidity,ph,rainfall)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""", (farmer_id, *measurements))

        # Save crop recommendation
        recommendation_query = """
            INSERT INTO recommendations (
                farmer_id, recommended_crop
            )
            VALUES (%s, %s)
        """

        cursor.execute(
            recommendation_query,
            (farmer_id, recommended_crop)
        )

        connection.commit()

        return True

    except Error as e:
        connection.rollback()
        print("Error saving farmer record:", e)
        return False

    finally:
        if cursor:
            cursor.close()

        connection.close()
