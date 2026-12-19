import io
from PIL import Image
from fastapi.testclient import TestClient
from backend import main,reports
from backend.analytics_app import app

def test_private_report(tmp_path,monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"reports.db")
    monkeypatch.setattr(reports,"ROOT",tmp_path/"images")
    with TestClient(app) as c:
        def login(email):
            body={"email":email,"password":"integration-password-123"}
            assert c.post("/api/auth/register",json=body).status_code==201
            return {"Authorization":"Bearer "+c.post("/api/auth/login",json=body).json()["access_token"]}
        owner=login("owner@example.com")
        other=login("other@example.com")
        b=io.BytesIO()
        Image.new("RGB",(32,32),"white").save(b,format="PNG")
        fields={"species":"dog","description":"Fictional test report","lat":"17.385","lon":"78.4867"}
        response=c.post("/api/animal-reports",headers=owner,data=fields,files={"image":("test.png",b.getvalue(),"image/png")})
        assert response.status_code==201,response.text
        rid=response.json()["id"]
        assert c.get("/api/animal-reports",headers=owner).json()[0]["id"]==rid
        assert c.get("/api/animal-reports",headers=other).json()==[]
        assert c.get(f"/api/animal-reports/{rid}/image",headers=other).status_code==404
        image=c.get(f"/api/animal-reports/{rid}/image",headers=owner)
        assert image.status_code==200
        assert image.headers["content-type"]=="image/jpeg"
        assert c.post("/api/animal-reports",headers=owner,data=fields,files={"image":("bad.png",b"invalid","image/png")}).status_code==422
