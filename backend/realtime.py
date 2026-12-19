"""Authorized WebSocket snapshots backed by committed SQLite state."""
import asyncio,time,os,secrets
from datetime import datetime,timezone
from fastapi import APIRouter,Depends,HTTPException,WebSocket,WebSocketDisconnect
from pydantic import BaseModel,Field
from backend import main,auth,missions
router=APIRouter()
def init_realtime():
    with main.db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS demo_locations(mission_id TEXT PRIMARY KEY REFERENCES missions(id),lat REAL NOT NULL,lon REAL NOT NULL,updated_at TEXT NOT NULL)")
class Location(BaseModel):
    lat:float=Field(ge=-90,le=90)
    lon:float=Field(ge=-180,le=180)
@router.put("/api/rescue/{mid}/demo-location")
def location(mid:str,body:Location,user=Depends(auth.require("volunteer"))):
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        m=missions.get_mission(c,mid)
        if m["volunteer_id"]!=user["id"]: raise HTTPException(403,"Not assigned")
        if m["status"] not in {"accepted","en_route","animal_secured"}: raise HTTPException(409,"Mission not active")
        c.execute("INSERT INTO demo_locations VALUES(?,?,?,?) ON CONFLICT(mission_id) DO UPDATE SET lat=excluded.lat,lon=excluded.lon,updated_at=excluded.updated_at",(mid,body.lat,body.lon,datetime.now(timezone.utc).isoformat()))
    return {"simulated":True,"saved":True}
def snapshot(mid,token):
    with main.db() as c:
        u=c.execute("SELECT users.id,role FROM users JOIN sessions ON users.id=sessions.user_id WHERE token_hash=? AND expires>?",(auth.digest(token),int(time.time()))).fetchone()
        if not u: raise HTTPException(401,"Session expired")
        m=missions.get_mission(c,mid)
        if u["role"] not in {"administrator","rescue_coordinator"} and not (u["role"]=="volunteer" and m["volunteer_id"]==u["id"]): raise HTTPException(403,"Permission denied")
        loc=c.execute("SELECT lat,lon,updated_at FROM demo_locations WHERE mission_id=?",(mid,)).fetchone()
        events=[dict(x) for x in c.execute("SELECT id,event,note,created_at FROM mission_events WHERE mission_id=? ORDER BY id DESC LIMIT 100",(mid,))]
        return {"mission_id":mid,"status":m["status"],"location":dict(loc) if loc else None,"events":events[::-1],"simulated":True,"dispatched":False}
@router.websocket("/ws/rescue/{mid}")
async def stream(ws:WebSocket,mid:str):
    origin=ws.headers.get("origin")
    public_key=os.environ.get("PAWGUARD_PUBLIC_KEY")
    if public_key:
        if origin!=os.environ.get("PAWGUARD_PUBLIC_ORIGIN") or not secrets.compare_digest(ws.cookies.get("pawguard_invite",""),public_key):
            await ws.close(code=1008);return
    elif origin and origin not in {"http://localhost:5173","http://127.0.0.1:5173","http://localhost:8000","http://127.0.0.1:8000"}:
        await ws.close(code=1008);return
    await ws.accept()
    try:
        token=await asyncio.wait_for(ws.receive_text(),timeout=5)
        if len(token)>128: await ws.close(code=1008);return
        previous=None
        while True:
            data=await asyncio.to_thread(snapshot,mid,token)
            if data!=previous:
                await asyncio.wait_for(ws.send_json(data),timeout=5)
                previous=data
            try:
                msg=await asyncio.wait_for(ws.receive(),timeout=1)
                if msg["type"]=="websocket.disconnect": return
            except asyncio.TimeoutError: pass
    except WebSocketDisconnect: return
    except (HTTPException,asyncio.TimeoutError):
        await ws.close(code=1008)
