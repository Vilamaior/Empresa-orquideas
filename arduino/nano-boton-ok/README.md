# Botón OK para Arduino Nano

Función `leerBotonOk()` con antirrebote, pulsación corta y pulsación larga, sin `delay()`.

## Conexión
Botón táctil TTP223 de la maceta v0.3, conector J11 "OK":

| TTP223 | Nano |
|---|---|
| GND (pin 1) | GND |
| I/O (pin 2) | D6 |
| VCC (pin 3) | 3,3 V (o 5 V) |

Da HIGH mientras se toca. No necesita resistencia.

## Probarlo
1. Abre `nano-boton-ok.ino` en el Arduino IDE.
2. Placa: **Arduino Nano**. Procesador: **ATmega328P** (si falla al subir, prueba **ATmega328P (Old Bootloader)**).
3. Sube el programa y abre el Monitor Serie a **9600** baudios.
4. Pulsación corta: escribe "OK corto" y cambia el LED de la placa. Pulsación larga (1 s): escribe "OK largo".

## Usarlo en otro programa
Copia `PIN_BOTON_OK`, las constantes, `enum EventoOk`, `iniciarBotonOk()` y `leerBotonOk()`.
Llama a `iniciarBotonOk()` en `setup()` y a `leerBotonOk()` en cada vuelta de `loop()`.
