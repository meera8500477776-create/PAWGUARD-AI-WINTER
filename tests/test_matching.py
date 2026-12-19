import pytest
from pocs.poc05.match import cosine,rank

def test_identical():
    assert cosine([1,2],[1,2])==pytest.approx(1)

def test_orthogonal():
    assert cosine([1,0],[0,1])==0

def test_rank():
    assert rank([1,0],[{"image":"b","embedding":[0,1]},{"image":"a","embedding":[1,0]}],1)[0]["image"]=="a"

def test_invalid():
    with pytest.raises(ValueError): cosine([0,0],[1,2])
    with pytest.raises(ValueError): cosine([1],[1,2])
