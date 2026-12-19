"""Actual CPU runtime and optional inference diagnostics; no synthetic predictions."""
import argparse,json,traceback
from pathlib import Path
def run():
    p=argparse.ArgumentParser()
    p.add_argument("--image",type=Path)
    a=p.parse_args()
    result={}
    try:
        import torch
        result["torch"]={"version":torch.__version__,"cpu_tensor":(torch.ones(2,2)@torch.ones(2,2)).tolist()}
        import torchvision
        result["torchvision"]=torchvision.__version__
        from torchvision.ops import nms
        result["torchvision_nms"]=nms(torch.tensor([[0.,0.,10.,10.]]),torch.tensor([.9]),.5).tolist()
        if a.image:
            if not a.image.is_file(): raise FileNotFoundError(a.image)
            from ultralytics import YOLO
            for weights in ("yolo11n.pt","yolo11n-seg.pt"):
                prediction=YOLO(weights).predict(str(a.image),device="cpu",verbose=False)[0]
                result[weights]={"boxes":len(prediction.boxes),"classes":[prediction.names[int(b.cls.item())] for b in prediction.boxes],"masks":0 if prediction.masks is None else len(prediction.masks)}
    except Exception as e:
        result["error"]={"type":type(e).__name__,"message":str(e)}
        traceback.print_exc()
    print(json.dumps(result,indent=2))
    return 1 if "error" in result else 0
if __name__=="__main__": raise SystemExit(run())
