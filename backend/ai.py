"""Authenticated AI adapters. No fabricated predictions."""
import importlib.util
import threading
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from backend import auth,reports
from pocs.poc06.weather import fetch
from pocs.poc07.cluster import cluster
from pocs.poc08.rescue import shelters,proposal

router=APIRouter(prefix="/api/ai")
lock=threading.Lock()
models={}
ANIMALS={"bird","cat","dog","horse","sheep","cow","elephant","bear","zebra","giraffe"}

@router.get("/status")
def status(user=Depends(auth.current_user)):
    return {"torch_installed":importlib.util.find_spec("torch") is not None,
            "loaded_models":list(models),"note":"Installation is not proof of runtime availability",
            "detection":"adapter_ready","segmentation":"adapter_ready",
            "classification":"local_checkpoint_required","pose":"local_checkpoint_required",
            "matching":"adapter_ready","weather":"adapter_ready",
            "hotspots":"adapter_ready","strands":"adapter_ready; local Ollama required"}

def image_path(rid,user):
    rows=reports.visible(user,rid)
    if not rows: raise HTTPException(404,"Report not found")
    path=reports.ROOT/rows[0]["image_name"]
    if not path.is_file(): raise HTTPException(404,"Image unavailable")
    return path

@router.post("/reports/{rid}/detect")
def detect(rid:str,user=Depends(auth.current_user)):
    path=image_path(rid,user)
    try:
        with lock:
            from ultralytics import YOLO
            if "detect" not in models: models["detect"]=YOLO("yolo11n.pt")
            result=models["detect"].predict(str(path),device="cpu",conf=.35,verbose=False)[0]
            boxes=[]
            for b in result.boxes:
                name=result.names[int(b.cls.item())]
                if name in ANIMALS:
                    boxes.append({"species":name,"confidence":float(b.conf.item()),"xyxy":b.xyxy[0].tolist()})
            return {"report_id":rid,"model":"yolo11n.pt","detections":boxes}
    except Exception as e:
        raise HTTPException(503,"Detection unavailable: "+type(e).__name__)

@router.post("/reports/{rid}/segment")
def segment(rid:str,user=Depends(auth.current_user)):
    path=image_path(rid,user)
    try:
        with lock:
            from ultralytics import YOLO
            if "segment" not in models: models["segment"]=YOLO("yolo11n-seg.pt")
            result=models["segment"].predict(str(path),device="cpu",conf=.35,verbose=False,retina_masks=True,agnostic_nms=False,iou=.7)[0]
            items=[]
            if result.masks is not None:
                for b,polygon in zip(result.boxes,result.masks.xyn):
                    name=result.names[int(b.cls.item())]
                    if name in ANIMALS and len(polygon)>=3:
                        items.append({"species":name,"confidence":float(b.conf.item()),"polygon_normalized":polygon.tolist()})
            return {"report_id":rid,"model":"yolo11n-seg.pt","segments":items}
    except Exception as e:
        raise HTTPException(503,"Segmentation unavailable: "+type(e).__name__)

@router.get("/weather")
def weather(lat:float,lon:float,user=Depends(auth.current_user)):
    if not (-90<=lat<=90 and -180<=lon<=180): raise HTTPException(422,"Invalid coordinates")
    try: return fetch(lat,lon)
    except (OSError,ValueError): raise HTTPException(503,"Weather unavailable")

@router.get("/hotspots")
def hotspots(user=Depends(auth.require("administrator","rescue_coordinator"))):
    rows=reports.visible(user)
    try:
        return {**cluster([{"id":r["id"],"lat":r["lat"],"lon":r["lon"]} for r in rows]),"simulated":True,"warning":"Report density is not urgency; latest 200 reports only."}
    except (ImportError,OSError,ValueError): raise HTTPException(503,"Clustering unavailable")

@router.get("/reports/{rid}/shelter-candidates")
def candidates(rid:str,user=Depends(auth.require("administrator","rescue_coordinator"))):
    rows=reports.visible(user,rid)
    if not rows: raise HTTPException(404,"Report not found")
    return shelters(rows[0]["lat"],rows[0]["lon"])
