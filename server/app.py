"""Dependency-free, single-owner Bus Buddy prototype. Run: python3 -m server.app."""
import argparse
import ipaddress
import json
import math
import mimetypes
import os
from pathlib import Path
import secrets
import threading
import time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from .transit import DIRECTIONS, STALE_SECONDS, DemoProvider, PRTProvider, TransitError, distance_m

ROOT = Path(__file__).resolve().parents[1]
TRIP_SECONDS = 7200


class InputError(Exception):
    pass


def number(value, name, low, high, integer=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high or (integer and int(value) != value):
        raise InputError(f"{name} must be {'an integer' if integer else 'a number'} from {low} to {high}.")
    return int(value) if integer else value


def direction_of(data):
    direction = data.get("direction")
    if not isinstance(direction, str) or direction not in DIRECTIONS:
        raise InputError("Choose Downtown or Highland Park.")
    return direction


class Buddy:
    def __init__(self, provider, clock=time.time):
        self.provider, self.clock = provider, clock
        self.direction = "downtown"
        self.profiles = {}
        self.cached = {}
        self.last_attempt = {}
        self.errors = {}
        self.device_seen = 0
        self.lock = threading.RLock()

    def nearby(self, data):
        direction = direction_of(data)
        lat, lon = data.get("lat"), data.get("lon")
        rows = self.provider.stops(direction)
        if lat is not None or lon is not None:
            lat = number(lat, "Latitude", -90, 90)
            lon = number(lon, "Longitude", -180, 180)
            if self.provider.mode != "demo":
                rows = [{**r, "distance_m": distance_m(lat, lon, r["lat"], r["lon"])} for r in rows]
                rows = sorted((r for r in rows if r["distance_m"] <= 2000), key=lambda r: r["distance_m"])[:8]
        # Raw phone coordinates are used only above; they are never stored.
        return {"stops": [{k: v for k, v in row.items() if k not in ("lat", "lon")} for row in rows], "mode": self.provider.mode}

    def start(self, data):
        direction = direction_of(data)
        walk = number(data.get("walk_minutes"), "Walking time", 0, 90, True)
        buffer = number(data.get("buffer_minutes"), "Buffer", 0, 30, True)
        if data.get("walk_confirmed") is not True:
            raise InputError("Confirm your walking time for this stop.")
        stop = next((s for s in self.provider.stops(direction) if s["id"] == data.get("stop_id")), None)
        if stop is None:
            raise InputError("Select a stop served in this direction.")
        if self.provider.mode == "demo" and not any(p["expires_at"] > self.clock() for p in self.profiles.values()):
            self.provider.reset(self.provider.scenario)
            self.last_attempt.clear()
        self.profiles[direction] = {"stop": {"id": stop["id"], "name": stop["name"]}, "walk_minutes": walk,
                                    "buffer_minutes": buffer, "expires_at": self.clock() + TRIP_SECONDS}
        self.direction = direction
        return self.snapshot()

    def toggle(self):
        self.direction = "highland" if self.direction == "downtown" else "downtown"
        return self.snapshot()

    def end(self):
        self.profiles.clear()
        self.cached.clear()
        self.last_attempt.clear()
        self.errors.clear()
        return self.snapshot()

    def snapshot(self):
        now = self.clock()
        for key in list(self.profiles):
            if self.profiles[key]["expires_at"] <= now:
                del self.profiles[key]
        retained = {(d, p["stop"]["id"]) for d, p in self.profiles.items()}
        for cache in (self.cached, self.last_attempt, self.errors):
            for key in list(cache):
                if key not in retained:
                    del cache[key]
        base = {"route": "71B", "direction": self.direction, "destination": DIRECTIONS[self.direction],
                "mode": self.provider.mode, "server_time": now, "stale_after_seconds": STALE_SECONDS,
                "device_connected": bool(self.device_seen and now - self.device_seen < 45),
                "active": False, "status": "idle", "arrivals": [], "mood": "idle", "leave_in_seconds": None,
                "age_seconds": None, "message": "Choose a stop and start your trip."}
        if self.provider.mode == "demo":
            base["scenario"] = self.provider.scenario
        profile = self.profiles.get(self.direction)
        if not profile:
            return base
        key = (self.direction, profile["stop"]["id"])
        if now - self.last_attempt.get(key, -1e20) >= 30:
            self.last_attempt[key] = now
            try:
                rows = self.provider.predictions(self.direction, profile["stop"]["id"], now)
                self.cached[key] = (rows, now)
                self.errors.pop(key, None)
            except TransitError as error:
                self.errors[key] = str(error)
        rows, fetched = self.cached.get(key, ([], None))
        observed = min((r["observed_at"] for r in rows), default=fetched)
        age = max(0, now - observed) if observed is not None else None
        stale = age is None or age > STALE_SECONDS or key in self.errors
        arrivals = [{**r, "in_seconds": max(0, round(r["arrival_at"] - now))} for r in rows if r["arrival_at"] >= now - 30]
        leave = round(arrivals[0]["arrival_at"] - now - (profile["walk_minutes"] + profile["buffer_minutes"]) * 60) if arrivals and not stale else None
        mood = "offline" if stale else "idle" if leave is None else "leave" if leave <= 0 else "soon" if leave <= 180 else "relaxed"
        base.update(profile, active=True, arrivals=arrivals, age_seconds=round(age) if age is not None else None,
                    status="stale" if stale else "ok" if arrivals else "no_predictions", mood=mood,
                    leave_in_seconds=leave, message=self.errors.get(key, "Estimates are out of date." if stale else "No predictions available. Service may still be running." if not arrivals else ""))
        return base


def credentials(path):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.exists():
        return json.loads(path.read_text())
    result = {"owner_token": secrets.token_urlsafe(32), "device_token": secrets.token_urlsafe(32)}
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
        json.dump(result, f, indent=2)
    return result


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, buddy, tokens, public_origin=""):
        self.buddy, self.tokens, self.public_origin = buddy, tokens, public_origin.rstrip("/")
        self.sessions = {}
        self.login_attempts = {}
        super().__init__(address, Handler)


