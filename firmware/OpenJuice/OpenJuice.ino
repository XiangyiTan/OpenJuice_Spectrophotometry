#include <Wire.h>
#include <SparkFun_AS7343.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

constexpr int LED_PIN = 6;
constexpr uint8_t ADDRESS = 0x39;
constexpr uint8_t ATIME = 9;
constexpr uint16_t ASTEP = 999;
constexpr uint32_t FULL_SCALE = 10000;
constexpr uint8_t bands[] = {12, 6, 0, 7, 8, 15, 1, 2, 9, 13, 14, 3};
SfeAS7343ArdI2C sensor;
Adafruit_SSD1306 oled(128, 64, &Wire, -1);
uint8_t gain = 5; // 16x
bool ready = false;
bool oledReady = false;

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

void message(const char *line) {
  if (!oledReady) return;
  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);
  oled.setTextSize(1);
  oled.setCursor(0, 0);
  oled.println("OpenJuice");
  oled.println(line);
  oled.display();
}

bool readFrame(bool light, uint16_t *data) {
  digitalWrite(LED_PIN, light ? HIGH : LOW);
  // Three 27.8 ms integration chains; allow several complete cycles.
  delay(400);
  return sensor.readSpectraDataFromSensor() && sensor.getData(data, 18) == 18;
}

void spectrum(const uint16_t *dark, const uint16_t *light) {
  if (!oledReady) return;
  oled.clearDisplay();
  oled.setTextSize(1);
  oled.setCursor(0, 0);
  oled.print("OpenJuice  ");
  oled.print(1 << (gain - 1));
  oled.print("x");
  bool clipped = false;
  uint16_t peak = 1;
  int values[12];
  for (int i = 0; i < 12; i++) {
    clipped |= light[bands[i]] >= FULL_SCALE * 0.98;
    values[i] = max(0, int(light[bands[i]]) - int(dark[bands[i]]));
    if (values[i] > peak) peak = values[i];
  }
  oled.setCursor(0, 10);
  oled.print(clipped ? "SATURATION" : "Peak ");
  if (!clipped) oled.print(peak);
  oled.drawFastHLine(0, 52, 128, SSD1306_WHITE);
  for (int i = 0; i < 12; i++) {
    int h = long(values[i]) * 30 / peak;
    if (h > 0) oled.fillRect(3 + i * 10, 52 - h, 7, h, SSD1306_WHITE);
  }
  oled.setCursor(0, 56);
  oled.print("405 nm        855");
  oled.display();
}

void capture() {
  if (!ready) {
    Serial.println("ERR,Sensor not ready");
    return;
  }
  uint16_t dark[18], light[18];
  // Blank the OLED during acquisition to reduce optical leakage.
  if (oledReady) oled.ssd1306_command(SSD1306_DISPLAYOFF);
  bool success = readFrame(false, dark) && readFrame(true, light);
  digitalWrite(LED_PIN, LOW);
  if (oledReady) oled.ssd1306_command(SSD1306_DISPLAYON);
  if (!success) {
    Serial.println("ERR,Sensor read failed");
    message("Read failed");
    return;
  }
  Serial.print("DATA,");
  Serial.print(gain);
  Serial.print(",");
  Serial.print(FULL_SCALE);
  for (int i = 0; i < 18; i++) { Serial.print(","); Serial.print(dark[i]); }
  for (int i = 0; i < 18; i++) { Serial.print(","); Serial.print(light[i]); }
  Serial.println();
  spectrum(dark, light);
}

void setup() {
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  Serial.begin(115200);
  Wire.begin();
  Wire.setClock(100000);
  uint8_t addr = present(0x3C) ? 0x3C : 0x3D;
  oledReady = present(addr) && oled.begin(SSD1306_SWITCHCAPVCC, addr);
  message("Initializing...");
  ready = sensor.begin() && sensor.powerOn() && sensor.ledOff() &&
          sensor.setAutoSmux(AUTOSMUX_18_CHANNELS) && configure(gain);
  message(ready ? "Connect PC dashboard" : "Sensor error");
}

void loop() {
  if (!Serial.available()) return;
  char command = Serial.read();
  if (command == 'M') capture();
  if (command >= '1' && command <= '8') {
    ready = configure(command - '0');
    Serial.println(ready ? "OK" : "ERR,Gain setup failed");
  }
  if (command == '?') Serial.println(ready ? "OPENJUICE,1" : "ERR,Sensor not ready");
}
