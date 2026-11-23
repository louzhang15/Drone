// Crop Scout payload microcontroller (ESP32-S3, Arduino core)
// Reads battery voltage and current from an INA219 and the chip temperature,
// then sends one JSON line at 10 Hz to the Raspberry Pi 5 over UART (FR-7).
//
// Wiring: INA219 SDA -> GPIO 8, SCL -> GPIO 9; UART TX GPIO 17 -> Pi RX, GND shared.
// Library: Adafruit INA219.

#include <Wire.h>
#include <Adafruit_INA219.h>

constexpr int PIN_SDA = 8;
constexpr int PIN_SCL = 9;
constexpr int PIN_TX = 17;
constexpr int PIN_RX = 18;
constexpr int PIN_LED = 48;
constexpr uint32_t PERIOD_MS = 100;    // 10 Hz
constexpr float LOW_VOLTAGE = 14.0f;   // 4S pack warning level

Adafruit_INA219 ina;
bool inaOk = false;

void setup() {
  Serial.begin(115200);                                  // USB debug
  Serial1.begin(115200, SERIAL_8N1, PIN_RX, PIN_TX);     // link to the Pi
  Wire.begin(PIN_SDA, PIN_SCL);
  pinMode(PIN_LED, OUTPUT);
  inaOk = ina.begin();
  if (inaOk) ina.setCalibration_32V_2A();  // replace with a shunt sized for payload current
}

void loop() {
  static uint32_t last = 0;
  uint32_t now = millis();
  if (now - last < PERIOD_MS) return;
  last = now;

  float v = inaOk ? ina.getBusVoltage_V() : NAN;
  float a = inaOk ? ina.getCurrent_mA() / 1000.0f : NAN;
  float w = inaOk ? ina.getPower_mW() / 1000.0f : NAN;
  float t = temperatureRead();

  char line[96];
  snprintf(line, sizeof line, "{\"v\":%.2f,\"a\":%.2f,\"w\":%.2f,\"t\":%.1f,\"ok\":%d}\n", v, a, w, t, inaOk);
  Serial1.print(line);
  Serial.print(line);

  // Blink fast when voltage is low, slow otherwise
  bool low = inaOk && v < LOW_VOLTAGE;
  digitalWrite(PIN_LED, (now / (low ? 100 : 500)) % 2);
}
