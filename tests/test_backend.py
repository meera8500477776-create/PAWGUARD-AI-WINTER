from fastapi.testclient import TestClient
from backend import main

def test_mission_flow(tmp_path,monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"test.db")
    monkeypatch.setattr(main,"TOKEN","test-token")
    headers={"x-demo-token":"test-token"}
    with TestClient(main.app) as c:
        assert c.get("/api/reports").status_code==401
        report=c.post("/api/reports",headers=headers,json={"species":"dog","description":"fictional","lat":17.385,"lon":78.4867})
        assert report.status_code==201
        payload={"report_id":report.json()["id"],"shelter_id":"DEMO-S1"}
        m=c.post("/api/missions",headers=headers,json=payload)
        assert m.status_code==201
        assert c.post("/api/missions",headers=headers,json=payload).status_code==409
        row=m.json()
        url="/api/missions/"+row["id"]+"/decision"
        assert c.post(url,headers=headers,json={"decision":"approve","plan_hash":"0"*64}).status_code==409
        result=c.post(url,headers=headers,json={"decision":"approve","plan_hash":row["plan_hash"]})
        assert result.status_code==200
        assert result.json()["status"]=="demo_approved"
        assert result.json()["dispatched"] is False
        assert c.post(url,headers=headers,json={"decision":"reject","plan_hash":row["plan_hash"]}).status_code==409
