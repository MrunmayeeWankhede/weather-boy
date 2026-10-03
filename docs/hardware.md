# USB breadboard prototype

## Your reported parts

- **Board:** ESP-WROOM-32 / ESP-32S development board, classic dual-core ESP32 with Wi-Fi and Bluetooth. Use the generic **ESP32 Dev Module** Arduino target initially. The marketplace title does not identify the clone's exact header layout, USB bridge, or flash capacity.
- **Display:** ELEGOO 0.96-inch IIC/I²C OLED, 128 × 64, 3–5 V module supply. The description does not explicitly identify its controller or I²C address. The screen test below checks address and driver compatibility.

The October 3 photo confirms a **Micro-USB Type-B** programming socket between the ESP32's EN and BOOT buttons. Use a data-capable Micro-USB cable with a connector or adapter matching your Mac. The user has assembled the wiring; the OLED address, working controller driver, and physical operation still need testing.

Use one board and one display. If both already have header pins soldered on, jumper wires/breadboard are enough for this stage. Follow the actual printed signal names; pin positions differ between modules.

![Four separate ESP32-to-OLED connections through breadboard terminal strips](esp32-oled-wiring.png)

This image is a connection schematic, not an exact physical pinout. The breadboard fragment is rotated so each a–e group runs vertically; follow its printed letters and numbers on your actual breadboard. Each OLED pin and its matching jumper must share one five-hole group, with the four signals in separate groups. Numbered strips 10–13 are examples, not required positions. The OLED can plug directly into those groups; the lower colored lines represent its four connections, not a requirement for extra jumper wires.

| OLED signal | ESP32 label / connection |
|---|---|
| GND | ESP32 ground |
| VCC | **3V3** (3.3 V is within the stated 3–5 V module range) |
| SDA | **GPIO21**, often labeled `21`, `IO21`, or `D21` |
| SCL | **GPIO22**, often labeled `22`, `IO22`, or `D22` |

GPIO21/22 are the [generic ESP32 I²C defaults in Espressif's documentation](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/i2c.html). These are GPIO numbers, **not header-pin positions**. Do not infer the OLED's pin order from another module's photo. Disconnect USB before changing wires. Power the ESP32 through USB and the OLED through the ESP32's **3V3**, so this test uses 3.3 V I²C levels. Secure/enclose connections before carrying the assembly with keys.

## First: make the screen say hello

This test needs no Wi-Fi, API key or server.

1. With USB disconnected, make the four connections above. Then plug the ESP32 into the Mac with a data-capable USB cable.
2. In Arduino IDE, install the **esp32 by Espressif Systems** board package, select **ESP32 Dev Module**, and select the newly appearing USB serial port. No matching ESP32 port was connected during software preparation.
3. Install **U8g2 by oliver** in Library Manager and open `firmware/OLEDTest/OLEDTest.ino`.
4. Upload. Open Serial Monitor at **115200 baud**. Send **r** to repeat the address scan if the initial output was missed.
5. If it finds one candidate at `0x3C` or `0x3D`, send **1** to try SSD1306. Look for “HELLO, BUS BUDDY!”, a complete rectangular border and a blinking face. If the screen is blank/offset despite an I²C response, send **2** to try SH1106. Both are compatibility tests; the scan cannot identify the controller.
6. Record which choice produces a correct image and the address printed in Serial Monitor. Use those values in the full firmware configuration.

If the scan finds no device, unplug USB and check labels, connections and headers before retrying. If no USB serial port appears, check the data cable and identify the board's USB bridge before installing a driver. If an upload stays at “Connecting…”, hold the board's **BOOT** button while connecting and release when writing begins. Do not alter wiring while powered.

Optional command-line compile: change into `firmware`, then run `pio run -c platformio.oled-test.ini`. This compiles only; uploading is a separate step.

## Address scan and firmware setup

1. Complete the standalone screen test above first.
2. The optional `firmware/I2CScanner/I2CScanner.ino` is also preconfigured for SDA 21 / SCL 22 and prints seven-bit addresses at 115200 baud. It does not identify a controller.
3. Install **U8g2** and **ArduinoJson 7** from Library Manager. The reference PlatformIO build pins U8g2 2.36.5 and ArduinoJson 7.3.1.
4. Copy `firmware/BusBuddy/config.example.h` to `buddy_config.h` in the same directory. Enter verified controller (`1` SSD1306, `2` SH1106), pins, seven-bit address, Wi-Fi, service URL and the **device** token. Set `HARDWARE_CONFIRMED` only after checking the hardware.
5. Open `BusBuddy.ino`, compile for the actual board, then upload over USB. Keep the service running. Start a demo trip on the companion page.
6. Verify both direction labels, the selected stop, countdown, all demo moods, and connection loss. Remove network access and confirm no stale “leave now” advice remains. Verify reconnection.

`firmware/platformio.ini` uses the generic classic ESP32 development-board target matching the reported module family. Verify the actual board's flash and upload settings before uploading. Building or uploading requires the relevant compiler, board support and libraries.
## Optional button

Leave `BUTTON_PIN = -1` unless a button and a suitable GPIO are confirmed. Connect the configured button between that GPIO and ground; firmware uses the internal pull-up. Avoid reserved, input-only without pull-up, boot-strapping, flash, PSRAM or USB pins as applicable to your exact board.

- Tap: request the latest display state.
- Hold for one second: switch Downtown ↔ Highland Park.
- Prepare and confirm each direction’s stop/walk on the phone first. An unconfigured direction shows “Start on your phone.”

The OLED alternates the character/countdown page and stop/arrival page every five seconds. Demo is visibly labeled. Offline estimates suppress actionable countdowns. Long stop names are shortened; the phone retains the full name.

## Later portable build

Battery, charging, wiring retention, thermal behavior, enclosure dimensions and weather protection are unverified. Measure the completed board’s USB power use before choosing power hardware. Use a protected battery and compatible charging/power circuit, with insulated secure connections; do not connect a loose lithium cell directly. No battery or motor output is implemented in this prototype.

Display reference: [U8g2 API and controller setup](https://github.com/olikraus/u8g2/wiki/u8g2reference). JSON reference: [ArduinoJson 7](https://arduinojson.org/v7/api/json/deserializejson/).
