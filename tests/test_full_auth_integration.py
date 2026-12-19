from fastapi.testclient import TestClient
from backend import main
from backend.analytics_app import app

def test_full_auth(tmp_path,monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"integration.db")
    with TestClient(app) as c:
        assert c.get("/health").status_code==200
        body={"email":"integration@example.com","password":"integration-password-123"}
        assert c.post("/api/auth/register",json=body).status_code==201
        assert c.post("/api/auth/register",json=body).status_code==409
        assert c.post("/api/auth/login",json={**body,"password":"incorrect-password"}).status_code==401
        login=c.post("/api/auth/login",json=body)
        assert login.status_code==200
        h={"Authorization":"Bearer "+login.json()["access_token"]}
        assert c.get("/api/auth/me",headers=h).json()["role"]=="citizen"
        assert c.get("/api/animal-reports",headers=h).json()==[]
        assert c.get("/api/analytics/overview",headers=h).status_code==403
        assert c.post("/api/auth/logout",headers=h).status_code==200
        assert c.get("/api/auth/me",headers=h).status_code==401
