#pragma once

// Copy to buddy_config.h. User-reported board: classic ESP-WROOM-32 / ESP-32S.
// Match printed GPIO labels, not physical header positions. Test the OLED first.
#define HARDWARE_CONFIRMED false
#define OLED_CONTROLLER 0  // 1 = SSD1306, 2 = SH1106; identify yours first
#define OLED_SDA 21
#define OLED_SCL 22
#define OLED_ADDRESS 0     // Confirm the 7-bit address; e.g. from I2C scanner
#define BUTTON_PIN -1     // Optional active-low button to GND, -1 disables it

static const char *WIFI_SSID = "";
static const char *WIFI_PASSWORD = "";
// Use a reachable service URL, without a trailing slash. localhost is NOT your Mac on an ESP32.
static const char *SERVICE_URL = "";
static const char *DEVICE_TOKEN = ""; // device_token from .busbuddy/credentials.json
// HTTPS validates this root certificate. No insecure TLS fallback exists.
static const char *SERVICE_ROOT_CA = "";
// Only for a trusted local USB-powered prototype; HTTP exposes the device token on the LAN.
#define ALLOW_LOCAL_HTTP false
