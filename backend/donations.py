"""Simulated sponsorship ledger. Never accepts or transfers money."""
import secrets
from datetime import datetime,timezone
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from backend import main,auth
router=APIRouter(prefix="/api/donations")
admin=auth.require("administrator")
def init_donations():
    with main.db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS campaigns(id TEXT PRIMARY KEY,title TEXT NOT NULL,category TEXT NOT NULL,goal_paise INTEGER NOT NULL,active INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS contributions(id TEXT PRIMARY KEY,campaign_id TEXT NOT NULL REFERENCES campaigns(id),owner TEXT NOT NULL REFERENCES users(id),amount_paise INTEGER NOT NULL CHECK(amount_paise>0),request_key TEXT NOT NULL,created_at TEXT NOT NULL,UNIQUE(owner,request_key));
        """)
class Campaign(BaseModel):
    title:str=Field(min_length=1,max_length=100)
    category:Literal["food","blankets","shelter","recovery"]
    goal_rupees:int=Field(ge=1,le=10000000)
class Contribution(BaseModel):
    campaign_id:str
    amount_rupees:int=Field(ge=1,le=100000)
    request_key:str=Field(min_length=16,max_length=100)
@router.post("/campaigns",status_code=201)
def create(body:Campaign,user=Depends(admin)):
    cid=secrets.token_hex(16)
    with main.db() as c:
        c.execute("INSERT INTO campaigns VALUES(?,?,?,?,1)",(cid,body.title,body.category,body.goal_rupees*100))
    return {"id":cid,"simulated":True}
@router.get("/campaigns")
def campaigns(user=Depends(auth.current_user)):
    with main.db() as c:
        rows=c.execute("SELECT c.*,COALESCE((SELECT SUM(amount_paise) FROM contributions d WHERE d.campaign_id=c.id),0) AS pledged_paise FROM campaigns c LIMIT 200").fetchall()
    return [{**dict(x),"simulated":True,"currency":"INR","actual_money_received":False} for x in rows]
@router.post("/campaigns/{cid}/close")
def close(cid:str,user=Depends(admin)):
    with main.db() as c:
        if not c.execute("UPDATE campaigns SET active=0 WHERE id=? AND active=1",(cid,)).rowcount: raise HTTPException(404,"Active campaign not found")
    return {"closed":True,"simulated":True}
def receipt(row):
    return {"id":row["id"],"campaign_id":row["campaign_id"],"amount_paise":row["amount_paise"],"created_at":row["created_at"],"currency":"INR","simulated":True,"payment_processed":False,"document_type":"demo acknowledgement; not a tax receipt"}
@router.post("/contributions")
def contribute(body:Contribution,user=Depends(auth.current_user)):
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        old=c.execute("SELECT * FROM contributions WHERE owner=? AND request_key=?",(user["id"],body.request_key)).fetchone()
        if old:
            if old["campaign_id"]!=body.campaign_id or old["amount_paise"]!=body.amount_rupees*100: raise HTTPException(409,"Request key reused with different details")
            return receipt(old)
        if not c.execute("SELECT 1 FROM campaigns WHERE id=? AND active=1",(body.campaign_id,)).fetchone(): raise HTTPException(409,"Campaign unavailable")
        cid=secrets.token_hex(16)
        c.execute("INSERT INTO contributions VALUES(?,?,?,?,?,?)",(cid,body.campaign_id,user["id"],body.amount_rupees*100,body.request_key,datetime.now(timezone.utc).isoformat()))
        return receipt(c.execute("SELECT * FROM contributions WHERE id=?",(cid,)).fetchone())
@router.get("/history")
def history(user=Depends(auth.current_user)):
    with main.db() as c:
        return [receipt(x) for x in c.execute("SELECT * FROM contributions WHERE owner=? ORDER BY created_at DESC LIMIT 200",(user["id"],))]
