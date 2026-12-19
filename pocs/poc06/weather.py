"""Live Open-Meteo weather and illustrative environmental screening."""
import argparse
import json
import math
from urllib.parse import urlencode
from urllib.request import urlopen
from datetime import datetime, timezone

FIELDS = ["temperature_2m","apparent_temperature","relative_humidity_2m","precipitation","wind_speed_10m"]

def screen(current):
    if any(not isinstance(current.get(k),(int,float)) or not math.isfinite(current[k]) for k in FIELDS):
        return {"level":"unknown","reasons":["Missing or invalid weather measurements"]}
    reasons=[]
    cold=current["apparent_temperature"]
    rain=current["precipitation"]
    wind=current["wind_speed_10m"]
    if cold <= 5: reasons.append("Apparent temperature at or below 5 C")
    if rain >= 1: reasons.append("Precipitation at or above 1 mm per interval")
    if wind >= 30: reasons.append("Wind at or above 30 km/h")
    level="elevated" if cold <= 0 or len(reasons)>=2 else "caution" if reasons else "no_rule_triggered"
    return {"level":level,"reasons":reasons,"warning":"Illustrative environmental rules, not validated animal health thresholds. No rule triggered does not mean safe."}

def fetch(lat,lon):
    if not (-90<=lat<=90 and -180<=lon<=180):
        raise ValueError("Invalid coordinates")
    params={"latitude":lat,"longitude":lon,"current":",".join(FIELDS),
            "hourly":"temperature_2m,precipitation_probability,wind_speed_10m",
            "forecast_days":2,"timezone":"auto","temperature_unit":"celsius",
            "wind_speed_unit":"kmh","precipitation_unit":"mm"}
    with urlopen("https://api.open-meteo.com/v1/forecast?"+urlencode(params),timeout=20) as response:
        data=json.load(response)
    if "current" not in data: raise ValueError("Weather response missing current data")
    return {"source":"Open-Meteo","retrieved_at":datetime.now(timezone.utc).isoformat(),
            "weather":data,"screening":screen(data["current"])}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lat",type=float,required=True)
    p.add_argument("--lon",type=float,required=True)
    a=p.parse_args()
    try: print(json.dumps(fetch(a.lat,a.lon),indent=2))
    except (OSError,ValueError) as e: p.exit(1,"Weather unavailable: "+str(e)+"\n")

if __name__=="__main__":
    main()
