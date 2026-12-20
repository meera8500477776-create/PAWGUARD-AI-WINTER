"""Live API integration evidence, isolated temporary database and uploads."""
import json
import tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from backend import main, reports
from backend.analytics_app import app

def run():
    out = Path("outputs/live-verification")
    evidence = {}
    with tempfile.TemporaryDirectory() as tmp:
        main.DB = Path(tmp)/"test.db"
        reports.ROOT = Path(tmp)/"uploads"
        with TestClient(app) as client:
            credentials = {"email":"live@example.test","password":"Live-verification-password-123"}
            assert client.post("/api/auth/register",json=credentials).status_code == 201
            token = client.post("/api/auth/login",json=credentials).json()["access_token"]
            headers = {"Authorization":"Bearer "+token}
            with (out/"dog.jpg").open("rb") as photo:
                response = client.post("/api/animal-reports",headers=headers,data={"species":"dog","description":"Public sample test only","lat":17.385,"lon":78.4867},files={"image":("dog.jpg",photo,"image/jpeg")})
            assert response.status_code == 201, response.text
            rid = response.json()["id"]
            assert client.get(f"/api/animal-reports/{rid}/image",headers=headers).status_code == 200
            for action in ("detect","classify","segment"):
                url = f"/api/ai/reports/{rid}/{action}"
                assert client.post(url).status_code == 401
                response = client.post(url,headers=headers)
                assert response.status_code == 200, response.text
                evidence[action] = response.json()
                (out/"authenticated-results.json").write_text(json.dumps(evidence,indent=2))
            assert any(d["species"]=="dog" for d in evidence["detect"]["detections"])
            assert evidence["classify"]["prediction"]=="Samoyed"
            dogs = [s for s in evidence["segment"]["segments"] if s["species"] == "dog"]
            assert dogs and all(len(s["polygon_normalized"]) >= 3 for s in dogs)
            assert all(0 <= v <= 1 for s in dogs for p in s["polygon_normalized"] for v in p)
if __name__ == "__main__":
    run()
