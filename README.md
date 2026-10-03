# Bus Buddy 🚌

A tiny pixel friend for the very familiar question: **“Do I have time, or should I put my shoes on?”**

Bus Buddy pairs an ESP32 and a little OLED screen with a browser companion. Pick a stop, set your walking time, and watch your buddy go from a relaxed smile to an enthusiastic “let’s go!” as your departure gets closer.

This is a just-for-fun electronics project: part useful gadget, part excuse to give a small screen a personality.

## Meet your buddy

- **A face with feelings.** Different expressions for plenty of time, almost time, time to leave, and an offline connection.
- **A countdown that includes the walk.** Add a little buffer so you can leave without the last-second scramble.
- **A companion in your browser.** Choose a stop, start a trip, and preview the tiny display.
- **A playground for every mood.** Try five sample situations, including missing arrivals and going offline.
- **A little hardware adventure.** Breadboard wires, an ESP32, and a 128 × 64 OLED bring the character off the screen.

## Take it for a spin

You can try the browser demo before plugging in any electronics. It uses fictional stops and sample arrivals, so no transit API key is needed.

With Python 3.10 or newer, run this from the repository folder:

```sh
python3 -m server.app --mode demo
```

Open **http://127.0.0.1:8765** in your browser. Choose a sample stop, confirm your walking time, and hit **Start demo trip**. Then try the scenario buttons and see how your buddy reacts.

Press **Control-C** in the terminal when you’re done. The demo’s yellow keychain enclosure is a visual concept; the physical prototype currently uses USB power.

## Bring the pixels to life

The hardware prototype uses an ESP32 development board and a four-pin I²C OLED. Start with the [wiring and screen-test guide](docs/hardware.md), then upload the standalone screen test to say hello to your buddy.

The display controller and address must be checked on the actual screen before configuring the full firmware. Hardware upload and physical operation are still waiting for their first test.

## What’s in the box?

| Folder | The fun bit |
|---|---|
| `web/` | The companion page, character moods, and OLED preview. |
| `server/` | The Python service, demo arrivals, and live-transit adapter. |
| `firmware/BusBuddy/` | The ESP32 sketch that puts your buddy on the OLED. |
| `firmware/OLEDTest/` | A first “hello” for the screen. |
| `firmware/I2CScanner/` | A helper for finding the display’s I²C address. |
| `tests/` | Checks that the countdown and service behave themselves. |
| `docs/` | Wiring, pairing, setup, and build notes. |

The countdown follows one simple idea:

```text
Time until leaving = predicted arrival − walking time − extra buffer
```

When data is missing or stale, the buddy shows an unavailable state. Live transit access still needs credentials and verification; the demo stays clearly labeled as a demo.

## Keep your buddy’s secrets

Pairing tokens live in `.busbuddy/`, and your personal firmware settings belong in `buddy_config.h`. Both are excluded from Git, along with local environment files and build artifacts. Keep Wi-Fi passwords and API keys out of committed files.

See [phone and service setup](docs/phone-and-service.md) for pairing and [live-data setup](docs/live-data.md) when you’re ready to connect real predictions.

## Give it a checkup

```sh
python3 -m unittest discover -s tests -v
```

All **22 service tests passed**, and the firmware compiled for the reference ESP32 target. See [verification notes](docs/verification.md) for what has been tested so far.

A small screen, a friendly face, and a reason to make something with your hands. 🚌
