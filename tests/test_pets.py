from fastapi.testclient import TestClient
from backend import main
from backend.pets_app import app
def test_pets_access(tmp_path,monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"pets.db")
    with TestClient(app) as c:
        assert c.get("/api/pets/adoption").status_code==401
        body={"email":"pet@example.com","password":"test-password-123"}
        assert c.post("/api/auth/register",json=body).status_code==201
        h={"Authorization":"Bearer "+c.post("/api/auth/login",json=body).json()["access_token"]}
        assert c.get("/api/pets/adoption",headers=h).json()==[]
        assert c.post("/api/pets/missing",headers=h,json={"report_id":"absent","name":"Snowy"}).status_code==404
        assert c.post("/api/pets/missing/x/match",headers=h).status_code==403
        assert c.post("/api/pets/adoption/x/apply",headers=h,json={"note":"Demo"}).status_code==409
