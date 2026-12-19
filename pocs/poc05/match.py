"""Local image similarity search; scores are not identity probabilities."""
import argparse
import json
import math
from pathlib import Path

def cosine(a,b):
    if len(a)!=len(b) or not a:
        raise ValueError("Embedding dimensions must match")
    na=math.sqrt(sum(x*x for x in a))
    nb=math.sqrt(sum(x*x for x in b))
    if not na or not nb:
        raise ValueError("Zero embedding")
    return max(-1.,min(1.,sum(x*y for x,y in zip(a,b))/(na*nb)))

def rank(query, records, limit=5):
    if limit < 1:
        raise ValueError("limit must be positive")
    return sorted([{"image":r["image"],"similarity":cosine(query,r["embedding"])}
                   for r in records],key=lambda r:(-r["similarity"],r["image"]))[:limit]

class Embedder:
    def __init__(self):
        import torch
        from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
        self.torch=torch
        weights=MobileNet_V3_Small_Weights.DEFAULT
        self.transform=weights.transforms()
        self.model=mobilenet_v3_small(weights=weights).eval()
    def encode(self,path):
        from PIL import Image, ImageOps
        with Image.open(path) as im:
            x=self.transform(ImageOps.exif_transpose(im).convert("RGB")).unsqueeze(0)
        with self.torch.inference_mode():
            v=self.model.avgpool(self.model.features(x)).flatten(1)
            return self.torch.nn.functional.normalize(v,dim=1)[0].tolist()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    i=sub.add_parser("index")
    i.add_argument("folder")
    i.add_argument("--index",default="outputs/poc05/index.json")
    s=sub.add_parser("search")
    s.add_argument("image")
    s.add_argument("--index",default="outputs/poc05/index.json")
    s.add_argument("--top",type=int,default=5)
    a=p.parse_args()
    path=Path(a.index)
    model=Embedder()
    if a.action=="index":
        folder=Path(a.folder)
        if not folder.is_dir(): p.error("Gallery folder does not exist")
        records=[]; errors=[]
        for f in sorted(folder.rglob("*")):
            if f.is_file() and f.suffix.lower() in {".jpg",".jpeg",".png",".webp"}:
                try: records.append({"image":str(f.resolve()),"embedding":model.encode(f)})
                except (OSError,ValueError) as e: errors.append({"image":str(f),"error":str(e)})
        if not records: p.error("No readable gallery images")
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps({"model":"mobilenet_v3_small_imagenet_default","records":records}))
        print(json.dumps({"indexed":len(records),"errors":errors},indent=2))
    else:
        data=json.loads(path.read_text())
        if data["model"]!="mobilenet_v3_small_imagenet_default": p.error("Incompatible index")
        records=[r for r in data["records"] if Path(r["image"]).resolve()!=Path(a.image).resolve()]
        print(json.dumps({"matches":rank(model.encode(a.image),records,a.top),
                          "warning":"Visual similarity only. Human identity verification required."},indent=2))

if __name__=="__main__":
    main()
