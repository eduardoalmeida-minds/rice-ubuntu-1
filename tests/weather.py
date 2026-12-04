#!/usr/bin/env python3
"""Offline tests for manual location, cache freshness, provider mapping and failures."""
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("weather", root / "config/hypr/session/rice-ubuntu-1-weather.py")
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)
city = w.location()
assert city == {"city": "Miami, Florida", "latitude": 25.7617, "longitude": -80.1918}
assert subprocess.check_output([sys.executable, str(w.SCRIPT), "location"], text=True).strip() == "Miami, Florida"
now = 1800000000
calls = []


def sample(city, stamp):
    calls.append(city)
    return {"temperature_2m": 26.4, "weather_code": 2, "is_day": 1, "time": stamp}


with tempfile.TemporaryDirectory() as tmp:
    cache = Path(tmp)
    assert w.display(city, now, cache) == "Weather unavailable"
    assert w.refresh(city, True, cache, now, sample)
    assert w.display(city, now, cache) == "☁︎ 26°C · Partly cloudy"
    assert w.refresh(city, True, cache, now + 899, sample)
    assert len(calls) == 1
    assert w.refresh(city, True, cache, now + 900, sample)
    assert len(calls) == 2
    assert "Cached" in w.display(city, now + 900 + 1801, cache)
    assert w.display(city, now + 900 + 21601, cache) == "Weather unavailable"
    other = dict(city, city="Orlando, Florida", latitude=28.5383, longitude=-81.3792)
    assert w.display(other, now + 900, cache) == "Weather unavailable"
    original = (cache / "weather-v1.json").read_bytes()

    def offline(*args):
        calls.append("offline")
        raise OSError("offline")

    assert not w.refresh(city, False, cache, now + 1800, offline)
    assert (cache / "weather-v1.json").read_bytes() == original
    assert w.refresh(city, True, cache, now + 1801, offline)
    assert calls.count("offline") == 1
    assert not w.refresh(city, False, cache, now + 2100, lambda *_: {"temperature_2m": 1000})
    assert (cache / "weather-v1.json").read_bytes() == original
    (cache / "weather-v1.json").write_text("not JSON")
    assert w.display(city, now + 2100, cache) == "Weather unavailable"
    bad = cache / "bad.toml"
    bad.write_text('city = "Miami"\nlatitude = 999\nlongitude = -80\n')
    try:
        w.location(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid coordinates accepted")

# Verify exact request parameters and response parsing without any network.
class Response:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read(self, size):
        return json.dumps({"current_units": {"temperature_2m": "°C"}, "current": {
            "temperature_2m": 21.5, "weather_code": 0, "is_day": 0, "time": now}}).encode()


class Opener:
    def open(self, request, timeout):
        url = urlsplit(request.full_url)
        query = parse_qs(url.query)
        assert url.scheme == "https" and url.hostname == "api.open-meteo.com"
        assert query["latitude"] == ["25.7617"] and query["longitude"] == ["-80.1918"]
        assert query["temperature_unit"] == ["celsius"] and query["timeformat"] == ["unixtime"]
        assert timeout == 8
        return Response()


w.build_opener = lambda *_: Opener()
assert w.fetch(city, now)["is_day"] == 0
assert w.CONDITIONS[99][1] == "Thunderstorms"
print("PASS: manual city, HTTPS request, condition mapping, freshness, stale/expired cache, offline preservation, retry throttle, invalid data")
