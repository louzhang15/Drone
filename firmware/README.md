# Firmware

`mcu/mcu.ino` runs on an ESP32-S3 dev board (Arduino core 3.x). It reads an INA219 power monitor and the chip temperature and sends one JSON line at 10 Hz to the Pi 5 UART:

```
{"v":15.82,"a":1.94,"w":30.70,"t":41.5,"ok":1}
```

`payload/crop_scout/mcu_link.py` reads these lines. An STM32 board works the same way if it sends the same JSON format.
