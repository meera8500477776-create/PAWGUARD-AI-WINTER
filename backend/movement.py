"""Image-space animal movement using real YOLO detections."""
import math
import tempfile
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from backend import auth, ai

router=APIRouter(prefix="/api/ai")

def summarize(samples):
    steps=[math.hypot(b["x"]-a["x"],b["y"]-a["y"]) for a,b in zip(samples,samples[1:]) if b["sample"]==a["sample"]+1 and a["species"]==b["species"]]
    return {"observed_steps":len(steps),"displacement_frame_fraction":sum(steps),"mean_step_frame_fraction":sum(steps)/len(steps) if steps else None}

@router.post("/movement")
def movement(video:UploadFile=File(...),user=Depends(auth.current_user)):
    suffix=Path(video.filename or "").suffix.lower()
    if suffix not in {".mp4",".mov",".avi",".webm"}:
        raise HTTPException(415,"Unsupported video extension")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/("clip"+suffix)
            total=0
            with path.open("wb") as out:
                while chunk:=video.file.read(1024*1024):
                    total+=len(chunk)
                    if total>20*1024*1024: raise HTTPException(413,"Maximum video size is 20 MiB")
                    out.write(chunk)
            import cv2
            from ultralytics import YOLO
            cap=cv2.VideoCapture(str(path))
            try:
                if not cap.isOpened(): raise HTTPException(422,"Unreadable video")
                fps=cap.get(cv2.CAP_PROP_FPS)
                if not math.isfinite(fps) or not 1<=fps<=120: raise HTTPException(422,"Invalid video frame rate")
                stride=max(1,round(fps/2))
                samples=[]
                count=0
                with ai.lock:
                    if "detect" not in ai.models: ai.models["detect"]=YOLO("yolo11n.pt")
                    for i in range(min(1200,math.ceil(fps*10))):
                        ok=cap.grab()
                        if not ok: break
                        if i%stride: continue
                        ok,frame=cap.retrieve()
                        if not ok: break
                        h,w=frame.shape[:2]
                        if h*w>3840*2160: raise HTTPException(422,"Video resolution too large")
                        count+=1
                        result=ai.models["detect"].predict(frame,device="cpu",conf=.35,verbose=False)[0]
                        animals=[b for b in result.boxes if result.names[int(b.cls.item())] in ai.ANIMALS]
                        if len(animals)!=1: continue
                        b=animals[0]
                        x1,y1,x2,y2=b.xyxy[0].tolist()
                        samples.append({"sample":count,"seconds":i/fps,"species":result.names[int(b.cls.item())],"x":(x1+x2)/(2*w),"y":(y1+y2)/(2*h),"confidence":float(b.conf.item())})
                if not count: raise HTTPException(422,"No readable frames")
                return {"model":"YOLO11n single-animal centroid analysis","sampled_frames":count,"single_animal_frames":len(samples),"samples":samples,**summarize(samples),"warning":"First 10 seconds only. Image-space motion; camera movement and identity changes can affect results. Not a diagnosis."}
            finally: cap.release()
    except HTTPException: raise
    except Exception as e: raise HTTPException(503,"Movement unavailable: "+type(e).__name__)
    finally: video.file.close()
