"""Database-derived demo statistics and local evaluation artifacts."""
import json,os,math,importlib.util
from pathlib import Path
from fastapi import APIRouter,Depends,HTTPException
from backend import main,auth,ai
router=APIRouter(prefix="/api/analytics")
staff=auth.require("administrator","rescue_coordinator")
@router.get("/overview")
def overview(user=Depends(staff)):
    with main.db() as c:
        def counts(table,column):
            return {r[0]:r[1] for r in c.execute(f"SELECT {column},COUNT(*) FROM {table} GROUP BY {column}")}
        capacity=c.execute("SELECT COALESCE(SUM(capacity),0) FROM shelters").fetchone()[0]
        occupied=c.execute("SELECT COUNT(*) FROM admissions WHERE active=1").fetchone()[0]
        return {"reports_by_species":counts("reports","species"),"missions_by_status":counts("missions","status"),"missing_by_status":counts("missing_pets","status"),"adoption_by_status":counts("adoption_requests","status"),"shelter_capacity":capacity,"shelter_occupied":occupied,"demo_contributions_paise":c.execute("SELECT COALESCE(SUM(amount_paise),0) FROM contributions").fetchone()[0],"agent_runs_by_status":counts("agent_runs","status"),"simulated":True,"actual_money_received":False}
def evaluation(path):
    if not path.is_file(): return {"status":"not_evaluated","metrics":None}
    try:
        if path.stat().st_size>1000000: raise ValueError()
        d=json.loads(path.read_text(encoding="utf-8"))
        n=d["test_count"]; m=d["confusion_matrix"]; acc=d["metrics"]["accuracy"]
        if d["classes"]!=["cat","dog"] or type(n)!=int or n<=0 or len(m)!=2 or any(len(row)!=2 for row in m) or any(type(x)!=int or x<0 for row in m for x in row) or sum(map(sum,m))!=n or not math.isclose(acc,(m[0][0]+m[1][1])/n): raise ValueError()
        # Reject non-finite JSON values before returning.
        json.dumps(d,allow_nan=False)
        return {"status":"artifact_available","source":"local POC02 evaluation artifact; provenance not independently verified","metrics":d}
    except (OSError,ValueError,KeyError,TypeError,IndexError):
        return {"status":"invalid_artifact","metrics":None}
@router.get("/ml")
def ml(user=Depends(staff)):
    root=Path(os.getenv("PAWGUARD_CLASSIFIER_METRICS","outputs/poc02/metrics.json"))
    return {"classifier":evaluation(root),"other_models":{name:{"status":"not_evaluated","metrics":None} for name in ["detection","pose","segmentation","matching"]},"loaded_models":list(ai.models),"torch_package_present":importlib.util.find_spec("torch") is not None,"note":"Package presence does not establish successful inference. No benchmark results fabricated."}
