import os
import json
import hmac
import hashlib
import urllib.request
from datetime import datetime, timezone

# Координати на град Смолян
LAT = 41.5774
LON = 24.7011
CITY = "Smolyan"

# Безплатен сателитен модел CAMS (Copernicus Atmosphere Monitoring Service)
URL = (
    f"https://air-quality-api.open-meteo.com/v1/air-quality"
    f"?latitude={LAT}&longitude={LON}&current=pm2_5,nitrogen_dioxide,european_aqi"
)

req = urllib.request.urlopen(URL, timeout=15)
raw_data = json.loads(req.read().decode("utf-8"))
current = raw_data.get("current", {})

pm25 = round(float(current.get("pm2_5", 0.0)), 1)
no2 = round(float(current.get("nitrogen_dioxide", 0.0)), 1)
aqi = int(current.get("european_aqi", 0))
timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

secret_key = os.environ.get("HMAC_SECRET", "Smolyan_IoT_Thesis_2026_SecretKey").encode("utf-8")

# Същият каноничен формат като в C++ кода на ESP32-C6:
# city|timestamp|pm25|no2|aqi
payload_to_sign = f"{CITY}|{timestamp}|{pm25:.1f}|{no2:.1f}|{aqi}".encode("utf-8")
signature = hmac.new(secret_key, payload_to_sign, hashlib.sha256).hexdigest()

output = {
    "city": CITY,
    "timestamp": timestamp,
    "pm25": pm25,
    "no2": no2,
    "aqi": aqi,
    "hmac": signature
}

with open("satellite_data.json", "w", encoding="utf-8") as f:
    json.dump(output, f, indent=2)

print("Updated satellite_data.json:", output)
