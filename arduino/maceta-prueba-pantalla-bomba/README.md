# Prueba de pantalla, bomba, suelo 1 y botones (maceta inteligente v0.3)

Programa de prueba para el Arduino Nano (ATmega328P) o el Nano ESP32 en la PCB de la maceta v0.3.

## Botones táctiles (TTP223)
| Botón | Pin | Conector | Qué hace |
|---|---|---|---|
| ARRIBA | D4 | J9 | +0,5 s de bomba encendida (máx. 10 s) |
| ABAJO | D5 | J10 | −0,5 s de bomba encendida (mín. 0,5 s) |
| OK | D6 | J11 | Pausa (bomba apagada) / sigue |

Cable de cada botón: pin 1 GND, pin 2 señal, pin 3 3,3 V. Pines tomados de la Guía de montaje v0.3 y del firmware v0.2 (Google Drive).

Al tocar un botón, la última línea de la pantalla pone "Tocado: OK" (o ARRIBA/ABAJO) durante 1 s, y el Monitor Serie (115200) lo escribe.

## Resto de conexiones
- Pantalla OLED SH1106 por I2C: SDA A4, SCL A5.
- Bomba: D9 al MOSFET Q1 (J12), bomba a 12 V.
- Sensor SUELO 1: J2 a A0.

## Cargarlo
Placa "Arduino Nano", procesador "ATmega328P" (o "Old Bootloader" si no sube). Librería "U8g2".
