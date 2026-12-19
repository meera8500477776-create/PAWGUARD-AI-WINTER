import pytest
from pydantic import ValidationError
from backend.donations import Contribution,receipt
def test_invalid_amount():
    with pytest.raises(ValidationError):
        Contribution(campaign_id="demo",amount_rupees=0,request_key="demo-request-12345")
def test_receipt_never_claims_payment():
    r=receipt({"id":"d","campaign_id":"c","amount_paise":10000,"created_at":"demo"})
    assert r["simulated"] is True
    assert r["payment_processed"] is False
