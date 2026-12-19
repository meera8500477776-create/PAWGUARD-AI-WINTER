"""Local authentication with opaque, revocable sessions."""
import hashlib,hmac,secrets,os,time,sqlite3
from fastapi import APIRouter,HTTPException,Depends
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from pydantic import BaseModel,Field
from typing import Literal
from backend import main

router=APIRouter(prefix="/api/auth")
bearer=HTTPBearer(auto_error=False)
Role=Literal["citizen","volunteer","shelter_manager","rescue_coordinator","administrator"]

def init_auth():
    with main.db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,email TEXT UNIQUE NOT NULL,password TEXT NOT NULL,role TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY,user_id TEXT NOT NULL REFERENCES users(id),expires INTEGER NOT NULL);
        """)

def password_hash(password,salt=None):
    salt=salt or secrets.token_bytes(16)
    return salt.hex()+":"+hashlib.scrypt(password.encode(),salt=salt,n=32768,r=8,p=1,maxmem=128*1024*1024).hex()

def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

class Credentials(BaseModel):
    email:str=Field(min_length=3,max_length=254)
    password:str=Field(min_length=12,max_length=128)

def email_key(email):
    email=email.strip().lower()
    if email.count("@")!=1 or not all(email.split("@")) or any(x.isspace() for x in email):
        raise HTTPException(422,"Invalid email")
    return email

@router.post("/register",status_code=201)
def register(body:Credentials):
    email=email_key(body.email)
    uid=secrets.token_hex(16)
    try:
        with main.db() as c:
            c.execute("INSERT INTO users VALUES(?,?,?,?)",(uid,email,password_hash(body.password),"citizen"))
    except sqlite3.IntegrityError: raise HTTPException(409,"Account cannot be registered")
    return {"id":uid,"role":"citizen"}

@router.post("/login")
def login(body:Credentials):
    email=email_key(body.email)
    with main.db() as c:
        u=c.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
        salt=bytes.fromhex(u["password"].split(":")[0]) if u else bytes(16)
        candidate=password_hash(body.password,salt)
        if not u or not hmac.compare_digest(candidate,u["password"]):
            raise HTTPException(401,"Invalid credentials")
        token=secrets.token_urlsafe(32)
        c.execute("DELETE FROM sessions WHERE expires<=?",(int(time.time()),))
        c.execute("INSERT INTO sessions VALUES(?,?,?)",(digest(token),u["id"],int(time.time())+3600))
    return {"access_token":token,"token_type":"bearer","expires_in":3600}

def current_user(credentials:HTTPAuthorizationCredentials|None=Depends(bearer)):
    if not credentials: raise HTTPException(401,"Login required")
    with main.db() as c:
        u=c.execute("SELECT users.id,email,role FROM users JOIN sessions ON users.id=sessions.user_id WHERE token_hash=? AND expires>?",(digest(credentials.credentials),int(time.time()))).fetchone()
    if not u: raise HTTPException(401,"Invalid or expired session")
    return dict(u)

def require(*roles):
    def check(user=Depends(current_user)):
        if user["role"] not in roles: raise HTTPException(403,"Permission denied")
        return user
    return check

@router.get("/me")
def me(user=Depends(current_user)):
    return user

@router.post("/logout")
def logout(credentials:HTTPAuthorizationCredentials|None=Depends(bearer),user=Depends(current_user)):
    with main.db() as c: c.execute("DELETE FROM sessions WHERE token_hash=?",(digest(credentials.credentials),))
    return {"logged_out":True}

class RoleChange(BaseModel):
    role:Role

@router.put("/users/{uid}/role")
def change_role(uid:str,body:RoleChange,admin=Depends(require("administrator"))):
    if uid==admin["id"]: raise HTTPException(409,"Cannot change own role")
    with main.db() as c:
        if not c.execute("UPDATE users SET role=? WHERE id=?",(body.role,uid)).rowcount: raise HTTPException(404,"User not found")
        c.execute("DELETE FROM sessions WHERE user_id=?",(uid,))
    return {"id":uid,"role":body.role}
