#include <Wire.h>
// Classic ESP-WROOM-32: OLED SDA -> GPIO21, SCL -> GPIO22.
// Follow printed labels. Power OLED VCC from 3V3 and connect GND.
constexpr int SDA_PIN = 21;
constexpr int SCL_PIN = 22;
void setup() {
  Serial.begin(115200);
  if (SDA_PIN < 0 || SCL_PIN < 0 || SDA_PIN == SCL_PIN) {
    Serial.println("Set verified SDA_PIN and SCL_PIN first. Bus not started.");
    return;
  }
  Wire.begin(SDA_PIN, SCL_PIN);
  Serial.println("Scanning I2C. Address does not identify the controller model.");
  for (uint8_t address = 8; address < 120; address++) {
    Wire.beginTransmission(address);
    if (Wire.endTransmission() == 0) Serial.printf("Device at 7-bit address 0x%02X\n", address);
  }
  Serial.println("Scan complete.");
}
void loop() { delay(1000); }
