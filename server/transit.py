"""PRT BusTime adapter. Credentials and coordinates never enter logs."""
import json
import math
import os
import time
from datetime import datetime
from urllib.parse import urlencode
from urllib.request import urlopen
from zoneinfo import ZoneInfo

DIRECTIONS = {"downtown": "Downtown", "highland": "Highland Park"}
STALE_SECONDS = 90


class TransitError(Exception):
    pass


def distance_m(lat, lon, other_lat, other_lon):
    a, b = math.radians(lat), math.radians(other_lat)
    d = math.sin((b - a) / 2) ** 2 + math.cos(a) * math.cos(b) * math.sin(math.radians(other_lon - lon) / 2) ** 2
    return round(6371000 * 2 * math.asin(min(1, math.sqrt(d))))


def normalize_predictions(rows, stop_id, direction, now):
    """Keep route, boarding stop, direction and source timestamp explicit."""
    result = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        if str(row.get("rt")) != "71B" or str(row.get("stpid")) != stop_id or row.get("rtdir") != direction:
            continue
        # BusTime dyn is a dynamic action, NOT a live/scheduled flag.
        # 1 cancels the stop; 4 is drop-off only. Neither is boardable.
        if str(row.get("dyn", "0")) in ("1", "4") or row.get("typ") not in ("A", "D"):
            continue
        try:
            arrival = datetime.strptime(row["prdtm"], "%Y%m%d %H:%M").replace(tzinfo=ZoneInfo("America/New_York")).timestamp()
            observed = datetime.strptime(row["tmstmp"], "%Y%m%d %H:%M").replace(tzinfo=ZoneInfo("America/New_York")).timestamp()
        except (KeyError, TypeError, ValueError):
            continue
        if arrival < now - 30 or observed > now + 90:
            continue
        # Only getpredictions is consumed. No static timetable fallback is generated.
        result.append({"arrival_at": arrival, "observed_at": observed,
                       "kind": "live",
                       "delayed": str(row.get("dly", "false")).lower() == "true"})
    unique = {(r["arrival_at"], r["kind"]): r for r in result}
    return sorted(unique.values(), key=lambda r: r["arrival_at"])[:3]


class PRTProvider:
    mode = "live"

    def __init__(self):
        self.key = os.environ.get("PRT_API_KEY", "")
        self.base = os.environ.get("PRT_API_BASE", "https://truetime.rideprt.org/bustime/api/v3").rstrip("/")
        self.feed = os.environ.get("PRT_DATA_FEED", "")
        self.mapping = {"downtown": os.environ.get("PRT_DOWNTOWN_DIRECTION", ""),
                        "highland": os.environ.get("PRT_HIGHLAND_DIRECTION", "")}
        if not self.key:
            raise TransitError("Live mode requires PRT_API_KEY. Use --mode demo until you have access.")
        if not self.base.startswith("https://"):
            raise TransitError("PRT_API_BASE must use HTTPS.")
        self.cache = {}

    def request(self, method, **params):
        query = {"key": self.key, "format": "json", **params}
        if self.feed:
            query["rtpidatafeed"] = self.feed
        try:
            with urlopen(f"{self.base}/{method}?{urlencode(query)}", timeout=8) as response:
                body = json.loads(response.read(1_000_000))["bustime-response"]
        except Exception:
            raise TransitError("PRT could not be reached. Check the API settings and connection.") from None
        if not isinstance(body, dict):
            raise TransitError("PRT returned an unexpected response.")
        if "error" in body:
            messages = {e.get("msg", "") for e in body["error"]}
            if method == "getpredictions" and messages and messages <= {"No arrival times", "No service scheduled", "No data found for parameter(s)"}:
                return {"prd": []}
            raise TransitError("PRT rejected the request. Check your key, API allowance, feed and direction settings.")
        return body

    def catalog(self):
        if "catalog" not in self.cache or time.time() - self.cache["catalog"][0] > 3600:
            routes = self.request("getroutes").get("routes", [])
            if not any(str(r.get("rt")) == "71B" for r in routes):
                raise TransitError("71B is not listed in this feed. Verify current route identifiers with PRT.")
            dirs = self.request("getdirections", rt="71B").get("directions", [])
            self.cache["catalog"] = (time.time(), [{"id": d["id"], "name": d.get("name", d["id"])} for d in dirs])
        return self.cache["catalog"][1]

    def stops(self, direction):
        mapping = self.mapping[direction]
        if not mapping or mapping not in [d["id"] for d in self.catalog()] or self.mapping["downtown"] == self.mapping["highland"]:
            raise TransitError("Set distinct PRT_DOWNTOWN_DIRECTION and PRT_HIGHLAND_DIRECTION values after checking /api/catalog and PRT destinations.")
        key = "stops:" + direction
        if key not in self.cache or time.time() - self.cache[key][0] > 3600:
            rows = self.request("getstops", rt="71B", dir=mapping).get("stops", [])
            stops = [{"id": str(r["stpid"]), "name": r["stpnm"], "lat": float(r["lat"]), "lon": float(r["lon"])} for r in rows]
            self.cache[key] = (time.time(), stops)
        return self.cache[key][1]

    def predictions(self, direction, stop_id, now):
        rows = self.request("getpredictions", rt="71B", stpid=stop_id).get("prd", [])
        return normalize_predictions(rows, stop_id, self.mapping[direction], now)


class DemoProvider:
    mode = "demo"

    def __init__(self):
        self.reset("relaxed")

    def reset(self, scenario):
        self.scenario = scenario
        self.started_at = time.time()

    def catalog(self):
        return ["Sample Downtown", "Sample Highland Park"]

    def stops(self, direction):
        # Fictional IDs and illustrative positions, never a verified stop catalog.
        names = ["Fifth Ave at Bellefield Ave", "Fifth Ave at Bigelow Blvd", "Fifth Ave at Thackeray Ave"] if direction == "downtown" else ["Forbes Ave at Bellefield Ave", "Forbes Ave at Bigelow Blvd", "Forbes Ave at Craig St"]
        return [{"id": f"demo-{direction}-{i}", "name": name, "lat": 40.445 - i * .001, "lon": -79.95 - i * .002} for i, name in enumerate(names)]

    def predictions(self, direction, stop_id, now):
        if self.scenario == "offline":
            raise TransitError("Demo connection interrupted. Previously received estimates are unverified.")
        if self.scenario == "empty":
            return []
        minutes = {"relaxed": 18, "soon": 12, "leave": 9}[self.scenario]
        return [{"arrival_at": self.started_at + (minutes + offset) * 60,
                 "observed_at": now, "kind": "demo", "delayed": False} for offset in (0, 15, 31) if self.started_at + (minutes + offset) * 60 >= now]
