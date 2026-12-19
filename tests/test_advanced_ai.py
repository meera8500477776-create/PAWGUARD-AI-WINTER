from fastapi.testclient import TestClient
from backend import main
from backend.advanced_app import app
def test_advanced_access(tmp_path,monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"test.db")
    with TestClient(app) as c:
        assert c.post("/api/ai/reports/x/classify").status_code==401
        body={"email":"test@example.com","password":"test-password-123"}
        assert c.post("/api/auth/register",json=body).status_code==201
        h={"Authorization":"Bearer "+c.post("/api/auth/login",json=body).json()["access_token"]}
        assert c.post("/api/ai/reports/x/pose",headers=h).status_code==404
        assert c.post("/api/ai/reports/x/match",headers=h).status_code==403
        assert c.post("/api/ai/reports/x/agent",headers=h).status_code==403
