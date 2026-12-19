"""Private missing pet registry and simulated adoption workflow."""
import secrets
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from typing import Literal
from backend import main,auth,reports,ai
from pocs.poc05.match import Embedder,rank
router=APIRouter(prefix="/api/pets")
def init_pets():
    with main.db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS missing_pets(id TEXT PRIMARY KEY,owner TEXT NOT NULL REFERENCES users(id),report_id TEXT UNIQUE NOT NULL REFERENCES reports(id),name TEXT NOT NULL,status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS adoption_listings(id TEXT PRIMARY KEY,shelter_id TEXT NOT NULL REFERENCES shelters(id),admission_id TEXT UNIQUE NOT NULL REFERENCES admissions(id),name TEXT NOT NULL,description TEXT NOT NULL,status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS adoption_requests(id TEXT PRIMARY KEY,listing_id TEXT NOT NULL REFERENCES adoption_listings(id),applicant TEXT NOT NULL REFERENCES users(id),note TEXT NOT NULL,status TEXT NOT NULL,UNIQUE(listing_id,applicant));
        """)
class Missing(BaseModel):
    report_id:str
    name:str=Field(min_length=1,max_length=80)
@router.post("/missing",status_code=201)
def missing(body:Missing,user=Depends(auth.current_user)):
    rows=reports.visible(user,body.report_id)
    if not rows or rows[0]["owner_id"]!=user["id"]: raise HTTPException(404,"Own report required")
    mid=secrets.token_hex(16)
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        if c.execute("SELECT 1 FROM missing_pets WHERE report_id=?",(body.report_id,)).fetchone(): raise HTTPException(409,"Already registered")
        c.execute("INSERT INTO missing_pets VALUES(?,?,?,?,?)",(mid,user["id"],body.report_id,body.name,"missing"))
    return {"id":mid,"status":"missing","simulated":True}
@router.get("/missing")
def missing_list(user=Depends(auth.current_user)):
    with main.db() as c:
        return [{**dict(x),"simulated":True} for x in c.execute("SELECT id,report_id,name,status FROM missing_pets WHERE owner=?",(user["id"],))]
@router.get("/missing/review")
def review(user=Depends(auth.require("administrator","rescue_coordinator"))):
    with main.db() as c:
        return [dict(x) for x in c.execute("SELECT id,report_id,name,status FROM missing_pets WHERE status='missing' LIMIT 200")]

@router.post("/missing/{mid}/resolve")
def resolve(mid:str,user=Depends(auth.current_user)):
    with main.db() as c:
        if not c.execute("UPDATE missing_pets SET status='resolved' WHERE id=? AND owner=? AND status='missing'",(mid,user["id"])).rowcount: raise HTTPException(404,"Active missing record not found")
    return {"status":"resolved","simulated":True}
@router.post("/missing/{mid}/match")
def match(mid:str,user=Depends(auth.require("administrator","rescue_coordinator"))):
    with main.db() as c:
        row=c.execute("SELECT report_id FROM missing_pets WHERE id=? AND status='missing'",(mid,)).fetchone()
        if not row: raise HTTPException(404,"Missing record not found")
        rid=row["report_id"]
        excluded={x[0] for x in c.execute("SELECT report_id FROM missing_pets")}
    path=ai.image_path(rid,user)
    candidates=[x for x in reports.visible(user) if x["id"] not in excluded][:30]
    try:
        with ai.lock:
            if "embedder" not in ai.models: ai.models["embedder"]=Embedder()
            model=ai.models["embedder"]
            records=[{"image":x["id"],"embedding":model.encode(reports.ROOT/x["image_name"])} for x in candidates if (reports.ROOT/x["image_name"]).is_file()]
            return {"matches":[{"report_id":x["image"],"similarity":x["similarity"]} for x in rank(model.encode(path),records)],"warning":"Visual similarity only; coordinator must verify. Up to 30 candidate reports."}
    except Exception as e: raise HTTPException(503,"Matching unavailable: "+type(e).__name__)
class Listing(BaseModel):
    admission_id:str
    name:str=Field(min_length=1,max_length=80)
    description:str=Field(min_length=1,max_length=500)
@router.get("/eligible-admissions")
def eligible(user=Depends(auth.require("administrator","shelter_manager"))):
    with main.db() as c:
        return [dict(x) for x in c.execute("SELECT a.id,s.name AS shelter,m.report_id FROM admissions a JOIN shelters s ON s.id=a.shelter_id JOIN missions m ON m.id=a.mission_id WHERE a.active=1 AND m.status='completed' AND NOT EXISTS (SELECT 1 FROM adoption_listings l WHERE l.admission_id=a.id) AND (s.owner=? OR ?='administrator') LIMIT 200",(user["id"],user["role"]))]

@router.post("/adoption",status_code=201)
def listing(body:Listing,user=Depends(auth.require("administrator","shelter_manager"))):
    lid=secrets.token_hex(16)
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        a=c.execute("SELECT a.shelter_id,s.owner FROM admissions a JOIN shelters s ON s.id=a.shelter_id WHERE a.id=? AND a.active=1 AND EXISTS (SELECT 1 FROM missions m WHERE m.id=a.mission_id AND m.status='completed')",(body.admission_id,)).fetchone()
        if not a or (a["owner"]!=user["id"] and user["role"]!="administrator"): raise HTTPException(404,"Admission not found")
        if c.execute("SELECT 1 FROM adoption_listings WHERE admission_id=?",(body.admission_id,)).fetchone(): raise HTTPException(409,"Already listed")
        c.execute("INSERT INTO adoption_listings VALUES(?,?,?,?,?,?)",(lid,a["shelter_id"],body.admission_id,body.name,body.description,"available"))
    return {"id":lid,"simulated":True}
@router.get("/adoption")
def browse(user=Depends(auth.current_user)):
    with main.db() as c:
        return [{**dict(x),"simulated":True} for x in c.execute("SELECT l.id,l.name,l.description,s.name AS shelter FROM adoption_listings l JOIN shelters s ON s.id=l.shelter_id JOIN admissions a ON a.id=l.admission_id WHERE l.status='available' AND a.active=1 LIMIT 200")]
class Application(BaseModel):
    note:str=Field(min_length=1,max_length=500)
@router.post("/adoption/{lid}/apply",status_code=201)
def apply(lid:str,body:Application,user=Depends(auth.current_user)):
    aid=secrets.token_hex(16)
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        if not c.execute("SELECT 1 FROM adoption_listings l JOIN admissions a ON a.id=l.admission_id WHERE l.id=? AND l.status='available' AND a.active=1",(lid,)).fetchone(): raise HTTPException(409,"Listing unavailable")
        if c.execute("SELECT 1 FROM adoption_requests WHERE listing_id=? AND applicant=?",(lid,user["id"])).fetchone(): raise HTTPException(409,"Already applied")
        c.execute("INSERT INTO adoption_requests VALUES(?,?,?,?,?)",(aid,lid,user["id"],body.note,"pending"))
    return {"id":aid,"status":"pending","simulated":True}
@router.get("/applications")
def applications(user=Depends(auth.current_user)):
    with main.db() as c:
        if user["role"]=="administrator": rows=c.execute("SELECT * FROM adoption_requests LIMIT 200")
        elif user["role"]=="shelter_manager": rows=c.execute("SELECT r.* FROM adoption_requests r JOIN adoption_listings l ON l.id=r.listing_id JOIN shelters s ON s.id=l.shelter_id WHERE s.owner=? LIMIT 200",(user["id"],))
        else: rows=c.execute("SELECT * FROM adoption_requests WHERE applicant=? LIMIT 200",(user["id"],))
        return [{**dict(x),"simulated":True} for x in rows]
class Decision(BaseModel):
    decision:Literal["approved","rejected"]
@router.post("/applications/{aid}/decision")
def decide(aid:str,body:Decision,user=Depends(auth.require("administrator","shelter_manager"))):
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        a=c.execute("SELECT r.*,l.status AS listing_status,l.admission_id,s.owner FROM adoption_requests r JOIN adoption_listings l ON l.id=r.listing_id JOIN shelters s ON s.id=l.shelter_id WHERE r.id=?",(aid,)).fetchone()
        if not a or (a["owner"]!=user["id"] and user["role"]!="administrator"): raise HTTPException(404,"Application not found")
        if a["status"]!="pending": raise HTTPException(409,"Already decided")
        if body.decision=="approved":
            if a["listing_status"]!="available" or not c.execute("SELECT 1 FROM admissions WHERE id=? AND active=1",(a["admission_id"],)).fetchone(): raise HTTPException(409,"Listing unavailable")
            c.execute("UPDATE adoption_listings SET status='reserved' WHERE id=?",(a["listing_id"],))
            c.execute("UPDATE adoption_requests SET status='rejected' WHERE listing_id=? AND id<>? AND status='pending'",(a["listing_id"],aid))
        c.execute("UPDATE adoption_requests SET status=? WHERE id=?",(body.decision,aid))
    return {"status":body.decision,"simulated":True,"actual_transfer":False}
