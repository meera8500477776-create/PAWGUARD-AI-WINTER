"""Authenticated local API entry point; legacy main entry point is demo-only."""
from contextlib import asynccontextmanager
from fastapi import FastAPI,Depends
from backend import main,auth

@asynccontextmanager
async def lifespan(app):
    main.init()
    auth.init_auth()
    yield

app=FastAPI(title="PAWGUARD authenticated local prototype",lifespan=lifespan)
app.include_router(auth.router)
app.get("/health")(main.health)
app.post("/api/reports",status_code=201,dependencies=[Depends(auth.current_user)])(main.create_report)
app.get("/api/reports",dependencies=[Depends(auth.require("rescue_coordinator","administrator"))])(main.list_reports)
app.get("/api/shelters",dependencies=[Depends(auth.current_user)])(main.list_shelters)
app.post("/api/missions",status_code=201,dependencies=[Depends(auth.require("rescue_coordinator","administrator"))])(main.create_mission)
app.get("/api/missions",dependencies=[Depends(auth.require("rescue_coordinator","administrator"))])(main.list_missions)
app.post("/api/missions/{mission_id}/decision",dependencies=[Depends(auth.require("rescue_coordinator","administrator"))])(main.decide)
