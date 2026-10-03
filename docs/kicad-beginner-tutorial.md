# Your first Bus Buddy PCB

## 1. What you are going to build

You will design a **carrier PCB**: a board that holds your existing ESP32 development board and OLED, and replaces most of the breadboard wiring with copper connections. You will solder ordinary through-hole connectors to it. The small ESP32 chips, charger chips, and display electronics are already soldered to their premade boards.

This tutorial uses **KiCad 10**, the current stable major version checked on October 1, 2026. KiCad 9 has a very similar workflow. Allow several sessions: measuring and breadboarding; drawing the schematic; laying out and checking the PCB; then assembly after manufacturing.

The finished system uses these four boards:

1. Your ESP-WROOM-32 / ESP-32S **development board**.
2. Your ELEGOO 0.96-inch, 128 × 64, four-pin I²C OLED.
3. An **Adafruit PowerBoost 1000C, product 2465**, which charges the battery and produces approximately 5.2 V for the development board.
4. An **Adafruit MAX17048 breakout, product 5580**, which reports battery voltage and estimated charge percentage to the ESP32.

The ESP32 and OLED plug into sockets. The two power-related boards mount on insulating standoffs and connect through short wire harnesses. All components sit on the top side of the carrier. This keeps the electrical design small and makes the mechanical fit easier to check.

This first version is a **small handheld prototype**. The full-size ESP32 board and chosen battery determine its size. Miniaturizing it into a compact keychain is a later revision.

**What is verified here:** the architecture and connection plan have been checked against the module documentation. This is an instructional design, not a manufactured or physically tested PCB. Your marketplace title does not establish the ESP32 header arrangement or OLED pin order; Step 5 shows exactly how to record them.

![Power and communication plan](pcb-tutorial-architecture.png)

## 2. The seven KiCad words you need

| Word | Meaning in this project |
|---|---|
| Schematic | The connection plan: which pin connects to which other pin. Its positions do not determine physical board positions. |
| Symbol | A drawing in the schematic. We use simple connector symbols to represent sockets and cables. |
| Footprint | The actual copper pads and holes on the PCB for a connector or component. |
| Net | A set of electrically connected points. For example, every point named `GND` belongs to the ground net. |
| Track / trace | A copper line that physically connects pads. |
| Via | A plated hole that moves a connection between the top and bottom copper layers. |
| Gerbers and drill files | Manufacturing files describing the copper, lettering, board outline, and holes. |

Your workflow will be: **parts → measurements → schematic → footprints → placement → tracks → checks → manufacturing files → soldering → testing**.

## 3. Get these components, and understand why

### Electronic modules and battery

