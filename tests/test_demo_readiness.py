"""Live demo readiness must describe real runtime state, not fabricated outcomes."""
from fastapi.testclient import TestClient
from backend import main, auth
from backend.analytics_app import app

def test_readiness_is_authenticated_and_labels_simulations(tmp_path, monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"ready.db")
    with TestClient(app) as client:
        response=client.get("/api/demo/readiness")
        assert response.status_code==401
        email="ready@example.invalid"
        pw="Ready-for-demo-testing-only-123"
        assert client.post("/api/auth/register",json={"email":email,"password":pw}).status_code==201
        logged=client.post("/api/auth/login",json={"email":email,"password":pw})
        assert logged.status_code==200
        headers={"Authorization":"Bearer "+logged.json()["access_token"]}
        result=client.get("/api/demo/readiness",headers=headers)
        assert result.status_code==200
        body=result.json()
        assert body["simulated_operations"] is True
        assert body["payment_processing"] is False
        assert body["real_dispatch"] is False
        assert body["features"]["weather"]["status"]=="requires_live_request"
        assert body["features"]["adoption"]["status"]=="simulated_only"
        assert body["features"]["analytics"]["status"]=="database_derived"
        assert body["fixtures"]=={"fictional_shelters":0,"fictional_adoption_listings":0,"fictional_campaigns":0}
        assert "animal_detection" in body["features"]
        assert body["features"]["animal_classification"]["status"] in {"checkpoint_present","pretrained_runtime_unverified","requires_local_dependency"}
