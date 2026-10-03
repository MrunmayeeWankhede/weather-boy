#include <Arduino.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <U8g2lib.h>
#include <Wire.h>
#include <time.h>
#if __has_include("buddy_config.h")
#include "buddy_config.h"
#else
#include "config.example.h"
#endif

// USB prototype. No battery, motor, servo or unverified GPIO is driven.
U8G2 *screen = nullptr;
bool configured = false, active = false, demo = true, stale = true, lastFetchOK = false;
bool scheduled = false;
String destination = "Downtown", stopName = "Start on your phone";
long nextSeconds = -1, followingSeconds = -1, leaveSeconds = 0;
long sourceAge = -1, tripRemaining = 0;
uint32_t receivedAt = 0, nextPoll = 0, lastDraw = 0, lastWifiTry = 0, lastTouch = 0;
uint32_t pressedAt = 0, changedAt = 0;
bool rawButton = HIGH, stableButton = HIGH, longHandled = false;

String shortText(String value, unsigned int count) {
  // U8g2's compact ASCII font avoids partially decoded UTF-8 on the tiny screen.
  for (unsigned int i = 0; i < value.length(); i++)
    if ((uint8_t)value[i] < 32 || (uint8_t)value[i] > 126) value.setCharAt(i, ' ');
  if (value.length() > count) return value.substring(0, count - 1) + "~";
  return value;
}

bool requestState(bool toggle = false) {
  if (WiFi.status() != WL_CONNECTED) return false;
  const String base(SERVICE_URL);
  WiFiClient plain;
  WiFiClientSecure secure;
  HTTPClient http;
  http.setConnectTimeout(4000);
  http.setTimeout(5000);
  // Avoid chunked transfer ambiguity when decoding the response body.
  http.useHTTP10(true);
  String url = base + (toggle ? "/api/toggle" : "/api/state");
  if (base.startsWith("https://")) {
    if (!strlen(SERVICE_ROOT_CA) || time(nullptr) < 1700000000) return false;
    secure.setCACert(SERVICE_ROOT_CA);
    if (!http.begin(secure, url)) return false;
  } else if (ALLOW_LOCAL_HTTP && base.startsWith("http://")) {
    if (!http.begin(plain, url)) return false;
  } else return false;
  http.addHeader("Authorization", String("Bearer ") + DEVICE_TOKEN);
  http.addHeader("Content-Type", "application/json");
  const int code = toggle ? http.POST("{}") : http.GET();
  if (code != 200 || http.getSize() > 8192) { http.end(); return false; }
  JsonDocument doc;
  DeserializationError error = deserializeJson(doc, http.getStream());
  http.end();
  if (error || !doc["active"].is<bool>() || !doc["server_time"].is<double>()) return false;
  active = doc["active"].as<bool>();
  demo = String(doc["mode"] | "demo") == "demo";
  stale = String(doc["status"] | "stale") == "stale";
  destination = String(doc["destination"] | "Downtown");
  stopName = String(doc["stop"]["name"] | "Start on your phone");
  sourceAge = doc["age_seconds"].isNull() ? -1 : doc["age_seconds"].as<long>();
  nextSeconds = doc["arrivals"][0]["in_seconds"].isNull() ? -1 : doc["arrivals"][0]["in_seconds"].as<long>();
  followingSeconds = doc["arrivals"][1]["in_seconds"].isNull() ? -1 : doc["arrivals"][1]["in_seconds"].as<long>();
  scheduled = String(doc["arrivals"][0]["kind"] | "") == "scheduled";
  leaveSeconds = doc["leave_in_seconds"] | 0L;
  tripRemaining = active ? max(0L, (long)(doc["expires_at"].as<double>() - doc["server_time"].as<double>())) : 0;
  receivedAt = millis();
  return true;
}

void small(const String &value, int x, int y) {
  screen->setFont(u8g2_font_5x7_tr);
  screen->drawStr(x, y, value.c_str());
}

void face(const String &mood) {
  const int x = 9, y = 23;
  screen->drawBox(x, y, 32, 25); screen->drawBox(x+4, y-4, 24, 4);
  screen->drawBox(x+4, y+25, 6, 4); screen->drawBox(x+22, y+25, 6, 4);
  screen->setDrawColor(0);
  for (int dx : {7, 20}) {
    if (mood == "offline" || mood == "relaxed") {
      screen->drawBox(x+dx, y+8, 6, 2);
      if (mood == "relaxed") { screen->drawBox(x+dx, y+10, 2, 2); screen->drawBox(x+dx+4, y+10, 2, 2); }
    } else screen->drawBox(x+dx+1, y+7, 4, 6);
  }
  screen->drawBox(x+13, y+17, 7, 2);
  if (mood != "offline") { screen->drawBox(x+11, y+15, 2, 2); screen->drawBox(x+20, y+15, 2, 2); }
  screen->setDrawColor(1);
}

