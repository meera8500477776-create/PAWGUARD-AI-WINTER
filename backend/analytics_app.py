from backend.realtime_app import app
from backend.analytics import router
app.include_router(router)

from backend.movement import router as movement_router
app.include_router(movement_router)

from fastapi import Depends
from backend import auth, main
from backend.demo_seed import seed

@app.post("/api/demo/seed")
def prepare_demo(user=Depends(auth.require("administrator"))):
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        seed(c,user["id"])
    return {"status":"ready","simulated":True}

from datetime import datetime, timezone

@app.get("/api/demo/readiness")
def demo_readiness(user=Depends(auth.current_user)):
    """Live, non-fabricated capability readiness for guided reviewers."""
    from pathlib import Path
    import importlib.util, os
    classifier = Path(os.getenv("PAWGUARD_CLASSIFIER", "outputs/poc02/model.pt"))
    pose = os.getenv("PAWGUARD_POSE_ONNX", "")
    def installed(module):
        return importlib.util.find_spec(module) is not None
    with main.db() as c:
        fixtures = {
            "fictional_shelters": c.execute("SELECT COUNT(*) FROM shelters WHERE id LIKE 'demo-shelter-%'").fetchone()[0],
            "fictional_adoption_listings": c.execute("SELECT COUNT(*) FROM adoption_listings WHERE id LIKE 'demo-listing-%'").fetchone()[0],
            "fictional_campaigns": c.execute("SELECT COUNT(*) FROM campaigns WHERE id LIKE 'demo-campaign-%'").fetchone()[0],
        }
        user_reports = c.execute("SELECT COUNT(*) FROM report_details").fetchone()[0]
    return {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "features": {
            "authentication": {"status": "available", "detail": "Authenticated server session"},
            "animal_reports": {"status": "available", "detail": str(user_reports)+" stored photograph reports; upload your own permitted photo"},
            "vision_workflows": {"status": "runtime_verification_required", "detail": "Detection, classification, pose and segmentation must be verified on permitted real images; no fake predictions"},
            "animal_detection": {"status": "runtime_dependencies_present" if installed("ultralytics") else "requires_local_dependency", "detail": "YOLO11 weights and real inference are not guaranteed by package presence"},
            "animal_classification": {"status": "checkpoint_present" if classifier.is_file() else "pretrained_runtime_unverified" if installed("torch") and installed("torchvision") else "requires_local_dependency", "detail": "Custom checkpoint preferred; otherwise general ImageNet fallback requires dependencies, weights and successful inference"},
            "weather": {"status": "requires_live_request", "detail": "Open-Meteo network call must succeed; screening rules are illustrative"},
            "rescue_routes": {"status": "interactive_map", "detail": "Routing preview may need network access; simulated incidents only"},
            "volunteer_tracking": {"status": "simulated_only", "detail": "Volunteer location and mission progression are not real dispatch"},
            "shelters": {"status": "public_directory_and_fictional_capacity", "detail": "Real public contact links are not connected to availability"},
            "missing_matching": {"status": "runtime_dependencies_present" if installed("torch") else "requires_local_dependency", "detail": "Visual similarity only; never verifies identity"},
            "adoption": {"status": "simulated_only", "detail": str(fixtures["fictional_adoption_listings"])+" fictional listings"},
            "campaigns": {"status": "simulated_only", "detail": str(fixtures["fictional_campaigns"])+" fictional campaigns; no money is processed"},
            "analytics": {"status": "database_derived", "detail": "Dashboard aggregates saved records; no fabricated evaluation scores"},
            "pose": {"status": "checkpoint_configured" if pose and Path(pose).is_file() else "checkpoint_unverified", "detail": "Requires a real local ONNX model and inference verification"}
        },
        "fixtures": fixtures,
        "simulated_operations": True,
        "payment_processing": False,
        "real_dispatch": False
    }
