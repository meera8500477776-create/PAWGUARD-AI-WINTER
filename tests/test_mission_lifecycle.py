from fastapi.testclient import TestClient
from backend import main,auth
from backend.analytics_app import app
def test_lifecycle(tmp_path,monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"rescue.db")
    with TestClient(app) as c:
        with main.db() as db:
            for uid,role in [("a","administrator"),("v","volunteer")]:
                db.execute("INSERT INTO users VALUES(?,?,?,?)",(uid,uid+"@example.com",auth.password_hash("test-password-123"),role))
            db.execute("INSERT INTO reports VALUES(?,?,?,?,?,?)",("r","dog","demo",0,0,"2026-01-01"))
            db.execute("INSERT INTO missions VALUES(?,?,?,?,?)",("m","r","DEMO-S1","0"*64,"demo_approved"))
        def headers(uid):
            t=c.post("/api/auth/login",json={"email":uid+"@example.com","password":"test-password-123"}).json()["access_token"]
            return {"Authorization":"Bearer "+t}
        a,v=headers("a"),headers("v")
        assert c.post("/api/rescue/m/assign",headers=v,json={"volunteer_id":"v"}).status_code==403
        assert c.post("/api/rescue/m/assign",headers=a,json={"volunteer_id":"v"}).status_code==409
        assert c.put("/api/community/volunteers/me",headers=v,json={"display_name":"Demo volunteer","available":True}).status_code==200
        assert c.post("/api/rescue/m/assign",headers=a,json={"volunteer_id":"v"}).status_code==200
        assert c.post("/api/rescue/m/status",headers=v,json={"status":"completed"}).status_code==409
        for state in ["accepted","en_route","animal_secured","at_shelter","completed"]:
            result=c.post("/api/rescue/m/status",headers=v,json={"status":state})
            assert result.status_code==200
            assert result.json()["dispatched"] is False
        assert len(c.get("/api/rescue/m/history",headers=a).json()["events"])==6
        assert c.post("/api/rescue/m/status",headers=a,json={"status":"cancelled","note":"demo"}).status_code==409
