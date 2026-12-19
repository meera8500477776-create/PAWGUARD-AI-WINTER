"""Geographic DBSCAN over consented, deduplicated animal reports."""
import argparse
import json
import math
from pathlib import Path

def cluster(reports, radius_m=500, minimum=3):
    if not math.isfinite(radius_m) or radius_m <= 0 or minimum < 2:
        raise ValueError("Invalid clustering parameters")
    seen=set()
    for r in reports:
        if not isinstance(r["id"],str) or not r["id"] or r["id"] in seen:
            raise ValueError("Unique nonempty report IDs required")
        seen.add(r["id"])
        if not (-90<=r["lat"]<=90 and -180<=r["lon"]<=180):
            raise ValueError("Invalid coordinates")
    if not reports:
        return {"clusters":[],"noise":[]}
    import numpy as np
    from sklearn.cluster import DBSCAN
    coords=np.radians([[r["lat"],r["lon"]] for r in reports])
    labels=DBSCAN(eps=radius_m/6371008.8,min_samples=minimum,metric="haversine",algorithm="ball_tree").fit_predict(coords)
    groups={}
    noise=[]
    for r,label in zip(reports,labels):
        if label==-1: noise.append(r["id"])
        else: groups.setdefault(int(label),[]).append(r)
    clusters=[]
    for label,items in sorted(groups.items()):
        # Spherical mean avoids longitude wraparound at the antimeridian.
        xyz=[(math.cos(math.radians(r["lat"]))*math.cos(math.radians(r["lon"])),math.cos(math.radians(r["lat"]))*math.sin(math.radians(r["lon"])),math.sin(math.radians(r["lat"]))) for r in items]
        x,y,z=[sum(v)/len(items) for v in zip(*xyz)]
        clusters.append({"cluster_id":label,"report_count":len(items),"report_ids":[r["id"] for r in items],"center":{"lat":math.degrees(math.atan2(z,math.hypot(x,y))),"lon":math.degrees(math.atan2(y,x))}})
    return {"clusters":clusters,"noise":noise}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("--radius-m",type=float,default=500)
    p.add_argument("--minimum",type=int,default=3)
    p.add_argument("--output",default="outputs/poc07/hotspots.json")
    a=p.parse_args()
    data=json.loads(Path(a.input).read_text())
    if data.get("data_type") not in {"synthetic_demo","consented_reports"}:
        p.error("Explicit data_type required")
    result=cluster(data["reports"],a.radius_m,a.minimum)
    result.update({"data_type":data["data_type"],"radius_m":a.radius_m,"minimum":a.minimum,"warning":"Report density is not animal count or urgency. Noise reports still require review."})
    out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
