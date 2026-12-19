from pocs.poc06.weather import screen,fetch
import pytest
def weather(**kw):
    return dict({"temperature_2m":20,"apparent_temperature":20,"relative_humidity_2m":50,"precipitation":0,"wind_speed_10m":5},**kw)
def test_normal():
    assert screen(weather())["level"]=="no_rule_triggered"
def test_cold():
    assert screen(weather(apparent_temperature=4))["level"]=="caution"
def test_combined():
    assert screen(weather(apparent_temperature=4,precipitation=2))["level"]=="elevated"
def test_missing():
    assert screen({})["level"]=="unknown"
def test_invalid_coordinates():
    with pytest.raises(ValueError): fetch(91,0)
