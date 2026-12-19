import argparse
import json
import time
from pathlib import Path

def main():
    import torch
    from torch import nn
    from torch.utils.data import DataLoader, Subset
    from torchvision.datasets import OxfordIIITPet
    from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
    from sklearn.metrics import classification_report, confusion_matrix
    from sklearn.model_selection import train_test_split
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data/pets")
    p.add_argument("--output", default="outputs/poc02")
    p.add_argument("--epochs", type=int, default=3)
    p.add_argument("--limit", type=int, default=800)
    a = p.parse_args()
    if a.epochs < 1 or a.limit < 20:
        p.error("epochs >= 1 and limit >= 20 required")
    torch.manual_seed(42)
    torch.set_num_threads(min(4, torch.get_num_threads()))
    weights = MobileNet_V3_Small_Weights.DEFAULT
    transform = weights.transforms()
    train = OxfordIIITPet(a.data, split="trainval", download=True, transform=transform)
    test = OxfordIIITPet(a.data, split="test", download=True, transform=transform)
    # Official filenames encode breed; cat breed names start uppercase.
    # Verify against official species annotations before using labels.
    def labels(ds):
        annotation = Path(a.data) / "oxford-iiit-pet" / "annotations" / ("trainval.txt" if ds is train else "test.txt")
        mapping = {}
        for line in annotation.read_text().splitlines():
            name, _, species, _ = line.split()
            mapping[name] = int(species) - 1
        return [mapping[path.stem] for path in ds._images]
    class Species(torch.utils.data.Dataset):
        def __init__(self, ds):
            self.ds, self.targets = ds, labels(ds)
        def __len__(self): return len(self.ds)
        def __getitem__(self, i): return self.ds[i][0], self.targets[i]
    tr, te = Species(train), Species(test)
    ids = list(range(len(tr)))
    if a.limit < len(ids):
        ids, _ = train_test_split(ids, train_size=a.limit, stratify=tr.targets, random_state=42)
    ti, vi = train_test_split(ids, test_size=.2, stratify=[tr.targets[i] for i in ids], random_state=42)
    ei = list(range(len(te)))
    if a.limit < len(ei):
        ei, _ = train_test_split(ei, train_size=a.limit, stratify=te.targets, random_state=42)
    def loader(ds, ids, shuffle=False):
        return DataLoader(Subset(ds, ids), batch_size=16, shuffle=shuffle, num_workers=0)
    model = mobilenet_v3_small(weights=weights)
    for param in model.parameters(): param.requires_grad = False
    model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, 2)
    optimizer = torch.optim.Adam(model.classifier[-1].parameters(), lr=.003)
    loss_fn = nn.CrossEntropyLoss()
    def evaluate(dl):
        model.eval()
        ys, ps, total = [], [], 0.
        start = time.perf_counter()
        with torch.no_grad():
            for x, y in dl:
                z = model(x)
                total += loss_fn(z,y).item()*len(y)
                ys.extend(y.tolist()); ps.extend(z.argmax(1).tolist())
        return ys, ps, total/len(ys), (time.perf_counter()-start)*1000/len(ys)
    history = []
    best = float("inf")
    out = Path(a.output); out.mkdir(parents=True, exist_ok=True)
    for epoch in range(a.epochs):
        model.eval() # freeze batch normalization and dropout
        total = 0.
        for x,y in loader(tr,ti,True):
            optimizer.zero_grad()
            loss = loss_fn(model(x),y)
            loss.backward(); optimizer.step()
            total += loss.item()*len(y)
        y,pred,val,_ = evaluate(loader(tr,vi))
        row = {"epoch":epoch+1,"train_loss":total/len(ti),"val_loss":val,"val_accuracy":sum(a==b for a,b in zip(y,pred))/len(y)}
        history.append(row); print(row)
        if val < best:
            best = val
            torch.save(model.state_dict(),out/"model.pt")
    model.load_state_dict(torch.load(out/"model.pt",weights_only=True))
    y,pred,loss,ms = evaluate(loader(te,ei))
    report = {"classes":["cat","dog"],"train_count":len(ti),"validation_count":len(vi),"test_count":len(ei),"history":history,"test_loss":loss,"metrics":classification_report(y,pred,labels=[0,1],target_names=["cat","dog"],output_dict=True,zero_division=0),"confusion_matrix":confusion_matrix(y,pred,labels=[0,1]).tolist(),"evaluation_ms_per_image_including_loading":ms,"seed":42,"pretrained_backbone":True}
    (out/"metrics.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))

if __name__ == "__main__":
    main()
