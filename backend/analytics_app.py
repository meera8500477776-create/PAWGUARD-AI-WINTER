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
