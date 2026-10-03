#include <Arduino.h>
#include <Wire.h>
#include <U8g2lib.h>

// Standalone USB-powered test for the reported classic ESP-WROOM-32 board.
// OLED: GND -> GND, VCC -> 3V3, SDA -> GPIO21, SCL -> GPIO22.
// Use printed labels, not another board's physical pin positions.
constexpr int SDA_PIN = 21;
constexpr int SCL_PIN = 22;
U8G2_SSD1306_128X64_NONAME_F_HW_I2C ssd(U8G2_R0, U8X8_PIN_NONE, SCL_PIN, SDA_PIN);
U8G2_SH1106_128X64_NONAME_F_HW_I2C sh(U8G2_R0, U8X8_PIN_NONE, SCL_PIN, SDA_PIN);
U8G2 *display = nullptr;
uint8_t oledAddress = 0;
uint32_t lastFrame = 0;
const char *driverName = "";

bool responds(uint8_t address) {
  Wire.beginTransmission(address);
  return Wire.endTransmission() == 0;
}

void scanBus() {
  display = nullptr;
  oledAddress = 0;
  int candidates = 0;
  Serial.println("Scanning GPIO21/22 at 100 kHz...");
  for (uint8_t address = 8; address < 120; ++address) {
    if (!responds(address)) continue;
    Serial.printf("I2C response: 0x%02X\n", address);
    if (address == 0x3C || address == 0x3D) { oledAddress = address; ++candidates; }
  }
  if (candidates != 1) {
    oledAddress = 0;
    Serial.println(candidates == 0 ? "No OLED candidate at 0x3C/0x3D. Check wiring with USB unplugged; type r to rescan." : "Two OLED candidates. Connect only one display and type r to rescan.");
    return;
  }
  Serial.printf("OLED candidate address: 0x%02X. The address does not identify its controller.\n", oledAddress);
  Serial.println("Send 1 to test SSD1306, or 2 to test SH1106. Send r to rescan.");
}

void startDisplay(char choice) {
  if (!oledAddress) { Serial.println("Resolve the scan first; send r to rescan."); return; }
  display = choice == '1' ? static_cast<U8G2 *>(&ssd) : static_cast<U8G2 *>(&sh);
  driverName = choice == '1' ? "SSD1306" : "SH1106";
  display->setI2CAddress(oledAddress << 1); // U8g2 takes an 8-bit address.
  display->setBusClock(100000);
  display->begin();
  display->setContrast(100);
  Serial.printf("Testing %s at 0x%02X. Check for readable text, a complete border and a blinking face.\n", driverName, oledAddress);
  Serial.println("A good image establishes driver compatibility; confirm the controller from product information if available.");
}

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  Wire.setClock(100000);
  Wire.setTimeOut(50);
  Serial.println("Bus Buddy OLED test. No WiFi, API key or buttons needed.");
  scanBus();
}

void loop() {
  while (Serial.available()) {
    const char choice = Serial.read();
    if (choice == 'r' || choice == 'R') scanBus();
    else if (choice == '1' || choice == '2') startDisplay(choice);
  }
  if (display && millis() - lastFrame >= 150) {
    lastFrame = millis();
    display->clearBuffer();
    display->drawFrame(0, 0, 128, 64);
    display->setFont(u8g2_font_5x7_tr);
    display->drawStr(7, 11, "HELLO, BUS BUDDY!");
    display->drawStr(7, 24, driverName);
    display->drawStr(7, 35, "128 x 64");
    display->drawStr(7, 48, "USB SCREEN TEST");
    display->drawStr(7, 59, "DEMO / NO BUS DATA");
    display->drawRFrame(92, 18, 28, 28, 4);
    const bool blink = (millis() % 3000) < 200;
    display->drawBox(98, 25, 3, blink ? 1 : 5);
    display->drawBox(111, 25, 3, blink ? 1 : 5);
    display->drawLine(100, 35, 103, 38);
    display->drawLine(103, 38, 109, 38);
    display->drawLine(109, 38, 112, 35);
    display->sendBuffer();
  }
  delay(5);
}
