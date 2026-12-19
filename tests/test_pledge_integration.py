from backend import main,auth,donations
from fastapi import HTTPException
import pytest

def test_pledge_idempotency(tmp_path,monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"giving.db")
    main.init()
    auth.init_auth()
    donations.init_donations()
    with main.db() as c:
        c.execute("INSERT INTO users(id,email,password,role) VALUES(?,?,?,?)",("a","a@example.com","unused","administrator"))
        c.execute("INSERT INTO users(id,email,password,role) VALUES(?,?,?,?)",("b","b@example.com","unused","citizen"))
    admin={"id":"a","role":"administrator"}
    citizen={"id":"b","role":"citizen"}
    cid=donations.create(donations.Campaign(title="Demo blankets",category="blankets",goal_rupees=500),admin)["id"]
    body=donations.Contribution(campaign_id=cid,amount_rupees=100,request_key="test-key-123456789")
    first=donations.contribute(body,citizen)
    assert first==donations.contribute(body,citizen)
    assert first["payment_processed"] is False
    assert donations.campaigns(citizen)[0]["pledged_paise"]==10000
    assert donations.history(admin)==[]
    with pytest.raises(HTTPException) as exc:
        donations.contribute(body.model_copy(update={"amount_rupees":200}),citizen)
    assert exc.value.status_code==409
    donations.close(cid,admin)
    assert donations.contribute(body,citizen)==first
    with pytest.raises(HTTPException):
        donations.contribute(body.model_copy(update={"request_key":"another-key-123456"}),citizen)
