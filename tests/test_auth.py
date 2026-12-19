from fastapi.testclient import TestClient
from backend import main
from backend.secure import app

def test_citizen_session(tmp_path,monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"auth.db")
    with TestClient(app) as c:
        body={"email":"demo@example.com","password":"test-password-123"}
        assert c.post("/api/auth/register",json=body).status_code==201
        assert c.post("/api/auth/login",json={**body,"password":"wrong-password"}).status_code==401
        token=c.post("/api/auth/login",json=body).json()["access_token"]
        h={"Authorization":"Bearer "+token}
        assert c.get("/api/auth/me",headers=h).json()["role"]=="citizen"
        assert c.get("/api/missions",headers=h).status_code==403
        assert c.post("/api/auth/logout",headers=h).status_code==200
        assert c.get("/api/auth/me",headers=h).status_code==401
