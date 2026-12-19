"""Fictional shelter and volunteer registry."""
import math,secrets
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from backend import main,auth
router=APIRouter(prefix="/api/community")
def init_community():
    with main.db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS shelters(id TEXT PRIMARY KEY,owner TEXT NOT NULL REFERENCES users(id),name TEXT NOT NULL,lat REAL NOT NULL,lon REAL NOT NULL,capacity INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS admissions(id TEXT PRIMARY KEY,shelter_id TEXT NOT NULL REFERENCES shelters(id),mission_id TEXT UNIQUE NOT NULL REFERENCES missions(id),active INTEGER NOT NULL DEFAULT 1);
        CREATE TABLE IF NOT EXISTS volunteers(user_id TEXT PRIMARY KEY REFERENCES users(id),display_name TEXT NOT NULL,available INTEGER NOT NULL);
        """)
class Shelter(BaseModel):
    name:str=Field(min_length=1,max_length=100)
    lat:float=Field(ge=-90,le=90)
    lon:float=Field(ge=-180,le=180)
    capacity:int=Field(ge=1,le=1000)
class Volunteer(BaseModel):
    display_name:str=Field(min_length=1,max_length=80)
    available:bool
class Admission(BaseModel):
    mission_id:str
def distance(lat,lon,a,b):
    p,q=math.radians(lat),math.radians(a)
    h=math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(math.radians(b-lon)/2)**2
    return 6371*2*math.asin(math.sqrt(min(1,max(0,h))))
@router.post("/shelters",status_code=201)
def create_shelter(body:Shelter,user=Depends(auth.require("shelter_manager","administrator"))):
    sid=secrets.token_hex(16)
    with main.db() as c:
        c.execute("INSERT INTO shelters VALUES(?,?,?,?,?,?)",(sid,user["id"],body.name,body.lat,body.lon,body.capacity))
    return {"id":sid,"simulated":True}
@router.get("/shelters")
def list_shelters(lat:float,lon:float,user=Depends(auth.current_user)):
    if not (-90<=lat<=90 and -180<=lon<=180): raise HTTPException(422,"Invalid coordinates")
    with main.db() as c:
        rows=c.execute("SELECT s.id,s.name,s.lat,s.lon,s.capacity,(SELECT count(*) FROM admissions a WHERE a.shelter_id=s.id AND a.active=1) AS occupied FROM shelters s LIMIT 200").fetchall()
    return sorted([{**dict(x),"available":x["capacity"]-x["occupied"],"distance_km":round(distance(lat,lon,x["lat"],x["lon"]),2),"simulated":True} for x in rows],key=lambda x:(x["available"]<=0,x["distance_km"]))
def managed(c,sid,user):
    s=c.execute("SELECT * FROM shelters WHERE id=?",(sid,)).fetchone()
    if not s or (s["owner"]!=user["id"] and user["role"]!="administrator"): raise HTTPException(404,"Shelter not found")
    return s
@router.post("/shelters/{sid}/admissions",status_code=201)
def admit(sid:str,body:Admission,user=Depends(auth.require("shelter_manager","administrator"))):
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        s=managed(c,sid,user)
        m=c.execute("SELECT * FROM missions WHERE id=?",(body.mission_id,)).fetchone()
        if not m or m["status"] not in {"at_shelter","completed"}: raise HTTPException(409,"Arrived mission required")
        if m["shelter_id"]!=sid: raise HTTPException(409,"Mission must target this shelter")
        if c.execute("SELECT 1 FROM admissions WHERE mission_id=?",(body.mission_id,)).fetchone(): raise HTTPException(409,"Already admitted")
        if c.execute("SELECT count(*) FROM admissions WHERE shelter_id=? AND active=1",(sid,)).fetchone()[0]>=s["capacity"]: raise HTTPException(409,"Shelter full")
        aid=secrets.token_hex(16)
        c.execute("INSERT INTO admissions VALUES(?,?,?,1)",(aid,sid,body.mission_id))
    return {"id":aid,"simulated":True}
@router.post("/shelters/{sid}/admissions/{aid}/release")
def release(sid:str,aid:str,user=Depends(auth.require("shelter_manager","administrator"))):
    with main.db() as c:
        managed(c,sid,user)
        if not c.execute("UPDATE admissions SET active=0 WHERE id=? AND shelter_id=? AND active=1",(aid,sid)).rowcount: raise HTTPException(404,"Active admission not found")
    return {"released":True,"simulated":True}
@router.put("/volunteers/me")
def volunteer(body:Volunteer,user=Depends(auth.require("volunteer"))):
    with main.db() as c:
        c.execute("INSERT INTO volunteers VALUES(?,?,?) ON CONFLICT(user_id) DO UPDATE SET display_name=excluded.display_name,available=excluded.available",(user["id"],body.display_name,int(body.available)))
    return {"available":body.available,"simulated":True}
@router.get("/volunteers")
def volunteers(user=Depends(auth.require("administrator","rescue_coordinator"))):
    with main.db() as c:
        return [{**dict(x),"simulated":True} for x in c.execute("SELECT v.* FROM volunteers v JOIN users u ON u.id=v.user_id WHERE u.role='volunteer' LIMIT 200")]
