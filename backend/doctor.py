"""Non-destructive diagnostics for the local full application."""
import importlib.util
import sys
from fastapi.testclient import TestClient
from backend.analytics_app import app
from backend import main
def run():
    print("Python:",sys.version)
    print("Database:",main.DB.resolve())
    with TestClient(app) as client:
        print("Health:",client.get("/health").json())
        response=client.get("/openapi.json")
        response.raise_for_status()
        paths=response.json()["paths"]
        required=["/api/auth/login","/api/auth/register","/api/animal-reports","/api/analytics/ml","/api/donations/campaigns","/api/pets/adoption"]
        missing=[p for p in required if p not in paths]
        print("HTTP routes:",len(paths),"Missing required routes:",missing)
        assert not missing
        with main.db() as c:
            print("SQLite integrity:",c.execute("PRAGMA quick_check").fetchone()[0])
            print("Foreign key violations:",len(c.execute("PRAGMA foreign_key_check").fetchall()))
    for name in ("torch","ultralytics","sklearn","strands"):
        print(name,"package present:",importlib.util.find_spec(name) is not None)
    print("Package presence is not proof of successful inference.")
if __name__=="__main__": run()
