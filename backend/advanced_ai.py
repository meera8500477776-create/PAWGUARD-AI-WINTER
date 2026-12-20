import os,json,subprocess,sys,tempfile,secrets
from pathlib import Path
from datetime import datetime,timezone
from fastapi import APIRouter,Depends,HTTPException
from backend import ai,auth,reports,main,community
from pocs.poc05.match import Embedder,rank
from pocs.poc08.rescue import shelters,proposal
from pocs.poc06.weather import fetch

router=APIRouter(prefix="/api/ai")
def run_poc(args):
    try:
        p=subprocess.run([sys.executable,"-m",*args],capture_output=True,text=True,timeout=180,check=True)
        return json.loads(p.stdout)
    except (OSError,ValueError,subprocess.SubprocessError):
        raise HTTPException(503,"Model execution unavailable; check local dependencies and checkpoint")

@router.post("/reports/{rid}/classify")
def classify(rid:str,user=Depends(auth.current_user)):
    path=ai.image_path(rid,user)
    checkpoint=Path(os.getenv("PAWGUARD_CLASSIFIER","outputs/poc02/model.pt"))
    if checkpoint.is_file():
        return {**run_poc(["pocs.poc02.predict",str(path),"--model",str(checkpoint)]), "model":"custom cat/dog checkpoint"}
    try:
        from backend.pretrained_classifier import classify_image
        return classify_image(path)
    except Exception as exc:
        raise HTTPException(503,"Pretrained classifier unavailable: "+type(exc).__name__)

@router.post("/reports/{rid}/pose")
def pose(rid:str,user=Depends(auth.current_user)):
    path=ai.image_path(rid,user)
    checkpoint=os.getenv("PAWGUARD_POSE_ONNX","")
    if checkpoint and not Path(checkpoint).is_file():
        raise HTTPException(503,"Local ONNX checkpoint not found")
    with tempfile.TemporaryDirectory() as out:
        args=["pocs.poc03.pose",str(path),"--output",out]
        if checkpoint: args.extend(["--checkpoint",checkpoint])
        return {"model":"RTMPose-m AP-10K ONNX","animals":run_poc(args)}

@router.post("/reports/{rid}/match")
def match(rid:str,user=Depends(auth.require("administrator","rescue_coordinator"))):
    path=ai.image_path(rid,user)
    rows=[r for r in reports.visible(user) if r["id"]!=rid][:30]
    try:
        with ai.lock:
            if "embedder" not in ai.models: ai.models["embedder"]=Embedder()
            model=ai.models["embedder"]
            records=[{"image":r["id"],"embedding":model.encode(reports.ROOT/r["image_name"])} for r in rows if (reports.ROOT/r["image_name"]).is_file()]
            return {"matches":[{"report_id":x["image"],"similarity":x["similarity"]} for x in rank(model.encode(path),records)],"warning":"Visual similarity only; latest 30 candidate reports, not identity verification."}
    except Exception as e: raise HTTPException(503,"Matching unavailable: "+type(e).__name__)

def init_agent():
    with main.db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS agent_runs(id TEXT PRIMARY KEY,report_id TEXT NOT NULL,actor TEXT NOT NULL,created_at TEXT NOT NULL,status TEXT NOT NULL,log TEXT NOT NULL)")

@router.post("/reports/{rid}/agent")
def agent_run(rid:str,user=Depends(auth.require("administrator","rescue_coordinator"))):
    rows=reports.visible(user,rid)
    if not rows: raise HTTPException(404,"Report not found")
    row=rows[0]; log=[]; plans={}; run_id=secrets.token_hex(16); status="failed"
    def candidates():
        registered=community.list_shelters(row["lat"],row["lon"],user)
        return [x for x in registered if x["available"]>0]+shelters(row["lat"],row["lon"])
    def record(name,result):
        log.append({"tool":name,"result":result,"time":datetime.now(timezone.utc).isoformat()})
        return result
    try:
        from strands import Agent,tool
        from strands.models.ollama import OllamaModel
        @tool
        def get_weather()->dict:
            """Get current weather for the selected fictional report."""
            try: return record("get_weather",fetch(row["lat"],row["lon"]))
            except Exception: return record("get_weather",{"error":"Weather unavailable"})
        @tool
        def find_shelters()->list:
            """Find fictional shelter candidates for the selected report."""
            return record("find_shelters",candidates())
        @tool
        def propose_rescue(shelter_id:str)->dict:
            """Propose a simulated rescue, never dispatch."""
            allowed={x["id"] for x in candidates()}
            if shelter_id not in allowed: return record("propose_rescue",{"error":"Unknown or full demo shelter"})
            if shelter_id not in plans: plans[shelter_id]=proposal(rid,shelter_id,allowed)
            return record("propose_rescue",plans[shelter_id])
        agent=Agent(model=OllamaModel(host="http://localhost:11434",model_id=os.getenv("PAWGUARD_OLLAMA_MODEL","qwen2.5:3b")),tools=[get_weather,find_shelters,propose_rescue],system_prompt="Use tools only for facts. Fictional rescue only. Never diagnose or dispatch.")
        answer=str(agent("Check weather, find fictional shelters, and propose a rescue for the selected report."))
        status="completed"
        return {"run_id":run_id,"answer":answer,"plans":list(plans.values()),"tool_log":log,"simulated":True,"dispatched":False}
    except Exception as e:
        record("error",{"type":type(e).__name__})
        raise HTTPException(503,{"message":"Local agent unavailable","run_id":run_id})
    finally:
        with main.db() as c: c.execute("INSERT INTO agent_runs VALUES(?,?,?,?,?,?)",(run_id,rid,user["id"],datetime.now(timezone.utc).isoformat(),status,json.dumps(log)))

@router.get("/agent-runs/{run_id}")
def agent_log(run_id:str,user=Depends(auth.require("administrator","rescue_coordinator"))):
    with main.db() as c: row=c.execute("SELECT * FROM agent_runs WHERE id=?",(run_id,)).fetchone()
    if not row: raise HTTPException(404,"Run not found")
    return {**dict(row),"log":json.loads(row["log"])}
