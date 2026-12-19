import pytest
np = pytest.importorskip("numpy")
pytest.importorskip("cv2")
from pocs.poc04.segment import foreground_mask, extract_rgba

def test_mask_threshold_and_size():
    mask = foreground_mask([[0.,.9]],4,2)
    assert mask.shape == (2,4)
    assert mask.tolist() == [[0,0,255,255],[0,0,255,255]]

def test_transparent_background():
    image = np.full((1,2,3),100,dtype=np.uint8)
    mask = np.array([[0,255]],dtype=np.uint8)
    assert extract_rgba(image,mask).tolist() == [[[0,0,0,0],[100,100,100,255]]]

def test_empty_foreground():
    assert not foreground_mask([[0]],2,2).any()
