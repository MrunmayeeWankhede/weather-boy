# Verification — October 1, 2026

Update, October 3, 2026: the full Python suite was rerun before the first Git commit, and **all 22 tests passed**. A photo confirmed the ESP32 development board's Micro-USB Type-B connector. The user reports assembling the wiring; upload and physical screen testing remain pending a suitable data cable.

Bus-Bro rename verification, October 3, 2026: all 22 service tests passed again, the full firmware and OLED test compiled successfully, and the browser demo's renamed controls and trip flow worked without console errors. The demo screenshot and architecture diagram were regenerated. Local pairing tokens were preserved under `.bus-bro/`; that directory and personal `bro_config.h` files remain excluded from Git. No hardware upload was performed.

- **22 Python tests passed**: countdown arithmetic, caching, stale source timestamps, error suppression, empty predictions, direction-specific stops and walks, expiry, replacement/forgetting, coordinate validation, route/stop/direction filters, canceled/drop-off-only predictions, v3 direction IDs, authentication, device restrictions, same-origin checks, private token permissions, and static-file allowlisting.
- **Browser demo verified**: starting trips in both directions, all five scenarios, displayed stop/destination, unavailable-arrival wording, and offline suppression. Tested at 1280 px desktop width and 393 px iPhone-sized width; no horizontal overflow at 393 px. Browser console had no warning/error messages in the final check. This was desktop browser emulation, not testing on a physical iPhone.
- **ESP32 reference compile passed**: PlatformIO 6.1.18, Espressif32 6.10.0, `esp32dev`, Arduino ESP32 2.0.17, U8g2 2.36.5, ArduinoJson 7.3.1. The default configuration keeps peripherals disabled. Compiled usage: 38,020 bytes RAM and 619,945 bytes flash. These numbers are not power/runtime measurements.
- **No upload or physical hardware test**: the exact ESP32/OLED model, wiring, display address and controls still need confirmation. No live PRT request was authenticated because no API key was provided. No HTTPS hosting or phone hotspot setup was performed.

The Mac’s Anaconda Python 3.13 crashed while importing the SCons interactive readline module. The successful reference compile used the bundled Python 3.12 runtime with the isolated, project-local PlatformIO packages. No system Python packages were changed.

To reproduce with a working PlatformIO installation, run `pio run -d firmware`. Use `python3 -m unittest discover -s tests -v` for service tests. The local `.tools` directory contains downloaded build tooling and is excluded from Git.

## Hardware information update

The user subsequently identified a classic ESP-WROOM-32 / ESP-32S development board and an ELEGOO 0.96-inch I²C 128 × 64 OLED rated for 3–5 V. SDA/SCL defaults are now GPIO21/22; OLED controller and address remain unset until tested. The full firmware was recompiled successfully after this change.

The new standalone `OLEDTest` also compiled successfully for `esp32dev` (23,240 bytes RAM, 296,941 bytes flash). It scans for one OLED candidate at 0x3C/0x3D and requires a Serial Monitor choice before testing SSD1306 or SH1106 display compatibility. No USB ESP32 port was present, so no upload or physical display result is claimed.