class Handler(BaseHTTPRequestHandler):
    server_version = "BusBuddy/0.1"

    def log_message(self, *_):
        pass  # Never log request bodies, tokens, or coordinates.

    def reply(self, code, data, content_type="application/json", cookie=None):
        payload = json.dumps(data, allow_nan=False).encode() if content_type == "application/json" else data
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(payload)

    def local(self):
        try:
            return ipaddress.ip_address(self.client_address[0]).is_loopback and urlsplit("http://" + self.headers.get("Host", "")).hostname in ("localhost", "127.0.0.1", "::1")
        except ValueError:
            return False

    def origin_ok(self):
        origin = self.headers.get("Origin")
        allowed = {self.server.public_origin} if self.server.public_origin else set()
        if self.local():
            allowed.add("http://" + self.headers.get("Host", ""))
        return origin is None or origin in allowed

    def role(self):
        auth = self.headers.get("Authorization", "")
        for role, name in (("owner", "owner_token"), ("device", "device_token")):
            if secrets.compare_digest(auth.encode(), ("Bearer " + self.server.tokens[name]).encode()):
                return role
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
            session = cookie.get("buddy_session")
            if session and self.server.sessions.get(session.value, 0) > time.time():
                return "owner"
        except Exception:
            pass
        return None

    def session(self):
        now = time.time()
        self.server.sessions = {k: v for k, v in self.server.sessions.items() if v > now}
        if len(self.server.sessions) >= 100:
            self.server.sessions.clear()
        key = secrets.token_urlsafe(32)
        self.server.sessions[key] = now + 86400
        secure = "; Secure" if self.server.public_origin.startswith("https:") else ""
        self.reply(200, {"ok": True}, cookie=f"buddy_session={key}; HttpOnly; SameSite=Strict; Path=/; Max-Age=86400{secure}")

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/info":
            return self.reply(200, {"mode": self.server.buddy.provider.mode, "authenticated": self.role() == "owner", "local": self.local()})
        if path.startswith("/api/"):
            role = self.role()
            if not role:
                return self.reply(401, {"error": "Pair this browser using your owner token."})
            try:
                with self.server.buddy.lock:
                    if path == "/api/state":
                        if role == "device":
                            self.server.buddy.device_seen = self.server.buddy.clock()
                        return self.reply(200, self.server.buddy.snapshot())
                    if path == "/api/catalog" and role == "owner":
                        return self.reply(200, {"directions": self.server.buddy.provider.catalog()})
            except TransitError as error:
                return self.reply(503, {"error": str(error)})
            return self.reply(404, {"error": "Not found."})
        files = {"/": "index.html", "/app.js": "app.js", "/style.css": "style.css", "/favicon.svg": "favicon.svg"}
        if path not in files:
            return self.reply(404, {"error": "Not found."})
        file = ROOT / "web" / files[path]
        self.reply(200, file.read_bytes(), (mimetypes.guess_type(file.name)[0] or "text/plain") + "; charset=utf-8")

    def do_POST(self):
        if not self.origin_ok():
            return self.reply(403, {"error": "Use the configured companion-page origin."})
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.reply(415, {"error": "JSON required."})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192:
                return self.reply(413, {"error": "Request too large or empty."})
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError()
        except (ValueError, UnicodeError):
            return self.reply(400, {"error": "Invalid JSON object."})
        path = urlsplit(self.path).path
        if path == "/api/login":
            peer = self.client_address[0]
            now = time.time()
            attempts = self.server.login_attempts.setdefault(peer, [])
            attempts[:] = [t for t in attempts if now - t < 60]
            if len(attempts) >= 5:
                return self.reply(429, {"error": "Wait a minute before trying again."})
            attempts.append(now)
            token = data.get("token", "")
            if self.local() or (isinstance(token, str) and secrets.compare_digest(token.encode(), self.server.tokens["owner_token"].encode())):
                return self.session()
            return self.reply(401, {"error": "That owner token did not match."})
        role = self.role()
        if not role:
            return self.reply(401, {"error": "Pair this browser first."})
        if role == "device" and path != "/api/toggle":
            return self.reply(403, {"error": "This action needs the paired phone."})
        buddy = self.server.buddy
        try:
            with buddy.lock:
                if path == "/api/nearby":
                    result = buddy.nearby(data)
                elif path == "/api/trip":
                    result = buddy.start(data)
                elif path == "/api/end":
                    result = buddy.end()
                elif path == "/api/toggle":
                    result = buddy.toggle()
                elif path == "/api/demo" and buddy.provider.mode == "demo":
                    scenario = data.get("scenario")
                    if scenario not in ("relaxed", "soon", "leave", "offline", "empty"):
                        raise InputError("Unknown demo scenario.")
                    buddy.provider.reset(scenario)
                    buddy.last_attempt.clear()
                    result = buddy.snapshot()
                else:
                    return self.reply(404, {"error": "Not found."})
            self.reply(200, result)
        except InputError as error:
            self.reply(400, {"error": str(error)})
        except TransitError as error:
            self.reply(503, {"error": str(error)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("demo", "live"), default="demo")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--public-origin", default=os.environ.get("BUDDY_PUBLIC_ORIGIN", ""))
    args = parser.parse_args()
    if args.public_origin and not args.public_origin.startswith("https://"):
        parser.error("--public-origin must be the HTTPS URL serving the phone page.")
    try:
        provider = DemoProvider() if args.mode == "demo" else PRTProvider()
    except TransitError as error:
        parser.error(str(error))
    server = Server((args.host, args.port), Buddy(provider), credentials(ROOT / ".busbuddy" / "credentials.json"), args.public_origin)
    print(f"Bus Buddy ({args.mode}) → http://{args.host}:{args.port}", flush=True)
    print("Private owner/device tokens: .busbuddy/credentials.json. Trip state lives only in memory.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    main()
