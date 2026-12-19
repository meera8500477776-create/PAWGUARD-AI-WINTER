import pytest
from pocs.poc07.cluster import cluster

def test_empty():
    assert cluster([])=={"clusters":[],"noise":[]}

def test_duplicate():
    with pytest.raises(ValueError):
        cluster([{"id":"a","lat":0,"lon":0}]*2)

def test_groups():
    pytest.importorskip("sklearn")
    r=cluster([{"id":str(i),"lat":0,"lon":lon} for i,lon in enumerate([0,.001,.002,1])])
    assert len(r["clusters"])==1
    assert r["clusters"][0]["report_count"]==3
    assert r["noise"]==["3"]
