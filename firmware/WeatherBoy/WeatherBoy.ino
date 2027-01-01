#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// Your WiFi and location live in my_config.h, which Git ignores.
#if __has_include("my_config.h")
#include "my_config.h"
#else
#error "Copy my_config.example.h to my_config.h and fill it in"
#endif

const int TOUCH_PIN = 4;
const int RAIN_PERCENT = 40;         // umbrella at or above this chance
const int SCREEN_ON_MS = 15000;

// Next 12 hours, Celsius
const char* URL = "https://api.open-meteo.com/v1/forecast"
  "?latitude=" LATITUDE "&longitude=" LONGITUDE "&current=temperature_2m,apparent_temperature"
  "&hourly=precipitation_probability,weather_code"
  "&forecast_hours=12&timezone=" TIMEZONE;

Adafruit_SSD1306 display(128, 64, &Wire, -1);
int touchLimit;

void show(String big, String small = "", String bottom = "", String small2 = "") {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.print(big);
  display.setTextSize(1);
  display.setCursor(0, 20);
  display.print(small);
  display.setCursor(0, 32);
  display.print(small2);
  display.setTextSize(2);
  display.setCursor(0, 48);
  display.print(bottom);
  display.display();
}

bool tapped() {
  if (touchRead(TOUCH_PIN) >= touchLimit) return false;
  delay(30);
  return touchRead(TOUCH_PIN) < touchLimit;
}

String niceHour(String t) {          // "2027-01-01T15:00" -> "3pm"
  int h = t.substring(11, 13).toInt();
  int h12 = h % 12 == 0 ? 12 : h % 12;
  return String(h12) + (h < 12 ? "am" : "pm");
}

// Based on the "feels like" temperature. Change these to suit you.
String outfit(int feels) {
  if (feels < 0) return "Coat+hat";
  if (feels < 10) return "Wear coat";
  if (feels < 18) return "Jacket";
  return "No jacket";
}

bool connectWifi() {
  if (WiFi.status() == WL_CONNECTED) return true;
  WiFi.begin(WIFI_NAME, WIFI_PASS);
  for (int i = 0; i < 30 && WiFi.status() != WL_CONNECTED; i++) delay(500);
  return WiFi.status() == WL_CONNECTED;
}

void showWeather() {
  show("Checking");
  if (!connectWifi()) { show("No WiFi", "Check name/password"); return; }

  WiFiClientSecure client;
  client.setInsecure();              // fine for public weather data
  HTTPClient http;
  http.begin(client, URL);
  int code = http.GET();
  if (code != 200) {
    show("No data", "Error " + String(code));
    http.end();
    return;
  }

  JsonDocument doc;
  DeserializationError err = deserializeJson(doc, http.getString());
  http.end();
  if (err) { show("Bad data", err.c_str()); return; }

  String temp = String((int)round(doc["current"]["temperature_2m"].as<float>())) + " C now";
  int feels = round(doc["current"]["apparent_temperature"].as<float>());
  JsonObject hourly = doc["hourly"];

  for (int i = 0; i < 12; i++) {
    int chance = hourly["precipitation_probability"][i];
    if (chance < RAIN_PERCENT) continue;
    int w = hourly["weather_code"][i];
    bool snow = (w >= 71 && w <= 77) || w == 85 || w == 86;
    String when = niceHour(hourly["time"][i].as<String>());
    show(snow ? "Snow!" : "Umbrella!",
         String(chance) + "% chance at " + when, temp,
         "Feels " + String(feels) + " C, " + outfit(feels));
    return;
  }
  show(outfit(feels), "Dry for 12 hours", temp, "Feels like " + String(feels) + " C");
}

void setup() {
  Wire.begin(21, 22);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  show("Starting", "Don't touch the wire");
  delay(1000);

  long total = 0;
  for (int i = 0; i < 20; i++) { total += touchRead(TOUCH_PIN); delay(20); }
  touchLimit = (total / 20) * 0.6;

  show(connectWifi() ? "Tap me" : "No WiFi");
  delay(3000);
  show("");
}

void loop() {
  if (tapped()) {
    showWeather();
    delay(SCREEN_ON_MS);
    show("");
  }
  delay(50);
}
