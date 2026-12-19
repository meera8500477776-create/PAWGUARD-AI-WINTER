import pytest
from pocs.poc08.rescue import proposal,approve

def test_registered_shelter_approval():
    sid="registered-test-shelter"
    with pytest.raises(ValueError):
        proposal("report",sid)
    plan=proposal("report",sid,[sid])
    with pytest.raises(ValueError):
        approve(plan,"APPROVE "+plan["plan_hash"])
    with pytest.raises(ValueError):
        approve(plan,"APPROVE",[sid])
    result=approve(plan,"APPROVE "+plan["plan_hash"],[sid])
    assert result["status"]=="demo_approved"
    assert result["dispatched"] is False
