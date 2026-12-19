import pytest
from backend.movement import summarize

def point(i,x,y,species="dog"):
    return {"sample":i,"x":x,"y":y,"species":species}

def test_displacement():
    result=summarize([point(1,0,0),point(2,.3,.4)])
    assert result["observed_steps"]==1
    assert result["displacement_frame_fraction"]==pytest.approx(.5)

def test_gap_and_species_change():
    result=summarize([point(1,0,0),point(3,.3,.4),point(4,.5,.5,"cat")])
    assert result["observed_steps"]==0
    assert result["mean_step_frame_fraction"] is None

def test_stationary():
    assert summarize([point(1,.5,.5),point(2,.5,.5)])["displacement_frame_fraction"]==0