| Quantity | Part | Why you need it |
|---|---|---|
| 1 | Your existing ESP32 development board | Runs Bus Buddy and Wi-Fi. Already includes its regulator, programming connector, and support circuitry. |
| 1 | Your existing ELEGOO I²C OLED | Displays the bus information. It needs power, ground, clock, and data. |
| 1 | [Adafruit PowerBoost 1000C — 2465](https://www.adafruit.com/product/2465) | Combines a single-cell lithium charger, power sharing, and a boost converter on one premade board. |
| 1 | [Adafruit MAX17048 breakout — 5580](https://www.adafruit.com/product/5580) | Gives the ESP32 battery voltage and an estimated percentage over I²C. A charger LED alone cannot do this. |
| 1 | [Adafruit protected 3.7 V, 2000 mAh battery — 2011](https://www.adafruit.com/product/2011) | Provides portable power and includes protection circuitry. Its published charge limit accommodates the PowerBoost's 1 A charging rate. |
| 1 | Good-quality 5 V USB supply rated at least 2 A, plus a suitable Micro-USB cable | Powers the PowerBoost while charging and operating the project. |
| 1 | Data-capable USB cable matching your ESP32 board | Programs the ESP32. This goes to a different USB connector from the charging cable. |

The selected battery is nominally 3.7 V and reaches 4.2 V when full. Adafruit specifies charging at no more than 2 A, with 500 mA preferred; this design uses the PowerBoost's fixed maximum of 1 A. **Do not substitute a tiny keychain battery without checking its permitted charge current.** The pack is approximately 60 × 36 × 7 mm, so include it when planning the enclosure. [Battery specifications](https://www.adafruit.com/product/2011)

PowerBoost stock indications were inconsistent across cached pages during preparation. Check availability before buying the rest around it. The wiring below is specifically for the **1000C**, not a similarly named charger or boost-only board.

### Connectors and assembly hardware

| Quantity | Part to buy | Where it goes / why |
|---|---|---|
| 2 | Single-row **2.54 mm female socket strips**, each with the same number of positions as one ESP32 row | J1 and J2 hold the ESP32. Common boards have 15 or 19 pins per row; count yours. Buy the correct length or a socket explicitly designed to be cut. |
| 1 | 1 × 4 female socket, 2.54 mm pitch | J3 holds the OLED's four male pins. Verify the OLED actually has 2.54 mm pitch. |
| 1 | 1 × 4 straight male header, 2.54 mm pitch | J4 accepts the PowerBoost cable. |
| 1 | 1 × 5 straight male header, 2.54 mm pitch | J5 accepts the battery-gauge cable. |
| 2 | 1 × 2 straight male headers, 2.54 mm pitch | J6 connects the on/off switch; JP1 is the removable external-power link. |
| 1 | 2.54 mm two-pin jumper shunt, rated at least 1 A, preferably 2 A | Bridges JP1 during battery operation. Removes the boost supply from the ESP32 for programming. |
| 1 each | 4-position, 5-position, and 2-position female cable housings with compatible precrimped leads | Make three short harnesses without needing a crimping tool. The 4-position harness power contacts must support at least 1 A. |
| 1 | Small SPST on/off switch with solder lugs, or SPDT slide switch used as SPST | Controls the PowerBoost's enable input through J6. It switches a control signal rather than battery current. |
| As needed | Insulated stranded wire: approximately 22 AWG for 5 V/GND power; 26 AWG for signals | Connects the modules to the harnesses. Choose contacts that accept the selected wire gauge. Keep harnesses short, ideally under 10 cm. |
| As needed | Nylon standoffs, nuts, and screws matching the actual module holes | Supports the power boards and OLED without shorting their undersides. Use the largest hole-compatible size, often M2 or M2.5. Measure first. |
| 4 | M2 nylon mounting sets for the carrier | Holds the carrier in an enclosure; use 2.2 mm carrier holes. |
| 1 | Insulating battery support and a nonconductive enclosure | Keeps the battery away from solder points, screws, and keys. Do not let the pouch rest directly on exposed solder joints. |
| 1 order | Two-layer bare PCB, designed below | Provides the permanent connections and mechanical support. |

If a module has unsoldered headers, you also need suitable male header pins or direct soldered leads. The premade boards do **not** eliminate soldering: you still solder the carrier connectors and the two module harnesses.

### Tools

A computer with KiCad, a ruler or preferably digital calipers, a multimeter, a soldering iron with a fine tip, solder, flux, side cutters, tweezers, heat-shrink tubing, and a printer for a 100% scale paper fit check. A breadboard and jumper wires are useful for proving the circuit before ordering.

**No extra bare charger IC, crystal, USB socket, voltage regulator, or charging resistors go on this carrier.** Those functions already live on the modules. Start without extra I²C pull-ups: the gauge breakout includes them, and the OLED may include another pair. Power both logic interfaces at 3.3 V.

## 4. Understand the power connections before drawing

There are three different positive-voltage systems:

| Net name | Comes from | Connects to |
|---|---|---|
| `VBAT_SENSE` | PowerBoost `BAT`, connected to the protected battery pack | MAX17048 `Bat` only; this carrier trace measures battery voltage. |
| `BOOST_5V` | PowerBoost `5V` output, approximately 5.2 V | JP1 pin 1. |
| `ESP_5V` | JP1 pin 2 when the shunt is installed | The ESP32 development board's verified external 5 V input. |
| `+3V3` | ESP32 development board's regulated `3V3` pin | OLED VCC and gauge VIN. |

All grounds connect together. **Never connect the boosted 5 V or battery voltage to the ESP32's 3V3 pin.** A pin labeled `VIN` is not automatically interchangeable with a documented 5 V input; check the exact board's documentation and allowable input voltage first.

The battery plugs directly into the PowerBoost's battery JST socket. Battery charging and high-current battery wiring stay on that premade module. The carrier's `VBAT_SENSE` wire only supplies the small gauge circuit. Leave both JST battery sockets on the gauge empty in this wiring arrangement.

The PowerBoost `USB` pin is its charging input; `VS` is an intermediate power rail. **Neither is the `5V` output used here.** Leave `USB`, `VS`, and `LBO` breakout pins unconnected. [PowerBoost pin definitions](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost/pinouts)

### Two USB ports, two jobs

| What you are doing | JP1 shunt | ESP32 USB | PowerBoost charging USB |
|---|---|---|---|
| Programming / USB debugging | **Removed** | Connected to computer | Leave unplugged for the initial tests |
| Running on battery | Installed | Unplugged | Unplugged |
| Running while charging | Installed | Unplugged | Connected to 5 V supply |
| Charging with the display off | Installed; switch OFF | Unplugged | Connected to 5 V supply |

**Remove JP1 before inserting an ESP32 USB cable.** Turning the power switch off is not a substitute for removing the jumper: the jumper physically separates the boost output from the ESP32 power rail. This avoids relying on unknown USB isolation circuitry in your development-board clone.

The on/off switch connects PowerBoost `EN` to ground to turn the boost output **off**. Opening that connection turns it **on**. The battery can still charge while the boost output is off. The gauge remains battery-connected and draws some power; unplug the battery for long-term storage. [PowerBoost operating details](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost/overview)

## 5. Measure your boards: the step that prevents an unusable PCB

Disconnect all USB cables and batteries first.

### Record the ESP32 footprint

![Measure socket centers and number both rows from the antenna end](pcb-tutorial-sockets.png)

1. Put the ESP32 component-side up, with its printed Wi-Fi antenna at the top and USB connector at the bottom. Photograph this orientation for your own reference.
2. Count the pins in the left row. Call the number **N**. Count the right row too.
3. Measure the distance between adjacent pin centers. Call this **P**; expect 2.54 mm, but verify.
4. Measure **center-to-center** between the two header rows. Call this **S**. Do not measure the outer plastic edges.
5. Measure the board width, total length, USB overhang, and antenna area. Record how far the first header pin is from each board edge.
6. Read the signal printed beside **every pin**. In this top view, define left socket J1 pin 1 as the topmost pin, counting downward. Define right socket J2 pin 1 as the topmost pin, also counting downward.
7. Fill the worksheet below. A physical header position such as `J2.7` is different from a GPIO number such as `GPIO21`.

| Measurement | Your value |
|---|---|
| Pins per row N | ____ |
| Pin pitch P | ____ mm |
| Row spacing S, center-to-center | ____ mm |
| ESP32 board width × length | ____ × ____ mm |
| Socket height needed to clear underside components | ____ mm |
| Header position labeled 3V3 | J__.____ |
| Header position labeled GND | J__.____; additional GND positions: ____ |
| Header position labeled GPIO21 / IO21 / 21 | J__.____ |
| Header position labeled GPIO22 / IO22 / 22 | J__.____ |
| Verified external 5 V input header position | J__.____ |
| Board source documenting that input's allowed voltage | ____ |

On paper, make two columns listing positions 1 through N. Write each printed ESP32 signal next to its position. Keep this beside your computer while drawing. The PCB will use the positions you recorded, not a generic online ESP32 photo.

### Record the OLED and mounting holes

1. Look at the actual OLED header labels. Record its four signals in the order that will correspond to socket pads 1–4 when installed.
2. Record whether its pins emerge downward, upward, or sideways. This affects how it sits on the carrier.
3. Measure its header pitch, board outline, and mounting-hole centers.
4. Place the charger and gauge on paper and record their mounting-hole centers and USB/cable clearance. You can also use the manufacturer's dimensioned drawings linked at the end.

**Checkpoint:** you know N, P, S, all five required ESP32 connections, the OLED's actual pin order, and the mounting-hole locations. You can practice KiCad with example dimensions, but replace every example before ordering.

## 6. Prove the electronics on the breadboard

First connect just the OLED: GND → GND, VCC → 3V3, SDA → GPIO21, SCL → GPIO22. Power the ESP32 by USB and follow the existing [screen-test guide](hardware.md). Confirm that it displays a complete image, and record its I²C address and working driver.

Then assemble and test the power/gauge connections from Step 9 using temporary wiring. Keep the external boost output disconnected whenever ESP32 USB is attached. Start by measuring the boost output before connecting it to the ESP32.

Both I²C devices share GPIO21 and GPIO22. The MAX17048 uses address **0x36**; the OLED is commonly **0x3C or 0x3D**, to be verified by scanning. This gives each device a separate address on the same pair of wires. The gauge needs a battery connected to respond. [Gauge pinout](https://learn.adafruit.com/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor/pinouts), [ESP32 I²C documentation](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/i2c.html)

## 7. Install KiCad and create the project

1. Download the stable version from [kicad.org/download](https://www.kicad.org/download/), choosing macOS for this computer. Follow its Mac installation instructions, including the symbol and footprint libraries.
2. Open KiCad. At first-run setup choose fresh settings and **Start with the built-in KiCad libraries**.
3. In the Project Manager, choose **File → New Project**. In KiCad 10 choose the Default template if prompted.
4. Name it `BusBuddyCarrier`. Keep **Create a new folder for the project** enabled.
5. Save it inside this project's folder, for example in a new `hardware` directory.
6. You should see `BusBuddyCarrier.kicad_pro`, `.kicad_sch`, and `.kicad_pcb`. Keep them together.
7. Double-click `.kicad_sch` to open the Schematic Editor.

Navigation: scroll to zoom; use the mouse's middle button to pan. On a trackpad, adjust **KiCad → Preferences → Mouse and Touchpad** if needed. Most editing shortcuts act on the item under your pointer. Press **Esc twice** to leave a drawing tool.

Useful keys: **A** add symbol, **E** properties, **M** move, **G** drag while preserving wires, **R** rotate, **W** wire, **L** net label, **Q** no-connect mark. Use **Help → List Hotkeys** if your installation differs. [KiCad first-project reference](https://docs.kicad.org/10.0/en/getting_started_in_kicad/getting_started_in_kicad.html)

## 8. Place the schematic symbols

We represent each physical socket or cable connector with a generic connector symbol. You do not need a custom ESP32 symbol for this carrier.

1. Press **A**, search for `Conn_01x15`, and choose **Connector_Generic:Conn_01x15** if your board has 15 pins per row. Use `Conn_01x19` for 19 pins, or the count you measured.
2. Place it on the left. Hover over it and press **E**. Set Reference to `J1`, Value to `ESP32_LEFT_SOCKET`.
3. Place another matching connector beside it. Set `J2`, `ESP32_RIGHT_SOCKET`.
4. Add the remaining symbols from this table, using **A** each time. Set their references explicitly with **E** so they agree with the tutorial.

| Reference | Library symbol | Value |
|---|---|---|
| J3 | `Connector_Generic:Conn_01x04` | `OLED_SOCKET` |
| J4 | `Connector_Generic:Conn_01x04` | `POWERBOOST_CABLE` |
| J5 | `Connector_Generic:Conn_01x05` | `MAX17048_CABLE` |
| J6 | `Connector_Generic:Conn_01x02` | `POWER_SWITCH_CABLE` |
| JP1 | `Connector_Generic:Conn_01x02` | `REMOVE_FOR_ESP_USB` |
| H1–H4 | `Mechanical:MountingHole` | `M2_CARRIER_MOUNT` |

JP1 uses a connector symbol because its physical part is a two-pin header plus removable shunt. There is no permanent wire between JP1's pins in the schematic; the shunt is a removable physical connection.

Arrange the page into three readable groups: ESP32 in the center, display/gauge on the right, power and switch on the left. Use the text tool to write **BATTERY → POWERBOOST JST** and **REMOVE JP1 BEFORE ESP32 USB** near the power group. Put the full part numbers in these notes so a later reader knows what each cable connects to.

The mounting-hole symbols have no electrical pins. Add further `Mechanical:MountingHole` symbols for each module support hole you actually intend to use; number them H5 upward. The module bodies themselves do not need electrically connected footprints because they attach through cables and mechanical supports.

## 9. Connect every pin using these tables

### How to make one connection with a net label

1. Hover on the end of J4 pin 1 and press **W**.
2. Draw a short horizontal wire outward; double-click to end it, then press Esc.
3. Press **L**, enter `BOOST_5V`, and place the label's anchor exactly on the wire.
4. Repeat at JP1 pin 1 using the same label.
5. Those points are now electrically connected, even without a long line joining them across the page.

Repeat this for the signal labels below. Use ordinary power symbols for `GND` and `+3V3`: press **P**, select the appropriate symbol, and connect its anchor to a short pin wire. Place positive-power symbols upward and ground symbols downward. Do not use the same label on opposite sides of JP1.

### J4: cable to PowerBoost

These are **your carrier connector numbers**, not the PowerBoost's native header positions. Solder each cable lead to the PowerBoost pad with the stated name.

| J4 pin | Net | Cable goes to PowerBoost pad |
|---|---|---|
| 1 | `BOOST_5V` | `5V` |
| 2 | `GND` | `GND` |
| 3 | `BOOST_EN` | `EN` |
| 4 | `VBAT_SENSE` | `BAT` |

### JP1: power isolation jumper

| JP1 pin | Net |
|---|---|
| 1 | `BOOST_5V` |
| 2 | `ESP_5V` |

Installing the shunt joins these two nets in the assembled hardware. Removing it isolates them.

### J6: switch cable

| J6 pin | Net |
|---|---|
| 1 | `BOOST_EN` |
| 2 | `GND` |

Connect these two wires across an SPST switch. For SPDT, use the center terminal and one outer terminal; insulate the unused terminal. Identify the actual common terminal with the multimeter. **Continuity between the two used terminals means OFF**; open circuit means ON. Label the switch after testing.

### J5: cable to MAX17048

| J5 pin | Net | Gauge pad |
|---|---|---|
| 1 | `GND` | `GND` |
| 2 | `+3V3` | `VIN` |
| 3 | `I2C_SCL` | `SCL` |
| 4 | `I2C_SDA` | `SDI` (the data pin, equivalent to SDA) |
| 5 | `VBAT_SENSE` | `Bat` |

Leave the gauge's `INT` and `QStart` pins unused. Its two battery JST connectors stay empty. Its VIN receives the logic voltage, while Bat connects to the battery voltage; do not join these nets. [MAX17048 connections](https://learn.adafruit.com/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor/pinouts)

### J3: OLED socket

Assign nets by **your recorded physical OLED order**:

| Actual OLED signal | Carrier net |
|---|---|
| GND | `GND` |
| VCC | `+3V3` |
| SCL | `I2C_SCL` |
| SDA | `I2C_SDA` |

For example, only if your installed screen order is GND, VCC, SCL, SDA at socket pads 1–4, J3.1 = GND, J3.2 = +3V3, J3.3 = I2C_SCL, J3.4 = I2C_SDA. Other module orders require different assignments.

### J1 and J2: ESP32 sockets

Use your Step 5 worksheet to find the connector position for each signal:

| ESP32 printed signal | Assign this net at its J1/J2 position |
|---|---|
| Verified external 5 V input | `ESP_5V` |
| 3V3 | `+3V3` |
| GND | `GND`; connect all pins positively identified as GND |
| GPIO21 / IO21 / 21 | `I2C_SDA` |
| GPIO22 / IO22 / 22 | `I2C_SCL` |

On every other unused ESP32 connector pin, place a **no-connect cross** with **Q**. This means “intentionally unused.” Do not put a cross on a connected pin.

**Checkpoint:** SDA links ESP32 + OLED + gauge. SCL links the same three boards. Ground is shared by every module. The gauge's battery measurement goes to BAT, not to 5 V or 3.3 V. Only the physical JP1 shunt bridges `BOOST_5V` to `ESP_5V`.

## 10. Assign the physical footprints

1. Open **Tools → Assign Footprints** in the Schematic Editor.
2. Select a symbol in the middle list.
3. Find the matching footprint below in the right-hand list, then double-click it to assign.
4. If nothing appears, clear the search or disable the library/symbol filters. Keep the pin-count filter when useful.

| Reference | Standard KiCad footprint |
|---|---|
| J1, J2 with 15 pins each | `Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical` |
| J1, J2 with 19 pins each | `Connector_PinSocket_2.54mm:PinSocket_1x19_P2.54mm_Vertical` |
| J3 | `Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical` |
| J4 | `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical` |
| J5 | `Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical` |
| J6 and JP1 | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` |
| H1–H4, and any other M2 clearance holes | `MountingHole:MountingHole_2.2mm_M2` |
| Module supports using M2.5 hardware | `MountingHole:MountingHole_2.7mm_M2.5` |

Use the size matching your purchased connectors. In particular, check pin cross-section, drill size, socket body dimensions, and socket height against their drawings. Pitch alone does not establish complete compatibility.

**Do not select the bare ESP32-WROOM-32 module footprint.** You are mounting the complete development board on two socket strips. Their measured spacing is the footprint geometry you need.

## 11. Check the schematic before laying out copper

1. Save the schematic.
2. Open **Inspect → Electrical Rules Checker** and run ERC.
3. Double-click each reported item to inspect it. Fix disconnected wire ends, missing no-connect marks, duplicate references, or missing footprints.
4. If KiCad reports that `GND` or `+3V3` has an undriven power input, add a `power:PWR_FLAG` symbol on each affected net: GND near J4.2, +3V3 near the ESP32 socket's 3V3 connection. These declare power arriving through passive connector pins. They do not generate electricity or change the circuit.
5. Run ERC again. Resolve actual errors; do not globally turn off a rule to hide them.
6. Inspect the page visually at a readable zoom: every label anchor must touch its wire, and no text should cover a pin number.
7. Use the net-highlighting tool to inspect each net against the Step 9 tables. The highlight should reach every intended connector pin and no others.

**ERC has limited knowledge here.** Generic connector pins are passive; a wrong physical pin map or 5 V connected to the wrong module input may still pass. Your manual comparison to the tables and board labels is essential.

Save a PDF using **File → Plot** with PDF selected, or the schematic print workflow on your platform. Keep it for assembly. [Schematic Editor reference](https://docs.kicad.org/10.0/en/eeschema/eeschema.html)

## 12. Bring the footprints into the PCB Editor

1. Return to the KiCad Project Manager and open `BusBuddyCarrier.kicad_pcb`.
2. Choose **Tools → Update PCB from Schematic**. Review the changes, click **Update PCB**, and close the dialog.
3. The footprints may follow the pointer as a group. Click to place them on the canvas.
4. Fine lines connecting pads are the **ratsnest**: connections still needing copper. These lines are not manufactured traces.
5. Set the editor's units to millimeters.

From now on, change connections in the schematic and use **Update PCB from Schematic** again. Keep one main `.kicad_pcb` file rather than editing unrelated copies.

## 13. Set simple manufacturing rules

Open **File → Board Setup**. Use a two-layer, 1.6 mm FR-4 board with ordinary 1 oz outer copper as the starting manufacturing specification.

Set these deliberately comfortable starting values; confirm they meet the fabricator's published capabilities:

| Setting | Value for this design |
|---|---|
| Copper clearance | 0.25 mm |
| Minimum track width | 0.25 mm |
| Ordinary signal track width | 0.30 mm |
| Main 5 V power track width | 1.00 mm |
| OLED / gauge 3.3 V supply width | 0.50 mm |
| Via diameter / drill | 0.80 / 0.40 mm |
| Copper-to-board-edge clearance | 0.50 mm |

Under **Design Rules → Net Classes**, create `POWER_5V` with 1.00 mm track width and assign `BOOST_5V` and `ESP_5V`. Give the Default class 0.30 mm width and 0.25 mm clearance. Create a `LOGIC_POWER` class with 0.50 mm width for `+3V3` if desired. KiCad 10 also exposes shared net-class settings through Schematic Setup.

Under **Design Rules → Pre-defined Sizes**, add the track widths 0.30, 0.50, and 1.00 mm, and the 0.80/0.40 mm via size. This makes them easy to choose while routing.

These are practical starting dimensions for short connections to an ESP32/OLED assembly, not a promise of arbitrary current capacity. Keep the main 5 V route short and on one layer. The raw battery's high-current path remains on the PowerBoost.

## 14. Position the ESP32 sockets accurately

1. Put J1 and J2 on the **front** side of the PCB. Use **M** to move and **R** to rotate; do not flip either footprint to the back.
2. Inspect the pad numbers. Both rows must have pad 1 at the end you defined as the top in Step 5, with numbers increasing toward the bottom.
3. Hover over J1 and press **E**. Set its anchor position, for example X = 50.00 mm, Y = 50.00 mm.
4. For J2, set X = **50.00 + S**, Y = 50.00 mm, where S is your measured row spacing. If J1/J2 anchors are at pad 1, this positions the two top pins on the same horizontal line. Verify the anchors and pad centers in the actual footprints.
5. Example only: if you measured S = 25.40 mm, J2's X would be 75.40 mm. Do not use this example unless it matches your board.
6. Verify the distance from first to last pin in each row: **(N − 1) × P**. At 2.54 mm pitch, 15 pins span 35.56 mm; 19 pins span 45.72 mm.
7. On the `Dwgs.User` layer, draw a rectangle representing the measured ESP32 board body around the sockets. Label its antenna and USB ends. This rectangle is a placement aid, not the cut edge of your carrier.
8. Lock the two sockets after checking their spacing, so you do not accidentally drag one while working.

Socket-only footprints do not show the entire ESP32 body. Your measured rectangle prevents you from putting other parts into the space it occupies.

## 15. Place the screen, power boards, and mounting holes

Lay out the real parts on paper first. Put the ESP32 antenna at an outer edge, the OLED where it is visible, and the charging connector where a cable can reach it. The USB programming connector and BOOT/RESET buttons also need access.

1. Place J3 where the OLED header belongs. Draw its actual board body and screen opening on `Dwgs.User` using the measured offsets from the connector.
2. Add and place the OLED support holes you chose in Step 8. The socket alone should not be the only support for a display you will carry around.
3. Draw measured body rectangles for PowerBoost and MAX17048. Place their supporting holes at the correct offsets. Keep room above their components and underneath for insulated supports.
4. Place J4 near the PowerBoost's cable exit and J5 near the gauge. Use short harnesses, with a little service slack.
5. Place JP1 where your fingers can remove the shunt without removing the display.
6. Place J6 near the enclosure's switch position.
7. Put H1–H4 near the carrier corners, with enough room for screw heads and enclosure posts. A starting offset of 4 mm from an edge works for many M2 nylon sets; check the actual head/post diameter.
8. Plan the battery location. Keep it away from the antenna, the charger's warm components, protruding leads, and screws. A separate insulated enclosure pocket is preferable to pressing it against the carrier underside.

You can move the schematic's hole symbols or add holes and update the PCB as needed. Do not force a module onto a mounting-hole pattern that only approximately matches.

## 16. Draw the carrier outline and protect the antenna space

The carrier does not need a predetermined size. Size it around the actual module layout, with assembly clearance. Starting larger makes your first routing easier; trim unused area before the final fit check.

1. Select the **Edge.Cuts** layer in the Appearance panel.
2. Use the line/rectangle tools to draw **one closed outer boundary** around the carrier. It may need an open-edge recess near the antenna or USB connector.
3. Make every segment meet exactly. Do not leave a tiny gap or overlapping duplicate line.
4. Check that all connector pads and mounting holes have enough material around them. Leave room for the connector bodies, not just their pads.
5. Prefer an arrangement where the ESP32 antenna extends beyond the carrier's edge. Avoid placing battery, metal screws, display PCB, or wiring in front of or behind the antenna.
6. If your layout needs an antenna clearance area inside the carrier outline, use **Place → Add Rule Area**, select both `F.Cu` and `B.Cu`, and prohibit tracks, vias, and copper pours in that region. Also keep other components out of it. Use the actual module's antenna-clearance guidance to size the area.

Espressif recommends placing the module antenna outside the base board; its guidance also describes cutting the base board back around an antenna that cannot fully overhang. A copper keepout alone does not remove interfering board material. [ESP32 module placement guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/pcb-layout-design.html#general-principles-of-pcb-layout-for-modules-positioning-a-module-on-a-base-board)

## 17. Route the copper tracks

Select `F.Cu`, the top copper layer. Use a finer grid, such as 0.25 mm, for routing if the coarse placement grid gets in the way.

1. Start with power. Select a 1.00 mm width and hover over J4 pad 1; press **X** to start a track.
2. Follow the ratsnest to JP1 pad 1. Click to create bends, click the destination pad to finish, then Esc.
3. Route JP1 pad 2 to the ESP32 socket pad assigned `ESP_5V`, also at 1.00 mm.
4. Route the ESP32 `+3V3` pad to the OLED VCC and J5 pad 2 at 0.50 mm.
5. Route `I2C_SDA` at 0.30 mm between the three matching pads: ESP32 GPIO21, OLED SDA, and J5 pad 4.
6. Route `I2C_SCL` similarly between ESP32 GPIO22, OLED SCL, and J5 pad 3.
7. Route `VBAT_SENSE` from J4.4 to J5.5 at 0.30 mm, and `BOOST_EN` from J4.3 to J6.1 at 0.30 mm.
8. Keep those signal tracks away from the PowerBoost inductor area and keep them short. No length matching is needed for this short, slow I²C bus.

Tracks on the same copper layer cannot cross unless they intentionally belong to the same net. If you need to cross a different net, press **V while routing** to place a via and change layers, pass underneath, then use another via to return. Keep bottom-side routing limited so there is room for a useful ground plane.

KiCad's router should prevent shorts according to your rules. If it refuses a route, look for an obstructing pad, clearance limit, or keepout. Move a component or take another path; do not disable collision checking to force it through.

## 18. Add the ground plane

1. Select `B.Cu`, the bottom copper layer.
2. Choose **Add Filled Zone** from the right toolbar and click near a board corner.
3. Select the `GND` net. Use 0.25 mm clearance and thermal-relief pad connections; 0.30 mm thermal spoke width is a reasonable starting point here.
4. Draw the zone boundary around the board; double-click to finish. The actual fill respects the board edge and keepouts.
5. Press **B** to refill zones.
6. Inspect every GND pad. It should connect to the zone, usually through small thermal spokes, which make soldering easier.
7. If a GND pad remains unconnected, route it to an already connected GND pad or a GND via. Do not assume a nearby patch of copper is connected.
8. Remove disconnected copper islands using the zone's island-removal setting, and refill again.

A ground plane gives signals a nearby return path and reduces the number of individual ground tracks you must route. Through-hole ground pads can connect directly to the bottom plane. Check that signal traces have not chopped it into isolated pieces.

## 19. Add labels you can read during assembly

Select `F.Silkscreen`, then use the text tool. Use approximately 1.0 mm text height and 0.15 mm stroke as a starting point.

Add:

- `Bus Buddy Carrier — Rev A`.
- `ESP32 ANTENNA →` and the correct insertion orientation.
- Each connector reference and a visible pin-1 mark.
- J3's **actual** OLED pin order.
- J4: `1:5V 2:GND 3:EN 4:BAT`.
- J5: `1:GND 2:3V3 3:SCL 4:SDA 5:BAT`.
- J6: `SWITCH — CLOSED=OFF`.
- Next to JP1: **REMOVE FOR ESP USB**.

Keep text off solder pads and away from board edges. Put critical labels where they remain visible after modules are installed. Add a second set on the back if that helps.

## 20. Check the PCB in three different ways

### A. Design Rule Check

1. Save, press **B**, then open **Inspect → Design Rules Checker**.
2. Enable schematic/PCB parity checking when offered. Run DRC.
3. Fix shorts, clearance errors, missing connections, malformed outline, and hole issues. Review warnings individually.
4. Confirm there are **zero unconnected required nets**. JP1's two pads remain different nets by design; that does not count as an unconnected track.
5. Re-run after every final change.

### B. 3D and mechanical inspection

Open **View → 3D Viewer**. Look from the top, bottom, and sides. Inspect holes, socket bodies, connector orientation, and access. Standard socket models may show up, while your actual modules will not unless you add their models. The view therefore cannot prove module clearance by itself.

Use your measured `Dwgs.User` body outlines to inspect overlaps, cable bends, screw heads, and antenna placement. A clean DRC cannot know about an unmodeled battery or display body.

### C. Paper test at actual size

1. Use **File → Print** from PCB Editor. Include pads, board outline, and useful front-side drawing layers.
2. Choose scale **1.0 / 100%**. Disable “fit to page” in both KiCad and the system print dialog. Print the top view without mirroring.
3. Measure a known distance on the print, such as ten pin intervals = **25.4 mm** for 2.54 mm headers.
4. Lay the real ESP32, OLED, sockets, and other boards over the paper. Check pin centers and holes, not just board edges.
5. Check insertion orientation, row spacing, USB cable room, and shunt access.
6. If anything differs, fix the PCB and repeat the print test.

**Ready-to-order checkpoint:** clean ERC/DRC, connection tables checked against actual module labels, and a successful actual-size fit test. These complement one another. [PCB Editor reference](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html)

## 21. Export files and order bare boards

1. Make a new empty folder named `manufacturing-rev-a` inside the KiCad project. Keep this revision's outputs together.
2. In PCB Editor choose **File → Plot** and select **Gerber** format.
3. Set the output folder to `manufacturing-rev-a`.
4. Select `F.Cu`, `B.Cu`, `F.Mask`, `B.Mask`, `F.Silkscreen`, and `Edge.Cuts`. Include `B.Silkscreen` only if you used it.
5. Do not include `Dwgs.User`, fabrication/courtyard layers, or the drawing-sheet border in fabrication copper output. This hand-soldered through-hole design does not need a paste stencil.
6. Plot the selected layers.
7. Choose **Generate Drill Files**. Use Excellon format and millimeters. Keep the same origin convention as the Gerbers; using the absolute origin for both is simplest. Generate plated and non-plated hole files as applicable.
8. Open **Gerber Viewer** from KiCad. Load all generated Gerbers and the drill files.
9. Check that drill holes sit inside the connector pads, mounting holes appear, the outline closes, text is legible, and the antenna area remains clear.
10. Zip this output folder. Do not mix stale exports from earlier revisions into it.
11. Upload to your chosen PCB manufacturer's **bare PCB fabrication** order form. Choose two layers, FR-4, 1.6 mm, 1 oz copper, solder mask, and silkscreen. Standard lead-free HASL finish is suitable for these large through-hole pads.
12. Confirm that the previewed board dimensions and holes match your layout. Select the manufacturer's electrical test if offered. Review quantity, shipping, and cost before paying.

You will solder the modules yourself. Bare-board fabrication needs the Gerbers and drill files; it does not need an assembly pick-and-place file. Ordering PCB assembly would be a different service and require its own parts/sourcing setup.

## 22. Assemble the board when it arrives

Leave the battery, charging USB, and ESP32 USB disconnected throughout soldering.

1. Inspect the bare board for damage and compare it with the Gerber preview.
2. Dry-fit the sockets and headers. Confirm the ESP32 fits both sockets without bending its pins.
3. Solder the low connectors first. Solder one end pin, check that the connector is square and fully seated, then solder the opposite end and remaining pins.
4. Keep both ESP32 sockets aligned. A nonpowered ESP32 can serve briefly as an alignment jig while tacking socket corners; let joints cool, remove the ESP32, and finish soldering the sockets.
5. Install J3, J4, J5, J6, and JP1. Leave the JP1 shunt **off**.
6. Make the PowerBoost harness using the J4 table: 5V, GND, EN, BAT. Insulate each soldered connection and add strain relief.
7. Make the gauge harness using the J5 table: GND, VIN, SCL, SDI, Bat.
8. Make the two-wire switch harness and verify with continuity mode which switch position joins the wires. Label that position OFF.
9. With the harnesses still unplugged, check end-to-end continuity from **each numbered carrier plug position** to the named module pad. Housing orientation can reverse a visually copied wire order.
10. Install standoffs and secure the modules. Ensure no solder pins touch the carrier below them. Insert the ESP32 and OLED in the documented orientations.

Do not solder directly to lithium pouch-cell tabs. Use the battery's supplied connector and protected pack.

## 23. First power-up: test in stages

### Stage A — unpowered continuity

1. Keep all power disconnected and the JP1 shunt removed.
2. Check continuity from carrier GND to each module GND.
3. Check the intended SDA and SCL connections end to end.
4. Check that `BOOST_5V` and `ESP_5V` are separate with the shunt removed.
5. Check each positive rail against GND for an unintended short. Capacitors may cause a brief beep; a persistent near-zero resistance requires investigation.
6. Check the battery connector polarity against the PowerBoost markings. A matching connector shape alone does not prove polarity.

### Stage B — ESP32 USB and screen

1. Keep the PowerBoost harness unplugged and the battery disconnected.
2. Leave JP1 removed. Connect only the ESP32 USB cable.
3. Measure 3V3-to-GND: expect approximately 3.3 V.
4. Run the existing OLED test. Confirm the display works as it did on the breadboard.
5. Disconnect ESP32 USB.

### Stage C — power module by itself

1. Keep the PowerBoost harness unplugged from the carrier. Connect the switch to the module's EN/GND through the harness only if its wiring has been checked, or use a temporary verified switch connection.
2. Connect the selected protected battery to the PowerBoost JST socket.
3. With the boost enabled, measure its `5V` output relative to `GND`: expect approximately 5.2 V.
4. Set the switch OFF and verify the output stops powering a load; an unloaded floating output may retain charge briefly.
5. Inspect for unexpected heat or odor; disconnect immediately if either occurs. Charge on a nonflammable surface, with the battery visible and attended.
6. Disconnect the battery before reconnecting harnesses to the carrier.

### Stage D — battery operation

1. Ensure ESP32 USB is unplugged. Connect the verified power and gauge harnesses.
2. Install JP1, set the switch OFF, then connect the battery.
3. Turn ON. Verify ESP32 boots and the OLED works.
4. Measure the ESP32 supply and 3.3 V rail while Wi-Fi operates. Repeated brownout/reset messages mean the power path needs troubleshooting before enclosure assembly.
5. Test charging by connecting USB to **PowerBoost**, keeping ESP32 USB unplugged. Test with the device both on and off.
6. Check the behavior after removing charging USB. The project should continue from the battery.

For any firmware upload or serial debug session, first unplug ESP32 USB if present, switch off, **remove JP1**, then connect ESP32 USB. Never change wiring or insert/remove modules while powered.

## 24. Read battery percentage in software

The carrier gives the ESP32 access to the gauge, but the current Bus Buddy sketch does not yet display real battery telemetry. PCB wiring alone does not add that feature.

To test the gauge separately:

1. In Arduino IDE's Library Manager, install **Adafruit MAX1704X**, including dependencies when prompted.
2. Open **File → Examples → Adafruit MAX1704X → MAX17048_basic** (example naming may vary slightly with the library version).
3. In `setup()`, initialize `Wire` with `Wire.begin(21, 22);` before the example's `maxlipo.begin()` call. Add `#include <Wire.h>` if needed.
4. Remove JP1 before connecting ESP32 USB. The gauge still needs the protected battery connected through PowerBoost BAT and the checked sense harness; keep the boost switch OFF.
5. Upload, open Serial Monitor at the sketch's baud rate, and read `cellVoltage()` and `cellPercent()` output.
6. An I²C scan should detect 0x36 as well as the OLED's address. If the gauge is missing, check battery connection, J5 order, VIN, Bat, and shared ground.

Later, initialize the gauge once alongside the OLED and read it periodically in Bus Buddy. Clamp displayed percentage to 0–100 and show an unavailable state for read failures. The gauge's percentage is an estimate; it is not the battery's protection system. [Adafruit Arduino guide](https://learn.adafruit.com/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor/arduino)

## 25. Quick troubleshooting

| Symptom | First thing to inspect |
|---|---|
| ESP32 does not fit | Wrong row spacing, pin count, header pitch, orientation, or socket body clearance. |
| Display is blank | Actual J3 pin order; 3.3 V supply; SDA/SCL assignment; OLED address/controller. |
| Gauge absent at 0x36 | Battery not connected, battery too low, or Bat/VIN mistaken for one another. |
| Battery mode does nothing | JP1 absent, switch grounding EN, incorrect PowerBoost output pin, or discharged battery. |
| Switch seems backward | Closing EN-to-GND turns the boost OFF. Confirm and label the switch. |
| ESP32 resets when Wi-Fi starts | Battery capability, thin/loose harness contacts, long power route, supply droop, or regulator heating. |
| ERC passes but hardware is wrong | Connector-only symbols cannot validate your physical pin map; compare Step 9 with the real boards. |
| Ground pad remains unconnected | Zone not refilled, isolated ground island, excessive gap, or missing connection through a split plane. |
| Gerber preview has no mounting holes | Missing non-plated drill file or holes placed only as graphics. |
| Weak Wi-Fi after installing enclosure | Battery, metal, or board material obstructing the antenna. |

## 26. Final checklist and how KiStack informed this tutorial

Before ordering, verify each item:

- The ESP32 socket map was copied from this physical board, including its documented 5 V input.
- Both socket rows are the measured distance apart and pad numbers match the installation view.
- OLED pad order matches the actual display.
- Harness positions were checked by continuity against module pad labels.
- JP1 is accessible and labeled for USB programming.
- Battery charge rating and connector polarity match the chosen charger.
- The complete module bodies, cables, screw heads, and battery fit without interference.
- The antenna has the required free space.
- ERC and DRC errors are resolved, required nets are routed, and ground zones are connected.
- The paper fit test is at true 100% scale.
- Exported Gerbers and both types of drill holes were inspected together.

I read KiStack's schematic, footprint, layout, PCB-review, Gerber, and export guides at commit `8494dbde095669df081950cbb6b24d08a21e25b0`. Their useful practices appear throughout this tutorial: use existing footprints where suitable; keep labels and pin numbers legible; check connectivity as well as appearances; prioritize physical placement; review mechanical interference; and inspect the exported manufacturing files after ERC/DRC. No KiCad schematic/PCB was generated or checked by those tools in preparing this tutorial, so there is no claimed DRC pass or fabrication approval.

### Sources and further reference

- [KiStack schematic skill](https://github.com/American-Embedded/kistack/blob/8494dbde095669df081950cbb6b24d08a21e25b0/skills/schematic/SKILL.md)
- [KiStack footprint skill](https://github.com/American-Embedded/kistack/blob/8494dbde095669df081950cbb6b24d08a21e25b0/skills/footprint/SKILL.md)
- [KiStack layout skill](https://github.com/American-Embedded/kistack/blob/8494dbde095669df081950cbb6b24d08a21e25b0/skills/layout/SKILL.md)
- [KiStack PCB review skill](https://github.com/American-Embedded/kistack/blob/8494dbde095669df081950cbb6b24d08a21e25b0/skills/pcb/SKILL.md)
- [KiStack Gerber skill](https://github.com/American-Embedded/kistack/blob/8494dbde095669df081950cbb6b24d08a21e25b0/skills/gerbers/SKILL.md) and [export skill](https://github.com/American-Embedded/kistack/blob/8494dbde095669df081950cbb6b24d08a21e25b0/skills/export/SKILL.md)
- [KiCad 10 first-project guide](https://docs.kicad.org/10.0/en/getting_started_in_kicad/getting_started_in_kicad.html), [Schematic Editor manual](https://docs.kicad.org/10.0/en/eeschema/eeschema.html), and [PCB Editor manual](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html)
- [PowerBoost overview](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost/overview), [pinout](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost/pinouts), and [drawings/schematic downloads](https://learn.adafruit.com/adafruit-powerboost-1000c-load-share-usb-charge-boost/downloads)
- [MAX17048 pinout](https://learn.adafruit.com/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor/pinouts), [drawings/schematic downloads](https://learn.adafruit.com/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor/downloads), and [Arduino setup](https://learn.adafruit.com/adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor/arduino)
- [Selected protected battery specifications](https://www.adafruit.com/product/2011)
- [Espressif antenna placement](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/pcb-layout-design.html) and [I²C configuration](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/i2c.html)

The connection plan, tables, layout choices, and build sequence above are specific to this proposed Bus Buddy carrier. KiCad documentation is maintained by the KiCad Documentation Contributors; its published license options include CC BY 3.0 and GPL v3 or later.
