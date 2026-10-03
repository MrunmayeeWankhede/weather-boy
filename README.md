# Bus Buddy · Pittsburgh 71B

A USB-powered ESP32 keychain prototype with a phone companion page, a 128 × 64 character display, and departure reminders for **Downtown / Highland Park**.

**Start here:** the software runs in a clearly labeled demo with fictional stop IDs and example arrivals. No PRT key or electronics are needed to try it. Live access, the exact board/display, wiring, and physical operation still need verification. This is a single-person prototype, not a hosted public service.

## Run the playground

Requires Python 3.10 or newer. No Python packages or frontend build step are needed.

```sh
cd "/Users/mrunmayeewankhede/Documents/ChatGPT/ESP Keychain"
python3 -m server.app --mode demo
```

Open **http://127.0.0.1:8765** on this Mac. Choose a sample stop, check the walking time, tick the confirmation, and select **Start demo trip**. Try the five scenario buttons. The preview draws at the real OLED resolution, scaled up on the page. The pictured yellow enclosure is a visual concept, not a dimensioned printable model.

The server stays running until Control-C. Other browsers share the same active trip. Restarting clears trip data; it preserves the private pairing tokens.

## What is included

- `web/`: responsive companion page, one-shot location request, direction and stop selection, walking-time confirmation, OLED preview, countdown, and offline/no-prediction states.
- `server/`: standard-library Python HTTP service, PRT BusTime v3 adapter, a separate demo provider, authenticated phone/device access, and memory-only trip state.
- `firmware/BusBuddy/`: ESP32 Arduino sketch supporting configurable SSD1306 or SH1106 OLEDs and an optional button. SDA/SCL are set to 21/22 for your reported board family; display controller/address remain unset and peripherals stay disabled until confirmed.
- `firmware/OLEDTest/`: standalone USB screen diagnostic for the reported ESP-WROOM-32, using SDA 21 / SCL 22. No Wi-Fi or credentials required.
- `firmware/I2CScanner/`: address scanner using the same pins. An address does not prove a controller model.
- `tests/`: arrival filtering, freshness, direction profiles, privacy, validation, and HTTP authentication tests.
- `docs/`: hardware, live-data, phone networking, and protocol notes.

## How the trip works

`time until leaving = next predicted arrival − walking time − buffer`

Each direction has its own confirmed stop and walking time. Switching to an unconfigured direction asks you to set it up on the phone. Starting another trip in the same direction replaces its previous stop. Both profiles expire after two hours. **End trip** forgets both immediately.

The phone and keychain poll the service every 15 seconds while in use. PRT predictions are fetched at most once per 30 seconds per active direction/stop; route and stop metadata are cached for an hour. Hidden phone tabs stop polling. After any upstream error or 90 seconds without a fresh source timestamp, departure advice is suppressed. The demo never becomes live automatically, and a live error never substitutes demo arrivals.

There is currently **no static schedule fallback**, background iPhone tracking, Transit app integration, vibration, battery runtime estimate, or finalized enclosure.

## Next hardware step

For the carrier PCB, open the [complete beginner KiCad tutorial](docs/kicad-beginner-tutorial.html), also available as [Markdown](docs/kicad-beginner-tutorial.md). It covers the component list, measured socket layout, power/gauge connections, schematic, routing, manufacturing, and assembly. It is a tutorial for a proposed design, not a fabrication-verified board.

Your reported ESP-WROOM-32 / ESP-32S board supports the selected GPIO21/22 wiring. Follow [the hardware guide](docs/hardware.md) to connect the ELEGOO OLED at 3.3 V and run the standalone screen test. The OLED controller/address and the clone's physical pin arrangement remain to be checked. No matching ESP32 USB serial port was present during software preparation; no firmware has been uploaded.

For phone/device pairing and local networking, read [phone and service setup](docs/phone-and-service.md). For later PRT access, read [live-data setup](docs/live-data.md).

## Test

```sh
python3 -m unittest discover -s tests -v
```

The HTTP tests bind an ephemeral localhost port. Sandboxed environments may need permission for local networking. No tests call PRT or send a real location.

Initial verification: **22 tests passed**, desktop and phone-size browser flows checked, and firmware compiled successfully for the reference ESP32 target. See [verification details and limits](docs/verification.md). Actual device operation and live PRT access remain untested.

## Privacy and credentials

The server generates separate owner and device tokens in `.busbuddy/credentials.json`, with file mode `0600`; the directory and firmware `buddy_config.h` are Git-ignored. Only the owner may configure a stop or submit location. The device may read the display state and toggle direction. No credentials are embedded in the website or query string.

Raw phone coordinates exist only for the nearby-stop request and are not saved. Current stop selections and predictions stay in memory. Old selections are evicted when replaced or expired on the next state request. Request logging is disabled. Production hosting/proxy access logs are outside this local app’s control; configure them appropriately if you deploy later.

Loopback browsers can establish a session without entering a token. This deliberately trusts software running on your Mac. Remote browsers must supply the owner token. The service defaults to loopback binding, rejects cross-origin writes, sets HttpOnly/SameSite cookies, and serves only the four allowlisted web assets. Use HTTPS and the deployment guidance before accessing it across networks.
