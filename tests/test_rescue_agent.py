import pytest
from pocs.poc08.rescue import shelters,proposal,approve

def test_shelters():
    assert all(s["simulated"] for s in shelters(17.385,78.4867))
def test_approval():
    p=proposal("DEMO-1","DEMO-S1")
    assert approve(p,"APPROVE "+p["plan_hash"])["dispatched"] is False
def test_rejection():
    with pytest.raises(ValueError): approve(proposal("DEMO-1","DEMO-S1"),"yes")
def test_tampering():
    p=proposal("DEMO-1","DEMO-S1")
    p["shelter_id"]="DEMO-S2"
    with pytest.raises(ValueError): approve(p,"APPROVE "+p["plan_hash"])
