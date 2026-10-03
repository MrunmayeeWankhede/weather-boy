import http.client
import json
import os
import tempfile
import threading
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

from server.app import Buddy, InputError, Server, credentials
from server.transit import DemoProvider, PRTProvider, TransitError, distance_m, normalize_predictions


class FakeProvider(DemoProvider):
    mode = "live"

    def __init__(self):
        self.calls = 0
        self.fail = False
        self.empty = False
        self.old = False

    def predictions(self, direction, stop_id, now):
        self.calls += 1
        if self.fail:
            raise TransitError("Upstream unavailable")
        if self.empty:
            return []
        return [{"arrival_at": now + 720, "observed_at": now - (100 if self.old else 0), "kind": "live", "delayed": False}]


class BuddyTests(unittest.TestCase):
    def setUp(self):
        self.now = 1780000000.0
        self.provider = FakeProvider()
        self.buddy = Buddy(self.provider, lambda: self.now)

    def start(self, direction="downtown", **changes):
        return self.buddy.start({"direction": direction, "stop_id": f"demo-{direction}-0", "walk_minutes": 7, "buffer_minutes": 2, "walk_confirmed": True, **changes})

    def test_leave_arithmetic_and_cache(self):
        self.assertEqual(self.start()["leave_in_seconds"], 180)
        self.now += 10
        self.assertEqual(self.buddy.snapshot()["leave_in_seconds"], 170)
        self.assertEqual(self.provider.calls, 1)

    def test_offline_suppresses_departure_and_preserves_observation_time(self):
        initial = self.start()
        self.provider.fail = True
        self.now += 31
        state = self.buddy.snapshot()
        self.assertEqual(state["status"], "stale")
        self.assertIsNone(state["leave_in_seconds"])
        self.assertEqual(state["age_seconds"], 31)
        self.assertEqual(state["arrivals"][0]["arrival_at"], initial["arrivals"][0]["arrival_at"])

    def test_stale_upstream_timestamp_is_not_freshened_by_fetch(self):
        self.provider.old = True
        state = self.start()
        self.assertEqual(state["status"], "stale")
        self.assertEqual(state["age_seconds"], 100)
        self.assertIsNone(state["leave_in_seconds"])

    def test_empty_predictions_replace_old_data_without_claiming_no_service(self):
        self.start()
        self.provider.empty = True
        self.now += 31
        state = self.buddy.snapshot()
        self.assertEqual(state["status"], "no_predictions")
        self.assertEqual(state["arrivals"], [])
        self.assertIn("may still", state["message"])

    def test_direction_switch_requires_separate_stop_and_walk_confirmation(self):
        self.start()
        self.assertFalse(self.buddy.toggle()["active"])
        with self.assertRaises(InputError):
            self.start("highland", stop_id="demo-downtown-0")
        self.start("highland", walk_minutes=12)
        self.assertEqual(self.buddy.toggle()["walk_minutes"], 7)

    def test_new_stop_evicts_old_stop_cache(self):
        self.start()
        self.start(stop_id="demo-downtown-1")
        self.assertEqual(set(self.buddy.cached), {("downtown", "demo-downtown-1")})

    def test_end_and_expiry_forget_stop_data(self):
        self.start()
        self.now += 7201
        self.assertFalse(self.buddy.snapshot()["active"])
        self.assertEqual(self.buddy.cached, {})
        self.start()
        self.buddy.end()
        self.assertEqual(self.buddy.profiles, {})

    def test_reject_invalid_trip_inputs(self):
        for changes in ({"walk_confirmed": False}, {"walk_minutes": True}, {"walk_minutes": -1}, {"walk_minutes": 1.2}, {"buffer_minutes": float("nan")}, {"direction": []}):
            with self.subTest(changes=changes), self.assertRaises(InputError):
                self.start(**changes)

    def test_nearby_sorted_by_distance_and_no_phone_coordinates_retained(self):
        result = self.buddy.nearby({"direction": "downtown", "lat": 40.445, "lon": -79.95})
        self.assertEqual(result["stops"][0]["distance_m"], 0)
        self.assertNotIn("lat", result["stops"][0])
        self.assertEqual(self.buddy.profiles, {})
        self.assertEqual(self.buddy.nearby({"direction": "downtown", "lat": 0, "lon": 0})["stops"], [])

    def test_invalid_coordinates_and_no_guessed_walk(self):
        for value in (91, None, float("nan"), "40", True):
            with self.subTest(value=value), self.assertRaises(InputError):
                self.buddy.nearby({"direction": "downtown", "lat": value, "lon": -79.95})
        self.assertEqual(distance_m(40, -80, 40, -80), 0)


class PredictionTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 10, 1, 8, 0, tzinfo=ZoneInfo("America/New_York")).timestamp()
        self.row = {"rt": "71B", "stpid": "123", "rtdir": "INBOUND", "typ": "A", "dyn": 0, "prdtm": "20261001 08:12", "tmstmp": "20261001 08:00", "dly": False}

    def parse(self, rows):
        return normalize_predictions(rows, "123", "INBOUND", self.now)

    def test_route_stop_direction_cancelled_and_dropoff_filter(self):
        rows = [self.row, *[{**self.row, **change} for change in ({"rt": "71A"}, {"stpid": "999"}, {"rtdir": "OUTBOUND"}, {"dyn": 1}, {"dyn": 4}, {"typ": "S"}, {"prdtm": "oops"})]]
        self.assertEqual(len(self.parse(rows)), 1)
        self.assertEqual(self.parse(rows)[0]["arrival_at"] - self.now, 720)

    def test_delayed_and_source_age(self):
        result = self.parse([{**self.row, "tmstmp": "20261001 07:58", "dly": True}])[0]
        self.assertEqual(result["observed_at"], self.now - 120)
        self.assertTrue(result["delayed"])
        self.assertEqual(result["kind"], "live")

    def test_past_and_invalid_future_observations(self):
        self.assertEqual(self.parse([{**self.row, "prdtm": "20261001 07:50"}, {**self.row, "tmstmp": "20261001 08:10"}]), [])

    def test_v3_direction_ids_and_mapping_validation(self):
        with patch.dict(os.environ, {"PRT_API_KEY": "test", "PRT_DOWNTOWN_DIRECTION": "INBOUND", "PRT_HIGHLAND_DIRECTION": "OUTBOUND"}):
            provider = PRTProvider()
        responses = {"getroutes": {"routes": [{"rt": "71B"}]}, "getdirections": {"directions": [{"id": "INBOUND", "name": "Toward downtown"}, {"id": "OUTBOUND", "name": "Toward Highland Park"}]}, "getstops": {"stops": [{"stpid": "123", "stpnm": "Example", "lat": "40.44", "lon": "-79.95"}]}}
        with patch.object(provider, "request", side_effect=lambda method, **params: responses[method]):
            self.assertEqual(provider.stops("downtown")[0]["id"], "123")
            provider.mapping["highland"] = "INBOUND"
            with self.assertRaises(TransitError):
                provider.stops("downtown")

    def test_live_mode_requires_key(self):
        with patch.dict(os.environ, {}, clear=True), self.assertRaises(TransitError):
            PRTProvider()


class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = Server(("127.0.0.1", 0), Buddy(DemoProvider()), {"owner_token": "test-owner", "device_token": "test-device"})
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def request(self, path, data=None, role=None, extra=None):
        conn = http.client.HTTPConnection(*self.server.server_address, timeout=5)
        headers = {"Content-Type": "application/json"}
        if role:
            headers["Authorization"] = "Bearer test-" + role
        headers.update(extra or {})
        conn.request("GET" if data is None else "POST", path, json.dumps(data) if data is not None else None, headers)
        response = conn.getresponse()
        raw = response.read()
        result = json.loads(raw) if "application/json" in response.getheader("Content-Type", "") else raw
        status, response_headers = response.status, dict(response.getheaders())
        conn.close()
        return status, result, response_headers

    def test_auth_and_device_permissions(self):
        self.assertEqual(self.request("/api/state")[0], 401)
        self.assertEqual(self.request("/api/state", role="device")[0], 200)
        self.assertEqual(self.request("/api/nearby", {"direction": "downtown"}, "device")[0], 403)
        self.assertEqual(self.request("/api/toggle", {}, "device")[0], 200)

    def test_cross_origin_and_dns_rebinding_login_rejected(self):
        self.assertEqual(self.request("/api/login", {}, extra={"Origin": "https://evil.example"})[0], 403)
        self.assertEqual(self.request("/api/login", {}, extra={"Host": "evil.example"})[0], 401)
        self.assertEqual(self.request("/api/login", {"token": "☃"}, extra={"Host": "evil.example"})[0], 401)

    def test_owner_session_and_cookie_flags(self):
        status, _, headers = self.request("/api/login", {})
        self.assertEqual(status, 200)
        self.assertIn("HttpOnly", headers["Set-Cookie"])
        self.assertIn("SameSite=Strict", headers["Set-Cookie"])
        self.assertEqual(self.request("/api/state", extra={"Cookie": headers["Set-Cookie"].split(";")[0]})[0], 200)

    def test_trip_then_offline_then_empty_end_to_end(self):
        self.request("/api/demo", {"scenario": "soon"}, "owner")
        status, state, _ = self.request("/api/trip", {"direction": "downtown", "stop_id": "demo-downtown-0", "walk_minutes": 7, "buffer_minutes": 2, "walk_confirmed": True}, "owner")
        self.assertEqual(status, 200)
        self.assertEqual(state["mood"], "soon")
        self.assertEqual(self.request("/api/demo", {"scenario": "offline"}, "owner")[1]["status"], "stale")
        self.assertEqual(self.request("/api/demo", {"scenario": "empty"}, "owner")[1]["status"], "no_predictions")
        self.assertFalse(self.request("/api/end", {}, "owner")[1]["active"])

    def test_static_allowlist_and_security_headers(self):
        status, body, headers = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn(b"Bus Buddy", body)
        self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
        self.assertEqual(self.request("/.busbuddy/credentials.json")[0], 404)
        self.assertEqual(self.request("/../server/app.py")[0], 404)

    def test_malformed_direction_is_client_error(self):
        self.assertEqual(self.request("/api/nearby", {"direction": []}, "owner")[0], 400)


class CredentialTests(unittest.TestCase):
    def test_tokens_are_distinct_private_and_persistent(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "private" / "credentials.json"
            result = credentials(path)
            self.assertNotEqual(result["owner_token"], result["device_token"])
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            self.assertEqual(credentials(path), result)


if __name__ == "__main__":
    unittest.main()
