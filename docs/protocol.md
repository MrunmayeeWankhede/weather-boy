# Prototype protocol

All JSON responses use `Cache-Control: no-store`. All POST requests require `Content-Type: application/json`; browser Origin must be local or the configured public HTTPS origin. No cross-origin access is enabled.

| Method / path | Access | Purpose |
|---|---|---|
| GET `/api/info` | Public | Mode and whether this browser is paired |
| POST `/api/login` | Loopback, or owner token in JSON | Create HttpOnly session; five attempts/minute per peer |
| GET `/api/state` | Owner or device | Active trip, freshness, arrivals, leave time, device heartbeat |
| GET `/api/catalog` | Owner | Discovered PRT direction IDs/names |
| POST `/api/nearby` | Owner | Direction plus optional `lat`, `lon`; ephemeral location ranking |
| POST `/api/trip` | Owner | `direction`, `stop_id`, integer `walk_minutes`, integer `buffer_minutes`, `walk_confirmed: true` |
| POST `/api/toggle` | Owner or device | Switch active direction; never infer the opposite boarding stop |
| POST `/api/end` | Owner | Forget both direction profiles and predictions |
| POST `/api/demo` | Owner, demo mode only | `scenario`: `relaxed`, `soon`, `leave`, `offline`, `empty` |

Owner requests use a session cookie or `Authorization: Bearer <owner_token>`. Firmware uses `Authorization: Bearer <device_token>`. Tokens never go in URL parameters.

`/api/state` includes Unix timestamps (`server_time`, `expires_at`, `arrival_at`, `observed_at`) plus `in_seconds` and `age_seconds`. Firmware uses monotonic elapsed time since receipt, so arrival countdowns do not require a synchronized clock; TLS still requires correct time. The UI uses monotonic elapsed time relative to the server snapshot as well.

`mode` is `demo` or `live`. `status` is `idle`, `ok`, `stale`, or `no_predictions`. `leave_in_seconds` is null without current predictions; a negative value means the planned departure time has passed. Never turn a null value into zero/“leave now.” Clients suppress advice on transport failure or when the source age exceeds 90 seconds. Each client also stops displaying an active trip at its expiry.
