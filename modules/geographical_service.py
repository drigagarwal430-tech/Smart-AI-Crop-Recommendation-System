"""Coordinate utilities and Open-Meteo geocoding (no bundled guessed locations)."""
from math import asin, cos, radians, sin, sqrt
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import json


def validate_coordinates(latitude, longitude):
    latitude, longitude = float(latitude), float(longitude)
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        raise ValueError("Latitude must be -90..90 and longitude -180..180.")
    return latitude, longitude


def distance_km(lat1, lon1, lat2, lon2):
    lat1, lon1 = validate_coordinates(lat1, lon1)
    lat2, lon2 = validate_coordinates(lat2, lon2)
    dlat, dlon = radians(lat2-lat1), radians(lon2-lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    return 6371.0088 * 2 * asin(sqrt(a))


def geocode(query, count=10):
    """Search Open-Meteo geocoding; coordinates are returned by the provider."""
    params = urlencode({"name": query, "count": count, "language": "en", "format": "json"})
    req = Request(f"https://geocoding-api.open-meteo.com/v1/search?{params}", headers={"User-Agent": "SmartCropAI/1.0"})
    with urlopen(req, timeout=15) as response:
        data = json.loads(response.read().decode("utf-8"))
    return data.get("results", [])
