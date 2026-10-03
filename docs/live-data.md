# Later: enable PRT arrivals

Demo mode is the tested starting point. No API key was provided, so authenticated live calls, actual current route/direction identifiers and stop matching have **not** been verified against PRT.

PRT’s [developer resources](https://www.rideprt.org/business-center/developer-resources/) direct developers to request API access through TrueTime. See [TrueTime](https://truetime.rideprt.org/bustime/home.jsp) and the [PRT-hosted BusTime v3 guide](https://realtime.portauthority.org/bustime/apidoc/docs/DeveloperAPIGuide3_0.pdf). The PRT PDF could not be fully fetched during implementation; the adapter’s v3 response structure was checked against the [BusTime guide hosted by Fairfax County](https://www.fairfaxcounty.gov/bustime/apidoc/docs/DeveloperAPIGuide3_0.pdf). Confirm your approved PRT endpoint, feed and allowance before use.

Configure the following environment variables on the **server**, never in the website or ESP32:

| Variable | Meaning |
|---|---|
| `PRT_API_KEY` | Your approved developer key |
| `PRT_API_BASE` | Defaults to `https://truetime.rideprt.org/bustime/api/v3`; confirm with PRT |
| `PRT_DATA_FEED` | Exact feed name if the approved instance requires it |
| `PRT_DOWNTOWN_DIRECTION` | Exact direction **ID** verified to serve Downtown |
| `PRT_HIGHLAND_DIRECTION` | Exact direction **ID** verified to serve Highland Park |

The app does not load `.env` automatically. Set variables in your shell or service manager without committing them. After setting the key and feed, run `python3 -m server.app --mode live`. Pair the local browser, then open `/api/catalog` in the same browser to see direction IDs and names returned by `getdirections`. Missing mappings will stop stop-selection with an explanation. Check each direction’s destination against PRT before setting the two direction variables, then restart.

The adapter validates that route `71B` exists, uses `getstops` separately for each configured direction, and calls `getpredictions` with the route and selected stop. Predictions are filtered again by route, stop and direction; canceled and drop-off-only events are excluded. PRT local timestamps are interpreted in `America/New_York`. `dyn` describes service changes, not prediction freshness. Source timestamps are retained rather than rewritten as the time a response was fetched.

Only real-time API predictions are consumed. There is no static schedule fallback. Missing predictions are displayed as “Service may still be running.” PRT estimates can differ from the Transit app, and the accessory does not access Transit’s saved routes or location.

Request behavior: prediction requests are cached for 30 seconds per selected stop/direction, metadata for one hour, and trips expire after two hours. A single continuously viewed direction can make about 120 prediction requests/hour. Verify this fits your account’s actual allowance; no claim about PRT’s current request limit is made. Errors back off to the next 30-second refresh, keep the original age, and suppress departure guidance.

Before using live data for a commute, verify a known boarding stop in **both** directions against TrueTime, including day boundaries, stale/error states, no predictions, and reconnect behavior. Browser location ranking is limited to stops within 2 km and never estimates walking time from straight-line distance.
