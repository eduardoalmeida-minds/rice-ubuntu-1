#!/usr/bin/env python3
# rice-ubuntu-1: managed session file
"""Open-Meteo cache for a manually selected city. Only refresh uses the network."""
import argparse
import fcntl
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
import time
import tomllib
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

SCRIPT = Path(__file__).resolve()
CONFIG = SCRIPT.with_name("rice-ubuntu-1-weather.toml")
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "rice-ubuntu-1"
ENDPOINT = "https://api.open-meteo.com/v1/forecast"
REFRESH = 900
RETRY = 300
STALE = 1800
EXPIRE = 21600
MAX_BYTES = 65536
CONDITIONS = {
    0: ("☀", "Clear"), 1: ("☀", "Mostly clear"), 2: ("⛅", "Partly cloudy"),
    3: ("☁", "Overcast"), 45: ("≋", "Fog"), 48: ("≋", "Freezing fog"),
    **dict.fromkeys((51, 53, 55), ("☂", "Drizzle")),
    **dict.fromkeys((56, 57), ("☂", "Freezing drizzle")),
    **dict.fromkeys((61, 63, 65), ("☂", "Rain")),
    **dict.fromkeys((66, 67), ("☂", "Freezing rain")),
    **dict.fromkeys((71, 73, 75, 77), ("❄", "Snow")),
    **dict.fromkeys((80, 81, 82), ("☂", "Showers")),
    **dict.fromkeys((85, 86), ("❄", "Snow showers")),
    **dict.fromkeys((95, 96, 99), ("⚡", "Thunderstorms")),
}


def number(value, lower, upper):
    if type(value) not in (int, float) or not math.isfinite(value) or not lower <= value <= upper:
        raise ValueError("Invalid numeric value")
    return value


def location(path=CONFIG):
    with path.open("rb") as source:
        data = tomllib.load(source)
    city = data["city"]
    if not isinstance(city, str) or not 1 <= len(city) <= 48 or not all(c.isalnum() or c in " ,.'-()" for c in city):
        raise ValueError("Invalid manually configured city label")
    return {"city": city, "latitude": float(number(data["latitude"], -90, 90)),
            "longitude": float(number(data["longitude"], -180, 180))}


def read_json(path):
    try:
        if path.is_symlink() or not path.is_file():
            return {}
        with path.open("rb") as source:
            data = json.loads(source.read(MAX_BYTES + 1))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_json(path, data):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as out:
        temporary = Path(out.name)
        json.dump(data, out, allow_nan=False)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def validate_current(data, now):
    temp = number(data["temperature_2m"], -100, 65)
    code, day = data["weather_code"], data["is_day"]
    if type(code) is not int or code not in CONDITIONS or type(day) is not int or day not in (0, 1):
        raise ValueError("Unknown weather code or day/night value")
    observed = number(data["time"], now - 3600, now + 900)
    return {"temperature_2m": temp, "weather_code": code, "is_day": day, "time": observed}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch(city, now):
    query = urlencode({"latitude": city["latitude"], "longitude": city["longitude"],
                       "current": "temperature_2m,weather_code,is_day", "temperature_unit": "celsius",
                       "timeformat": "unixtime", "timezone": "GMT"})
    request = Request(ENDPOINT + "?" + query, headers={"User-Agent": "rice-ubuntu-1/1.0", "Accept": "application/json"})
    with build_opener(NoRedirect()).open(request, timeout=8) as response:
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Weather response too large")
    payload = json.loads(raw)
    if payload["current_units"]["temperature_2m"] != "°C":
        raise ValueError("Unexpected temperature unit")
    return validate_current(payload["current"], now)


def cached(city, now, cache=CACHE):
    data = read_json(cache / "weather-v1.json")
    try:
        if data["location"] != city or data["provider"] != "open-meteo":
            return None
        fetched = number(data["fetched"], now - EXPIRE, now + 60)
        # Validate the model timestamp relative to fetch, not current time.
        current = validate_current(data["current"], fetched)
        age = max(0, now - fetched, now - current["time"])
        if age > EXPIRE:
            return None
        return current, age
    except (ValueError, KeyError, TypeError):
        return None


def display(city, now, cache=CACHE):
    result = cached(city, now, cache)
    if not result:
        return "Weather unavailable"
    current, age = result
    icon, description = CONDITIONS[current["weather_code"]]
    if not current["is_day"] and current["weather_code"] in (0, 1):
        icon = "☾"
    suffix = " · Cached" if age > STALE else ""
    return f'{icon} {round(current["temperature_2m"])}°C · {description}{suffix}'


def refresh(city, due=False, cache=CACHE, now=None, fetcher=fetch):
    now = time.time() if now is None else now
    cache.mkdir(mode=0o700, parents=True, exist_ok=True)
    if cache.is_symlink():
        raise ValueError("Refusing symlink cache directory")
    fd = os.open(cache / "weather-refresh.lock", os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        result = cached(city, now, cache)
        attempt = read_json(cache / "weather-attempt.json")
        last = attempt.get("time")
        if due and attempt.get("location") == city and type(last) in (int, float) and 0 <= now - last < RETRY:
            return True
        if due and result and result[1] < REFRESH:
            return True
        save_json(cache / "weather-attempt.json", {"location": city, "time": now})
        try:
            current = validate_current(fetcher(city, now), now)
        except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
            print(f"Weather refresh failed: {type(exc).__name__}; keeping last valid cache.", file=sys.stderr)
            return False
        save_json(cache / "weather-v1.json", {"location": city, "provider": "open-meteo", "fetched": now, "current": current})
        return True


def worker():
    signature = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE")
    runtime = os.environ.get("XDG_RUNTIME_DIR")
    if not signature or not runtime:
        return 1
    key = hashlib.sha256(signature.encode()).hexdigest()[:24]
    fd = os.open(Path(runtime) / f"rice-weather-{key}.lock", os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 0
        while SCRIPT.is_file() and CONFIG.is_file():
            try:
                subprocess.run(["hyprctl", "monitors"], check=True, timeout=4,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except (OSError, subprocess.SubprocessError):
                return 0
            try:
                subprocess.run([sys.executable, str(SCRIPT), "refresh", "--due"], timeout=20,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except (OSError, subprocess.SubprocessError):
                pass
            time.sleep(60)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("show", "location", "status", "validate", "refresh", "worker"))
    parser.add_argument("--due", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    if args.command == "worker":
        return worker()
    try:
        city = location()
        if args.command == "validate":
            return 0
        if args.command == "location":
            print(city["city"] + " · Open-Meteo.com")
        elif args.command == "show":
            print(display(city, time.time()))
        elif args.command == "status":
            result = cached(city, time.time())
            print(city["city"] + " | Open-Meteo | " + (f"cache age {int(result[1] // 60)} min" if result else "no valid cache"))
            print(display(city, time.time()))
        elif args.command == "refresh":
            if not refresh(city, args.due):
                return 1
            if not args.due:
                print(display(city, time.time()))
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        if args.command == "show":
            print("Weather unavailable")
        elif args.command == "location":
            print("Location not configured")
        else:
            print(f"Weather: {type(exc).__name__}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
