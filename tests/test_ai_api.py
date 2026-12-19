from fastapi.testclient import TestClient
from backend import main
from backend.ai_app import app

def test_ai_access(tmp_path,monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"ai.db")
    with TestClient(app) as c:
        assert c.get("/api/ai/status").status_code==401
        body={"email":"ai@example.com","password":"test-password-123"}
        assert c.post("/api/auth/register",json=body).status_code==201
        h={"Authorization":"Bearer "+c.post("/api/auth/login",json=body).json()["access_token"]}
        assert c.get("/api/ai/status",headers=h).status_code==200
        assert c.post("/api/ai/reports/missing/detect",headers=h).status_code==404
        assert c.get("/api/ai/weather?lat=91&lon=0",headers=h).status_code==422
        assert c.get("/api/ai/hotspots",headers=h).status_code==403
