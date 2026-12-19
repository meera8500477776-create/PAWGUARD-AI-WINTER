import io
import pytest
from PIL import Image
from fastapi import HTTPException
from backend.reports import sanitize

def test_valid_image():
    f=io.BytesIO()
    Image.new("RGB",(20,20)).save(f,format="PNG")
    assert sanitize(f.getvalue()).startswith(b"\xff\xd8")
def test_invalid_image():
    with pytest.raises(HTTPException) as e: sanitize(b"not image")
    assert e.value.status_code==422
def test_large_image():
    with pytest.raises(HTTPException) as e: sanitize(b"x"*(8*1024*1024+1))
    assert e.value.status_code==413
