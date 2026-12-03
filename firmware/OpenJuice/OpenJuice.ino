#include <Wire.h>
#include <SparkFun_AS7343.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

constexpr int LED_PIN = 6;
constexpr int RED_PIN = 9;
constexpr int GREEN_PIN = 10;
constexpr int BLUE_PIN = 11;
constexpr uint8_t ADDRESS = 0x39;
constexpr uint8_t ATIME = 9;
constexpr uint16_t ASTEP = 999;
constexpr uint32_t FULL_SCALE = 10000;
// Each sensor sweep contains three 27.8 ms integration chains.
constexpr unsigned long DARK_SETTLE_MS = 220;
constexpr unsigned long LIGHT_INTERVAL_MS = 200;
constexpr int LIGHT_READINGS = 4;  // 800 ms nominal light-on time
constexpr uint8_t bands[] = {12, 6, 0, 7, 8, 15, 1, 2, 9, 13, 14, 3};
SfeAS7343ArdI2C sensor;
Adafruit_SSD1306 oled(128, 64, &Wire, -1);
uint8_t gain = 5; // 16x
bool ready = false;
bool oledReady = false;
bool liveMode = false;
bool connected = false;

// Common-anode RGB: LOW turns an individual colour on.
void allLightsOff() {
  digitalWrite(LED_PIN, LOW);
  digitalWrite(RED_PIN, HIGH);
  digitalWrite(GREEN_PIN, HIGH);
  digitalWrite(BLUE_PIN, HIGH);
}

const char *sourceName(char source) {
  switch (source) {
    case 'R': return "RED";
    case 'G': return "GREEN";
    case 'B': return "BLUE";
    default: return "WHITE";
  }
}

void illuminate(char source) {
  allLightsOff();
  switch (source) {
    case 'W': digitalWrite(LED_PIN, HIGH); break;
    case 'R': digitalWrite(RED_PIN, LOW); break;
    case 'G': digitalWrite(GREEN_PIN, LOW); break;
    case 'B': digitalWrite(BLUE_PIN, LOW); break;
  }
}

bool present(uint8_t address) {
  Wire.beginTransmission(address);
  return Wire.endTransmission() == 0;
}

bool regWrite(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(ADDRESS);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission() == 0;
}

bool regRead(uint8_t reg, uint8_t &value) {
  Wire.beginTransmission(ADDRESS);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0 ||
      Wire.requestFrom(ADDRESS, uint8_t(1)) != 1) return false;
  value = Wire.read();
  return true;
}

bool configure(uint8_t code) {
  if (!sensor.disableSpectralMeasurement() ||
      !sensor.setRegisterBank(REG_BANK_0)) return false;
  if (!regWrite(0x81, ATIME) || !regWrite(0xD4, ASTEP & 255) ||
      !regWrite(0xD5, ASTEP >> 8) || !regWrite(0xC6, code)) return false;
  uint8_t time, low, high, actual;
  if (!regRead(0x81, time) || !regRead(0xD4, low) ||
      !regRead(0xD5, high) || !regRead(0xC6, actual)) return false;
  if (time != ATIME || (uint16_t(high) << 8 | low) != ASTEP ||
      (actual & 31) != code) return false;
  gain = code;
  return sensor.enableSpectralMeasurement();
}

void header(const char *label) {
  if (!oledReady) return;
  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);
  oled.setTextSize(1);
  oled.setCursor(0, 0);
  oled.print("OpenJuice");
  oled.setCursor(80, 0);
  oled.print(label);
  oled.drawFastHLine(0, 10, 128, SSD1306_WHITE);
}

void message(const char *line, const char *detail) {
  if (!oledReady) return;
  header(connected ? "USB" : "READY");
  oled.setCursor(0, 19);
  oled.println(line);
  oled.setCursor(0, 34);
  oled.println(detail);
  oled.setCursor(0, 55);
  oled.print("3.3V  |  405-855nm");
  oled.display();
}

void splash() {
  if (!oledReady) return;
  oled.clearDisplay();
  oled.drawRoundRect(0, 0, 128, 64, 5, SSD1306_WHITE);
  // Optical prism mark and three rays.
  oled.drawTriangle(14, 13, 5, 37, 26, 37, SSD1306_WHITE);
  oled.drawLine(3, 25, 16, 25, SSD1306_WHITE);
  oled.drawLine(19, 25, 31, 19, SSD1306_WHITE);
  oled.drawLine(19, 25, 31, 25, SSD1306_WHITE);
  oled.drawLine(19, 25, 31, 31, SSD1306_WHITE);
  oled.setTextColor(SSD1306_WHITE);
  oled.setTextSize(2);
  oled.setCursor(36, 18);
  oled.print("Open");
  oled.setCursor(36, 35);
  oled.print("Juice");
  oled.setTextSize(1);
  oled.setCursor(10, 53);
  oled.print("SPECTRAL INSTRUMENT");
  oled.display();
  delay(850);
}

bool readFrame(uint16_t *data) {
  return sensor.readSpectraDataFromSensor() && sensor.getData(data, 18) == 18;
}

