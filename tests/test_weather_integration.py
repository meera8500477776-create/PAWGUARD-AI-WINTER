from fastapi.testclient import TestClient
from backend import main,ai
from backend.analytics_app import app

def test_weather_contract(tmp_path,monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"weather.db")
    def fixture(lat,lon):
        return {"source":"test fixture","weather":{"current":{"temperature_2m":10}},"screening":{"level":"unknown","reasons":[]}}
    monkeypatch.setattr(ai,"fetch",fixture)
    with TestClient(app) as c:
        assert c.get("/api/ai/weather?lat=17&lon=78").status_code==401
        body={"email":"weather@example.com","password":"integration-password-123"}
        assert c.post("/api/auth/register",json=body).status_code==201
        h={"Authorization":"Bearer "+c.post("/api/auth/login",json=body).json()["access_token"]}
        assert c.get("/api/ai/weather?lat=91&lon=78",headers=h).status_code==422
        assert c.get("/api/ai/weather?lat=17&lon=78",headers=h).json()["source"]=="test fixture"
        def unavailable(*args): raise OSError("offline")
        monkeypatch.setattr(ai,"fetch",unavailable)
        assert c.get("/api/ai/weather?lat=17&lon=78",headers=h).status_code==503
        assert c.get("/api/ai/hotspots",headers=h).status_code==403
