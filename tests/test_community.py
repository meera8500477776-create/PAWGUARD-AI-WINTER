from backend.community import distance
def test_distance():
    assert distance(0,0,0,0)==0
    assert 111<distance(0,0,0,1)<112
