"""Simulated mission lifecycle with transactional authorization and audit."""
from datetime import datetime,timezone
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from typing import Literal
from backend import main,auth

router=APIRouter(prefix="/api/rescue")
coordinator=auth.require("administrator","rescue_coordinator")
def init_missions():
    with main.db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS assignments(mission_id TEXT PRIMARY KEY REFERENCES missions(id), volunteer_id TEXT NOT NULL REFERENCES users(id));
        CREATE TABLE IF NOT EXISTS mission_events(id INTEGER PRIMARY KEY AUTOINCREMENT,mission_id TEXT NOT NULL REFERENCES missions(id),actor TEXT NOT NULL,event TEXT NOT NULL,note TEXT NOT NULL,created_at TEXT NOT NULL);
        """)

def event(c,mid,user,status,note=""):
    c.execute("INSERT INTO mission_events(mission_id,actor,event,note,created_at) VALUES(?,?,?,?,?)",(mid,user["id"],status,note,datetime.now(timezone.utc).isoformat()))

def get_mission(c,mid):
    row=c.execute("SELECT m.*,a.volunteer_id FROM missions m LEFT JOIN assignments a ON a.mission_id=m.id WHERE m.id=?",(mid,)).fetchone()
    if not row: raise HTTPException(404,"Mission not found")
    return dict(row)

class Assignment(BaseModel):
    volunteer_id:str
class Update(BaseModel):
    status:Literal["accepted","en_route","animal_secured","at_shelter","completed","cancelled"]
    note:str=Field(default="",max_length=500)

@router.post("/{mid}/assign")
def assign(mid:str,body:Assignment,user=Depends(coordinator)):
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        m=get_mission(c,mid)
        if m["status"]!="demo_approved": raise HTTPException(409,"Approved mission required")
        v=c.execute("SELECT role FROM users WHERE id=?",(body.volunteer_id,)).fetchone()
        if not v or v["role"]!="volunteer": raise HTTPException(422,"Volunteer required")
        if c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='volunteers'").fetchone():
            available=c.execute("SELECT available FROM volunteers WHERE user_id=?",(body.volunteer_id,)).fetchone()
            if not available or not available["available"]: raise HTTPException(409,"Volunteer unavailable")
        c.execute("INSERT INTO assignments VALUES(?,?)",(mid,body.volunteer_id))
        c.execute("UPDATE missions SET status='assigned' WHERE id=?",(mid,))
        event(c,mid,user,"assigned")
    return {"id":mid,"status":"assigned","simulated":True,"dispatched":False}

TRANSITIONS={"assigned":"accepted","accepted":"en_route","en_route":"animal_secured","animal_secured":"at_shelter","at_shelter":"completed"}
@router.post("/{mid}/status")
def update(mid:str,body:Update,user=Depends(auth.current_user)):
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        m=get_mission(c,mid)
        privileged=user["role"] in {"administrator","rescue_coordinator"}
        assigned=user["role"]=="volunteer" and m["volunteer_id"]==user["id"]
        if not (privileged or assigned): raise HTTPException(403,"Not authorized")
        if body.status=="cancelled":
            if not privileged: raise HTTPException(403,"Coordinator cancellation required")
            if m["status"] not in {"demo_approved",*TRANSITIONS}: raise HTTPException(409,"Cannot cancel this state")
            if not body.note.strip(): raise HTTPException(422,"Cancellation reason required")
        elif not assigned or TRANSITIONS.get(m["status"])!=body.status:
            raise HTTPException(409,"Invalid transition or volunteer required")
        c.execute("UPDATE missions SET status=? WHERE id=?",(body.status,mid))
        event(c,mid,user,body.status,body.note)
    return {"id":mid,"status":body.status,"simulated":True,"dispatched":False}

@router.get("")
def list_assigned(user=Depends(auth.current_user)):
    with main.db() as c:
        sql="SELECT m.*,a.volunteer_id FROM missions m LEFT JOIN assignments a ON a.mission_id=m.id"
        if user["role"] in {"administrator","rescue_coordinator"}: rows=c.execute(sql+" LIMIT 200")
        elif user["role"]=="volunteer": rows=c.execute(sql+" WHERE a.volunteer_id=? LIMIT 200",(user["id"],))
        else: raise HTTPException(403,"Permission denied")
        return [{**dict(r),"simulated":True,"dispatched":False} for r in rows]

@router.get("/{mid}/history")
def history(mid:str,user=Depends(auth.current_user)):
    with main.db() as c:
        m=get_mission(c,mid)
        if user["role"] not in {"administrator","rescue_coordinator"} and not (user["role"]=="volunteer" and m["volunteer_id"]==user["id"]): raise HTTPException(403,"Permission denied")
        return {"simulated":True,"events":[dict(r) for r in c.execute("SELECT * FROM mission_events WHERE mission_id=? ORDER BY id",(mid,))]}
