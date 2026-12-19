"""Authenticated report ownership and private, sanitized image storage."""
import io,os,secrets
from pathlib import Path
from datetime import datetime,timezone
from fastapi import APIRouter,Depends,HTTPException,UploadFile,File,Form
from fastapi.responses import FileResponse
from PIL import Image,ImageOps,UnidentifiedImageError
from backend import main,auth

router=APIRouter(prefix="/api/animal-reports")
ROOT=Path(os.getenv("PAWGUARD_UPLOADS","outputs/backend/uploads"))
MAX_BYTES=8*1024*1024
Image.MAX_IMAGE_PIXELS=16000000

def init_reports():
    with main.db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS report_details(
        report_id TEXT PRIMARY KEY REFERENCES reports(id),
        owner_id TEXT NOT NULL REFERENCES users(id),
        image_name TEXT NOT NULL, condition_note TEXT NOT NULL,
        analysis_status TEXT NOT NULL DEFAULT 'pending')""")

def sanitize(data):
    if len(data)>MAX_BYTES: raise HTTPException(413,"Image too large")
    try:
        with Image.open(io.BytesIO(data)) as im:
            if im.format not in {"JPEG","PNG","WEBP"} or im.width*im.height>16000000:
                raise HTTPException(422,"Unsupported image or dimensions")
            im=ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((1600,1600))
            out=io.BytesIO()
            im.save(out,format="JPEG",quality=88)
            return out.getvalue()
    except (OSError,ValueError,Image.DecompressionBombError,UnidentifiedImageError):
        raise HTTPException(422,"Invalid image")

@router.post("",status_code=201)
def submit(species:str=Form(...),description:str=Form(...),lat:float=Form(...),lon:float=Form(...),condition_note:str=Form(""),image:UploadFile=File(...),user=Depends(auth.current_user)):
    if species not in {"dog","cat","other"} or not 1<=len(description.strip())<=500 or len(condition_note)>500 or not (-90<=lat<=90 and -180<=lon<=180):
        raise HTTPException(422,"Invalid report fields")
    data=sanitize(image.file.read(MAX_BYTES+1))
    rid=secrets.token_hex(16)
    name=rid+".jpg"
    ROOT.mkdir(parents=True,exist_ok=True)
    path=ROOT/name
    try:
        with path.open("xb") as f: f.write(data)
        with main.db() as c:
            c.execute("INSERT INTO reports VALUES(?,?,?,?,?,?)",(rid,species,description,lat,lon,datetime.now(timezone.utc).isoformat()))
            c.execute("INSERT INTO report_details VALUES(?,?,?,?,?)",(rid,user["id"],name,condition_note,"pending"))
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return {"id":rid,"analysis_status":"pending","simulated":True}

def visible(user,rid=None):
    sql="SELECT r.*,d.owner_id,d.image_name,d.condition_note,d.analysis_status FROM reports r JOIN report_details d ON r.id=d.report_id WHERE 1=1"
    args=[]
    if user["role"] not in {"administrator","rescue_coordinator"}:
        sql+=" AND d.owner_id=?";args.append(user["id"])
    if rid is not None: sql+=" AND r.id=?";args.append(rid)
    with main.db() as c: return [dict(r) for r in c.execute(sql+" ORDER BY r.created_at DESC LIMIT 200",args)]

@router.get("")
def history(user=Depends(auth.current_user)):
    return [{**{k:v for k,v in r.items() if k not in {"image_name","owner_id"}},"simulated":True} for r in visible(user)]

@router.get("/{rid}/image")
def photograph(rid:str,user=Depends(auth.current_user)):
    rows=visible(user,rid)
    if not rows: raise HTTPException(404,"Report not found")
    path=ROOT/rows[0]["image_name"]
    if not path.is_file(): raise HTTPException(404,"Image unavailable")
    return FileResponse(path,media_type="image/jpeg",headers={"Cache-Control":"private, no-store","X-Content-Type-Options":"nosniff"})
