# POC-06 Weather
Run from repository root:
```cmd
.venv\Scripts\python -m pocs.poc06.weather --lat 17.385 --lon 78.4867
.venv\Scripts\python -m pytest tests/test_weather.py -q
```
Uses Python standard library and live Open-Meteo forecast API. No API key for eligible non-commercial usage; review https://open-meteo.com/en/terms and attribution requirements before deployment. Coordinates are Hyderabad city-centre example, not a user's precise location. Weather is model-derived, not a sensor reading at the animal. Illustrative screening rules are not clinically validated. Never infer animal health or dispatch rescue from weather alone. Live API call and tests pending verification.
