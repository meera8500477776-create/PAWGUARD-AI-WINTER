"""Temporary invite-only demo. Set isolated paths before importing backend."""
import os
from pathlib import Path
import secrets
import time
from collections import deque
from fastapi import Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

root=Path("outputs/public-demo").resolve()
os.environ["PAWGUARD_DB"]=str(root/"demo.db")
os.environ["PAWGUARD_UPLOADS"]=str(root/"uploads")
key=os.environ.get("PAWGUARD_PUBLIC_KEY","")
if len(key)<24:
    raise RuntimeError("Set PAWGUARD_PUBLIC_KEY to a random secret of at least 24 characters")
from backend.analytics_app import app

dist=Path("frontend/dist").resolve()
if not (dist/"index.html").is_file():
    raise RuntimeError("Build frontend first")
requests=deque()

@app.middleware("http")
async def gate(request:Request,call_next):
    # Global limit deliberately avoids trusting spoofable forwarded IP headers.
    now=time.monotonic()
    while requests and requests[0]<now-60: requests.popleft()
    if len(requests)>=240:
        return JSONResponse({"detail":"Demo busy; retry shortly"},429)
    requests.append(now)
    path=request.url.path
    if path.startswith("/api/") or path in {"/docs","/redoc","/openapi.json"}:
        if not secrets.compare_digest(request.cookies.get("pawguard_invite",""),key):
            return JSONResponse({"detail":"Demo invitation required"},403)
        if request.method not in {"GET","HEAD","OPTIONS"}:
            origin=request.headers.get("origin")
            if origin!=os.environ.get("PAWGUARD_PUBLIC_ORIGIN"):
                return JSONResponse({"detail":"Invalid origin"},403)
            try: size=int(request.headers.get("content-length","-1"))
            except ValueError: size=-1
            if not 0<=size<=22*1024*1024:
                return JSONResponse({"detail":"Invalid request size"},413)
    response=await call_next(request)
    response.headers["X-Content-Type-Options"]="nosniff"
    response.headers["Referrer-Policy"]="no-referrer"
    response.headers["X-Frame-Options"]="DENY"
    return response

@app.get("/invite/{code}",include_in_schema=False)
def invite(code:str):
    if not secrets.compare_digest(code,key):
        return JSONResponse({"detail":"Invalid invitation"},403)
    from fastapi.responses import RedirectResponse
    response=RedirectResponse("/",status_code=303)
    response.set_cookie("pawguard_invite",key,httponly=True,secure=True,samesite="strict",max_age=7200)
    return response

app.mount("/assets",StaticFiles(directory=dist/"assets"),name="assets")

@app.get("/{path:path}",include_in_schema=False)
def frontend(path:str):
    if path.startswith(("api/","ws/")):
        return JSONResponse({"detail":"Not found"},404)
    return FileResponse(dist/"index.html",headers={"Cache-Control":"no-store"})
