# Weather Boy 🧥

A tiny screen that tells me what to wear, so I don't have to look at my phone while getting ready.

Tap the wire and it shows something like:

```text
Wear coat
Dry for 12 hours
Feels like 1 C
4 C now
```

If rain or snow is likely in the next 12 hours, it says **Umbrella!** or **Snow!** and when it's coming. After 15 seconds the screen goes blank again.

## What you need

- A classic ESP32 development board (mine is a 30-pin one with an ESP-WROOM-32 style chip)
- A 0.96-inch 128 × 64 I²C OLED with an SSD1306 controller
- A breadboard and 5 jumper wires
- A USB cable that carries data, not just power

## Wiring

**Unplug USB first.** Go by the labels printed on your boards, because pin positions vary.

| ESP32 | Goes to |
|---|---|
| 3V3 | Screen VCC |
| GND | Screen GND |
| D22 | Screen SCL |
| D21 | Screen SDA |
| D4 | Nothing. The loose end of this wire is the tap spot |

![ESP32 to OLED connections](docs/esp32-oled-wiring.png)

The diagram shows the four screen wires. The D4 tap wire is extra. Here's mine, all wired up:

![The finished Weather Boy on a breadboard, with the screen saying Wear coat](docs/weather-boy.jpg)

## Setup

1. In Arduino IDE, install the **esp32 by Espressif Systems** boards, plus the **Adafruit SSD1306** (with its dependencies) and **ArduinoJson 7** libraries.
2. In `firmware/WeatherBoy/`, copy `my_config.example.h` to `my_config.h`. Put your WiFi details, latitude, longitude and timezone in the copy.
3. Open `WeatherBoy.ino`, pick **ESP32 Dev Module** and your board's USB port, then upload.
4. Keep your hand off the tap wire until the screen says **Tap me**. It's learning what "not touched" looks like.

`my_config.h` is ignored by Git, so your WiFi password stays on your computer.

## Make it yours

- **Outfits:** change the temperatures in `outfit()`. They use the "feels like" temperature.
- **Umbrella warnings:** change `RAIN_PERCENT`.
- **Tap sensitivity:** change `0.6` in `setup()`. Use a higher number if it ignores taps, or a lower one if it goes off by itself.

## If something's wrong

- **Upload stuck on `Connecting....`:** check that the port isn't a Bluetooth one, then hold **BOOT** until writing starts.
- **No WiFi:** the ESP32 only uses 2.4GHz networks, and this code doesn't support networks that need a username.
- **Blank screen:** check the wiring, then run `firmware/I2CScanner/` to find the screen's address. This code expects `0x3C`.

Weather data comes from [Open-Meteo](https://open-meteo.com/), which doesn't need an API key for this.

This started out as Bus-Bro, a bus countdown. That version is still in the Git history.
