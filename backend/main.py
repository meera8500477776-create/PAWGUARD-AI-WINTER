"""Local demo API. Not suitable for public deployment without authentication."""
import os
import sqlite3
import secrets
import hmac
from contextlib import contextmanager,asynccontextmanager
from pathlib import Path
from uuid import uuid4
from datetime import datetime,timezone
from fastapi import FastAPI,HTTPException,Header,Depends
from pydantic import BaseModel,Field
from typing import Literal
from pocs.poc08.rescue import proposal,approve,shelters

DB=Path(os.getenv("PAWGUARD_DB","outputs/backend/pawguard.db"))
TOKEN=os.getenv("PAWGUARD_DEMO_TOKEN") or secrets.token_urlsafe(32)

@contextmanager
def db():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=10)
    c.row_factory=sqlite3.Row
    try:
        c.execute("PRAGMA foreign_keys=ON")
        yield c
        c.commit()
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()

def init():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS reports(id TEXT PRIMARY KEY,species TEXT NOT NULL,description TEXT NOT NULL,lat REAL NOT NULL,lon REAL NOT NULL,created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS missions(id TEXT PRIMARY KEY,report_id TEXT NOT NULL UNIQUE REFERENCES reports(id),shelter_id TEXT NOT NULL,plan_hash TEXT NOT NULL,status TEXT NOT NULL);
        """)

@asynccontextmanager
async def lifespan(app):
    init()
    yield

app=FastAPI(title="PAWGUARD AI local demo",lifespan=lifespan)

def authorized(x_demo_token:str=Header(default="")):
    if not hmac.compare_digest(x_demo_token,TOKEN):
        raise HTTPException(401,"Demo token required")

class Report(BaseModel):
    species:Literal["dog","cat","other"]
    description:str=Field(min_length=1,max_length=500)
    lat:float=Field(ge=-90,le=90)
    lon:float=Field(ge=-180,le=180)

class Mission(BaseModel):
    report_id:str
    shelter_id:str

class Decision(BaseModel):
    decision:Literal["approve","reject"]
    plan_hash:str=Field(min_length=64,max_length=64)

@app.get("/health")
def health():
    return {"status":"ok","mode":"local_demo"}

@app.post("/api/reports",dependencies=[Depends(authorized)],status_code=201)
def create_report(body:Report):
    row={"id":str(uuid4()),**body.model_dump(),"created_at":datetime.now(timezone.utc).isoformat()}
    with db() as c:
        c.execute("INSERT INTO reports VALUES(:id,:species,:description,:lat,:lon,:created_at)",row)
    return {**row,"simulated":True}

@app.get("/api/reports",dependencies=[Depends(authorized)])
def list_reports():
    with db() as c:
        return [{**dict(r),"simulated":True} for r in c.execute("SELECT * FROM reports ORDER BY created_at DESC LIMIT 200")]

@app.get("/api/shelters",dependencies=[Depends(authorized)])
def list_shelters(lat:float,lon:float):
    try: return shelters(lat,lon)
    except ValueError as e: raise HTTPException(422,str(e))

def registered_shelter(c,sid):
    if not c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='shelters'").fetchone(): return ()
    row=c.execute("SELECT capacity,(SELECT count(*) FROM admissions WHERE shelter_id=s.id AND active=1) AS occupied FROM shelters s WHERE id=?",(sid,)).fetchone()
    if not row: return ()
    if row["occupied"]>=row["capacity"]: raise HTTPException(409,"Shelter full")
    return (sid,)

@app.post("/api/missions",dependencies=[Depends(authorized)],status_code=201)
def create_mission(body:Mission):
    with db() as c:
        c.execute("BEGIN IMMEDIATE")
        if not c.execute("SELECT 1 FROM reports WHERE id=?",(body.report_id,)).fetchone():
            raise HTTPException(404,"Report not found")
        registered=registered_shelter(c,body.shelter_id)
        try: plan=proposal(body.report_id,body.shelter_id,registered)
        except ValueError as e: raise HTTPException(422,str(e))
        existing=c.execute("SELECT * FROM missions WHERE report_id=?",(body.report_id,)).fetchone()
        if existing: raise HTTPException(409,"Report already has a mission")
        row={"id":str(uuid4()),"report_id":body.report_id,"shelter_id":body.shelter_id,"plan_hash":plan["plan_hash"],"status":plan["status"]}
        c.execute("INSERT INTO missions VALUES(:id,:report_id,:shelter_id,:plan_hash,:status)",row)
    return {**row,"simulated":True,"dispatched":False}

@app.get("/api/missions",dependencies=[Depends(authorized)])
def list_missions():
    with db() as c:
        return [{**dict(r),"simulated":True,"dispatched":False} for r in c.execute("SELECT * FROM missions LIMIT 200")]

@app.post("/api/missions/{mission_id}/decision",dependencies=[Depends(authorized)])
def decide(mission_id:str,body:Decision):
    with db() as c:
        c.execute("BEGIN IMMEDIATE")
        r=c.execute("SELECT * FROM missions WHERE id=?",(mission_id,)).fetchone()
        if not r: raise HTTPException(404,"Mission not found")
        if r["status"]!="awaiting_human_approval": raise HTTPException(409,"Already decided")
        if not hmac.compare_digest(r["plan_hash"],body.plan_hash): raise HTTPException(409,"Plan hash mismatch")
        if body.decision=="approve":
            registered=registered_shelter(c,r["shelter_id"])
            plan=proposal(r["report_id"],r["shelter_id"],registered)
            try: status=approve(plan,"APPROVE "+body.plan_hash,registered)["status"]
            except ValueError: raise HTTPException(409,"Invalid plan")
        else: status="demo_rejected"
        c.execute("UPDATE missions SET status=? WHERE id=?",(status,mission_id))
    return {**dict(r),"status":status,"simulated":True,"dispatched":False}
