import argparse
import json

def main():
    import torch
    from PIL import Image
    from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
    p = argparse.ArgumentParser()
    p.add_argument("image")
    p.add_argument("--model",default="outputs/poc02/model.pt")
    a = p.parse_args()
    model = mobilenet_v3_small(weights=None)
    model.classifier[-1] = torch.nn.Linear(model.classifier[-1].in_features,2)
    model.load_state_dict(torch.load(a.model,map_location="cpu",weights_only=True))
    model.eval()
    x = MobileNet_V3_Small_Weights.DEFAULT.transforms()(Image.open(a.image).convert("RGB"))
    with torch.no_grad():
        scores = model(x.unsqueeze(0)).softmax(1)[0].tolist()
    print(json.dumps({"prediction":["cat","dog"][scores.index(max(scores))],"scores":dict(zip(["cat","dog"],scores)),"limitation":"Closed-set classifier; not suitable for non-pet images."}))

if __name__ == "__main__":
    main()
