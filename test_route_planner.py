from unittest.mock import patch, MagicMock
import urllib.parse

def build_route_url(base_url, api_key, vehicle, waypoints):
    points_query = "".join([f"&point={wp[1]}%2C{wp[2]}" for wp in waypoints])
    return base_url + urllib.parse.urlencode({"key": api_key, "vehicle": vehicle}) + points_query

def test_multi_stop_url_building():
    waypoints = [
        (200, 14.5995, 120.9842, "Manila"),
        (200, 15.1450, 120.5887, "Angeles"),
        (200, 16.4023, 120.5960, "Baguio"),
    ]
    url = build_route_url("https://graphhopper.com/api/1/route?", "TEST_KEY", "car", waypoints)
    assert "vehicle=car" in url
    assert url.count("&point=") == 3
    assert "&point=14.5995%2C120.9842&point=15.145%2C120.5887&point=16.4023%2C120.596" in url