void sendFrame(const char *type, char source, const uint16_t *dark, const uint16_t *light) {
  Serial.print(type);
  Serial.print(",");
  Serial.print(source);
  Serial.print(",");
  Serial.print(gain);
  Serial.print(",");
  Serial.print(FULL_SCALE);
  for (int i = 0; i < 18; i++) { Serial.print(","); Serial.print(dark[i]); }
  for (int i = 0; i < 18; i++) { Serial.print(","); Serial.print(light[i]); }
  Serial.println();
}

void spectrum(const uint16_t *dark, const uint16_t *light, char source, bool blank) {
  if (!oledReady) return;
  header(liveMode ? "LIVE" : "DONE");
  bool clipped = false;
  uint16_t peak = 1;
  uint8_t peakBand = 0;
  constexpr uint16_t wavelengths[] = {405,425,450,475,515,550,555,600,640,690,745,855};
  int values[12];
  for (int i = 0; i < 12; i++) {
    clipped |= max(light[bands[i]], dark[bands[i]]) >= FULL_SCALE * 0.98;
    values[i] = max(0, int(light[bands[i]]) - int(dark[bands[i]]));
    if (values[i] > peak) { peak = values[i]; peakBand = i; }
  }
  oled.setCursor(0, 14);
  oled.print(sourceName(source));
  oled.print(blank ? " BLANK " : " SAMPLE ");
  oled.print(1 << (gain - 1));
  oled.print("x");
  oled.setCursor(0, 24);
  if (clipped) oled.print("SAT - lower gain");
  else if (peak < 10) oled.print("LOW - weak signal");
  else {
    oled.print(wavelengths[peakBand]); oled.print("nm  "); oled.print(peak);
  }
  oled.drawFastHLine(0, 53, 128, SSD1306_WHITE);
  for (int i = 0; i < 12; i++) {
    // Fixed ADC scale makes successive captures visually comparable.
    int h = long(values[i]) * 17 / FULL_SCALE;
    if (h > 17) h = 17;
    if (h == 0 && values[i] > 0) h = 1;
    if (h > 0) oled.fillRect(3 + i * 10, 53 - h, 7, h, SSD1306_WHITE);
  }
  oled.setCursor(0, 55);
  oled.print("405    12 bands   855");
  oled.display();
}

void capture(char source, bool blank) {
  if (!ready) {
    Serial.println("ERR,Sensor not ready");
    return;
  }
  uint16_t dark[18], light[18];
  // Keep the last completed OLED frame visible and unchanged during both
  // dark and illuminated acquisition. Shield the OLED from the optical path.
  allLightsOff();
  delay(DARK_SETTLE_MS);
  bool success = readFrame(dark);
  if (success) {
    illuminate(source);
    for (int i = 0; i < LIGHT_READINGS && success; ++i) {
      delay(LIGHT_INTERVAL_MS);
      success = readFrame(light);
      if (success && liveMode && !blank && i < LIGHT_READINGS - 1)
        sendFrame("PREVIEW", source, dark, light);
    }
  }
  allLightsOff();
  if (!success) {
    Serial.println("ERR,Sensor read failed");
    message("Read failed", "Check sensor wiring");
    return;
  }
  sendFrame("DATA", source, dark, light);
  spectrum(dark, light, source, blank);
}

void setup() {
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  // Preload the inactive latch before making RGB pins outputs.
  const int rgbPins[] = {RED_PIN, GREEN_PIN, BLUE_PIN};
  for (int pin : rgbPins) {
    digitalWrite(pin, HIGH);
    pinMode(pin, OUTPUT);
  }
  allLightsOff();
  Serial.begin(115200);
  Wire.begin();
  Wire.setClock(100000);
  uint8_t addr = present(0x3C) ? 0x3C : 0x3D;
  oledReady = present(addr) && oled.begin(SSD1306_SWITCHCAPVCC, addr);
  splash();
  message("Initializing...", "");
  ready = sensor.begin() && sensor.powerOn() && sensor.ledOff() &&
          sensor.setAutoSmux(AUTOSMUX_18_CHANNELS) && configure(gain);
  message(ready ? "Connect PC dashboard" : "Sensor error", "");
}

void loop() {
  if (!Serial.available()) return;
  char command = Serial.read();
  if (command == 'W' || command == 'R' || command == 'G' || command == 'B')
    capture(command, false);
  if (command == 'w' || command == 'r' || command == 'g' || command == 'b')
    capture(command - 'a' + 'A', true);
  if (command >= '1' && command <= '8') {
    ready = configure(command - '0');
    Serial.println(ready ? "OK" : "ERR,Gain setup failed");
    message(ready ? "Gain applied" : "Gain error", "Awaiting capture");
  }
  if (command == '?') {
    connected = ready;
    Serial.println(ready ? "OPENJUICE,2" : "ERR,Sensor not ready");
    message(ready ? "PC connected" : "Sensor error", "Awaiting capture");
  }
  if (command == 'V') { liveMode = true; message("Live acquisition", "Awaiting capture"); }
  if (command == 'S') { liveMode = false; allLightsOff(); message("Ready", "Acquisition stopped"); }
  if (command == 'U') { liveMode = false; connected = false; allLightsOff(); message("Connect PC dashboard", ""); }
}
