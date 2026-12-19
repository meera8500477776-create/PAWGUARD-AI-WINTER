from pocs.poc03.pose import visible_points

def test_visible_points():
    assert visible_points([[1,2],[3,4]], [.8,.2], .4) == [
        {"index":0,"x":1.0,"y":2.0,"confidence":.8}]

def test_empty_points():
    assert visible_points([],[],.4) == []

def test_threshold_boundary():
    assert len(visible_points([[0,0]],[.4],.4)) == 1
