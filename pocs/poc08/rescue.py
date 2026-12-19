"""Demo-only rescue proposals with explicit, out-of-agent approval."""
import hashlib
import json
import math

SHELTERS=[{"id":"DEMO-S1","name":"Demo North Shelter","lat":17.45,"lon":78.48,"capacity":4},{"id":"DEMO-S2","name":"Demo West Shelter","lat":17.40,"lon":78.40,"capacity":2}]

def shelters(lat,lon):
    if not (-90<=lat<=90 and -180<=lon<=180): raise ValueError("Invalid coordinates")
    def distance(s):
        a,b=math.radians(lat),math.radians(s["lat"])
        h=math.sin((b-a)/2)**2+math.cos(a)*math.cos(b)*math.sin(math.radians(s["lon"]-lon)/2)**2
        return 12742*math.asin(math.sqrt(min(1,max(0,h))))
    return sorted([{**s,"distance_km":round(distance(s),2),"simulated":True} for s in SHELTERS],key=lambda s:s["distance_km"])

def proposal(report_id,shelter_id,registered_ids=()):
    if not report_id.strip() or shelter_id not in ({s["id"] for s in SHELTERS}|set(registered_ids)): raise ValueError("Invalid demo proposal")
    body={"report_id":report_id,"shelter_id":shelter_id,"simulated":True,"status":"awaiting_human_approval"}
    return {**body,"plan_hash":hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()}

def approve(plan,confirmation,registered_ids=()):
    expected=proposal(plan["report_id"],plan["shelter_id"],registered_ids)
    if plan!=expected or confirmation!="APPROVE "+expected["plan_hash"]:
        raise ValueError("Exact human approval required")
    return {**expected,"status":"demo_approved","dispatched":False}