void render() {
  if (!screen) return;
  const uint32_t elapsed = (millis() - receivedAt) / 1000;
  const bool expired = active && elapsed >= (uint32_t)tripRemaining;
  const bool isActive = active && !expired;
  const bool offline = !lastFetchOK || stale || sourceAge < 0 || sourceAge + (long)elapsed > 90;
  const long leave = leaveSeconds - (long)elapsed;
  const long next = nextSeconds - (long)elapsed;
  const bool hasPrediction = nextSeconds >= 0 && next >= -30;
  const String mood = !isActive ? "idle" : offline ? "offline" : !hasPrediction ? "idle" : leave <= 0 ? "leave" : leave <= 180 ? "soon" : "relaxed";
  screen->clearBuffer();
  small(String("71B > ") + (destination == "Highland Park" ? "HIGHLAND" : "DOWNTOWN"), 0, 7);
  screen->drawHLine(0, 10, 128);
  if (isActive && (millis() / 5000) % 2 == 1) {
    small(shortText(stopName, 25), 0, 23);
    small(offline ? "Estimates unverified" : !hasPrediction ? "No predictions yet" : String("Next: ") + max(0L, (next + 59) / 60) + " min" + (scheduled ? " SCH" : ""), 0, 36);
    const long following = followingSeconds - (long)elapsed;
    small(!offline && followingSeconds >= 0 && following >= 0 ? String("Then: ") + (following + 59) / 60 + " min" : "Check phone for more", 0, 48);
  } else {
    face(mood);
    small(!isActive ? "HELLO!" : offline ? "OFFLINE" : !hasPrediction ? "WAITING" : leave <= 0 ? "LET'S GO" : "LEAVE IN", 55, 24);
    String main = !isActive ? "^_^" : offline || !hasPrediction ? "--" : leave <= 0 ? "NOW" : String((leave + 59) / 60) + "m";
    screen->setFont(u8g2_font_helvB14_tr); screen->drawStr(55, 44, main.c_str());
    small(isActive && !offline && hasPrediction ? String("BUS ") + max(0L, (next + 59) / 60) + "m" : "BUS BUDDY", 55, 53);
  }
  small(demo ? (isActive && offline ? "DEMO / OFFLINE" : "DEMO / SAMPLE TIMES") : !isActive ? "START ON YOUR PHONE" : offline ? "STALE / CHECK PHONE" : String("Updated ") + (sourceAge + elapsed) + "s ago", 0, 63);
  screen->sendBuffer();
}

void handleButton() {
  if (BUTTON_PIN < 0) return;
  const bool raw = digitalRead(BUTTON_PIN);
  if (raw != rawButton) { rawButton = raw; changedAt = millis(); }
  if (millis() - changedAt > 35 && raw != stableButton) {
    stableButton = raw;
    if (raw == LOW) { pressedAt = millis(); longHandled = false; lastTouch = millis(); screen->setPowerSave(0); }
    else if (!longHandled) nextPoll = millis();
  }
  if (stableButton == LOW && !longHandled && millis() - pressedAt >= 1000) {
    longHandled = true;
    lastFetchOK = requestState(true);
    nextPoll = millis() + 15000;
  }
}

void setup() {
  Serial.begin(115200);
  if (!HARDWARE_CONFIRMED || OLED_SDA < 0 || OLED_SCL < 0 || OLED_SDA == OLED_SCL || OLED_ADDRESS < 8 || OLED_ADDRESS > 119 || (OLED_CONTROLLER != 1 && OLED_CONTROLLER != 2) || !strlen(WIFI_SSID) || !strlen(DEVICE_TOKEN) || !strlen(SERVICE_URL)) {
    Serial.println("Bus Buddy: configure verified board, display, pins, WiFi and service in buddy_config.h. No peripherals started.");
    return;
  }
  if (OLED_CONTROLLER == 1) screen = new U8G2_SSD1306_128X64_NONAME_F_HW_I2C(U8G2_R0, U8X8_PIN_NONE, OLED_SCL, OLED_SDA);
  else screen = new U8G2_SH1106_128X64_NONAME_F_HW_I2C(U8G2_R0, U8X8_PIN_NONE, OLED_SCL, OLED_SDA);
  screen->setI2CAddress(OLED_ADDRESS << 1); // U8g2 expects an 8-bit address.
  screen->begin(); screen->setContrast(130);
  if (BUTTON_PIN >= 0) pinMode(BUTTON_PIN, INPUT_PULLUP);
  WiFi.mode(WIFI_STA); WiFi.setAutoReconnect(true); WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  configTime(0, 0, "pool.ntp.org", "time.nist.gov"); // Certificate time validation, not arrival arithmetic.
  configured = true; lastTouch = millis(); render();
}

void loop() {
  if (!configured) { delay(100); return; }
  handleButton();
  if (WiFi.status() != WL_CONNECTED && millis() - lastWifiTry >= 30000) { lastWifiTry = millis(); WiFi.reconnect(); }
  if ((int32_t)(millis() - nextPoll) >= 0) { lastFetchOK = requestState(); nextPoll = millis() + 15000; }
  if (millis() - lastDraw >= 1000) { lastDraw = millis(); render(); }
  delay(5);
}
