# Hardware extension (not included in software-only MVP)

The demo uses virtual sensors. For a later **safe low-voltage** hardware demo, consider an ESP32, a basic ADXL345 accelerometer, a DS18B20 temperature sensor, and a small 6–12 V DC motor with a suitable power supply. Typical classroom sensor modules do not prove industrial accuracy or safety. Calibrate sensors and validate against each machine's normal operating range before using data operationally. Never wire hobby electronics directly to mains power or operating industrial equipment.

Future integration: serial/MQTT ingestion endpoint, per-asset configuration, time-series persistence, and mechanical fault testing under supervision.
