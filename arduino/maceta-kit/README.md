# Maceta inteligente · Instrucciones de montaje y puesta en marcha

**cuidandoorquideas · Kit v1.0 · Programa `maceta-kit.ino`**

Esta maceta pesa tu orquídea, sabe cuánta agua le queda y la riega sola con una pequeña bomba cuando lo necesita. También te enseña en la pantalla la temperatura y la humedad del aire y la humedad del sustrato.

Tiempo de montaje: unos 45 minutos, más 1 día para la calibración del peso seco y mojado.

---

## 1. Qué trae el kit

| Pieza | Para qué sirve |
|---|---|
| Placa de la maceta (PCB) con conectores | Une todo. Viene montada |
| Arduino Nano | El "cerebro". Se enchufa en la placa |
| Amplificador de báscula HX711 | Lee la célula de carga. Se enchufa en la placa |
| Célula de carga de 5 kg (4 cables: rojo, negro, blanco, verde) | Pesa la maceta |
| Sensor de aire SHT45 con su cable | Temperatura y humedad del aire |
| Sensor de humedad de sustrato (capacitivo) | Humedad del sustrato (informativo) |
| Pantalla OLED 1,3" | Muestra los datos |
| 3 botones táctiles (ARRIBA, ABAJO, OK) | Para manejar la maceta |
| Bomba sumergible de 12 V y tubo de silicona | Riega |
| Fuente de alimentación de 12 V | Da corriente a todo |
| Caja (base y tapa) y tornillos M3 y M2 | Protege la electrónica |

**Necesitas además:** un destornillador pequeño, un ordenador con cable USB para el Arduino, un recipiente para el agua (depósito), un vaso con agua y una báscula de cocina (para la calibración).

> Las dos boyas de nivel (conectores BOYA DEP y BOYA BAN) **no se usan** en esta versión. Deja esos conectores libres.

---

## 2. Cargar el programa en el Arduino (antes de montarlo)

Se hace una sola vez, con el Arduino suelto y enchufado al ordenador por USB.

1. Descarga e instala el **Arduino IDE** desde arduino.cc (es gratis).
2. Ábrelo y ve a **Herramientas > Gestionar bibliotecas**. Busca **U8g2** (de *oliver*) y pulsa **Instalar**. Es la única librería que hace falta.
3. Abre el archivo **`maceta-kit.ino`** (tiene que estar dentro de una carpeta llamada `maceta-kit`).
4. En **Herramientas**:
   - **Placa:** Arduino Nano
   - **Procesador:** ATmega328P (si al subir da error, elige **ATmega328P (Old Bootloader)**)
   - **Puerto:** el que aparece al enchufar el Arduino
5. Pulsa la flecha **Subir** y espera a que ponga "Subido".

*Si tu kit trae un Arduino Nano ESP32, elige la placa "Arduino Nano ESP32"; el programa es el mismo.*

---

## 3. Montaje de la electrónica

El pin 1 de cada conector de la placa está marcado con un triángulo.

1. **HX711** (el módulo rojo "Load Cell Amp"): enchúfalo tumbado en sus zócalos (rótulo U2), con el chip hacia arriba. La fila RED, BLK, WHT, GRN, YLW queda hacia los conectores de la bomba y las boyas, y la fila GND, CLK, DAT, VCC, VDD hacia el Arduino. Las letras tienen que coincidir con las impresas en la placa.
2. **Arduino:** enchúfalo en sus zócalos (rótulo U1) con el conector USB hacia el borde marcado "USB". Comprueba que no queda ninguna patilla fuera.
3. **Placa en la caja:** atornilla la placa a los 4 pilares de la base con los tornillos M3x6. Los conectores laterales quedan delante de sus ventanas.

### La tapa

4. **Pantalla:** atorníllala en los 4 pilares de la tapa (tornillos M2) y conecta su cable al conector **PANTALLA (J8)**.
   Orden: pin 1 GND, pin 2 VCC (3,3 V), pin 3 SCL, pin 4 SDA. Comprueba que coincide con lo que pone en tu pantalla.
5. **Botones:** pega los 3 botones táctiles en sus huecos, con la cara lisa (la que se toca) hacia arriba, contra el plástico. Conecta cada uno a su conector:

   | Botón | Conector |
   |---|---|
   | ARRIBA | J9 |
   | ABAJO | J10 |
   | OK | J11 |

   Orden del cable de cada botón: pin 1 GND, pin 2 I/O (señal), pin 3 VCC.
6. Cierra la tapa con los 4 tornillos M3x12.

---

## 4. Conexiones por fuera de la caja

| Qué | Conector | Cables (pin 1 → último) |
|---|---|---|
| Célula de carga | **CELULA** | Cada cable al punto de **su mismo color** marcado en la placa: rojo con rojo (RED), negro con negro (BLK), blanco con blanco (WHT), verde con verde (GRN). El punto **YLW** (amarillo) se queda libre: es para el cable de malla que traen algunas células, y la del kit tiene solo 4 cables |
| Sensor de aire SHT45 | **SHT45** (J7) | negro (GND), rojo (3,3 V), azul (SDA), amarillo (SCL) |
| Sensor de sustrato | **SUELO 1** (J2) | señal (AOUT), VCC, GND |
| Bomba | **BOMBA** (J12) | rojo (+12 V), negro (−) |
| Fuente de 12 V | **ENTRADA 12V** (J1) | clavija redonda |

**La bomba tiene polaridad:** si se conecta al revés no arranca y puede estropearse. Los conectores SUELO 2, 3 y 4 y las dos BOYAS se quedan libres.

---

## 5. Montaje de la báscula y del riego

1. **Célula de carga:** atorníllala entre la base y el plato donde va la maceta. La flecha grabada en la célula tiene que apuntar **hacia abajo** (en la dirección del peso). Solo uno de sus extremos va atornillado a la base y el otro al plato: el plato tiene que quedar "en el aire", sin tocar nada más.
2. **Sensor de sustrato:** clávalo en el sustrato de la maceta, sin pasar la línea blanca que lleva marcada. La parte de arriba (la electrónica) no se puede mojar.
3. **Sensor de aire SHT45:** colócalo cerca de la planta, a la sombra y lejos del chorro de agua.
4. **Bomba:** métela en el fondo del depósito, siempre cubierta de agua. Conecta el tubo de silicona a su salida y lleva el otro extremo a la maceta, sujeto para que el agua caiga sobre el sustrato.
5. Pon el depósito **más bajo** que la maceta, para que el agua no pase sola por el tubo cuando la bomba está parada.

---

## 6. Antes de enchufar la fuente

- La bomba está **dentro del agua**. Nunca la enciendas en seco.
- El depósito tiene agua de sobra.
- El plato de la báscula se mueve libremente y no roza con nada.
- La caja está lejos de salpicaduras: no es estanca.

---

## 7. Primer arranque

Enchufa la fuente. Durante 3 segundos la pantalla enseña la comprobación del montaje:

```
Maceta v1.0
Bascula: OK
SHT45:   OK
Suelo 1: crudo 450
```

- **Bascula: FALLO** → revisa que el HX711 está bien enchufado y que cada cable de la célula está en el punto de su mismo color.
- **SHT45: FALLO** → revisa el cable del SHT45 (el orden de colores).
- **Suelo 1** debe dar un número que cambia al tocar el sensor con la mano mojada.
- **La pantalla no se enciende** → revisa el cable PANTALLA y el orden de sus pines.

Después aparece la pantalla de resumen. El **riego automático viene apagado** hasta que calibres la maceta.

### Cómo se maneja

| Botón | En las pantallas de datos | En el menú | Cambiando un número |
|---|---|---|---|
| **ARRIBA** | Pantalla anterior | Sube | Aumenta (mantén para ir rápido) |
| **ABAJO** | Pantalla siguiente | Baja | Disminuye (mantén para ir rápido) |
| **OK** | Entra en el menú | Elige | Guarda |

Las acciones importantes piden confirmación: **OK = hacerlo**, ARRIBA o ABAJO = cancelar.

---

## 8. Calibración (solo la primera vez)

Pulsa **OK** para entrar en el menú. Sigue los pasos en este orden. Cada paso confirma con un aviso en pantalla.

1. **Probar la bomba.** Menú → **Regar 1 dosis** → OK. La bomba funciona 1,5 segundos. Comprueba que el agua sale por el tubo.
2. **Tara.** Quita todo del plato de la báscula. Menú → **Tara (bascula vacia)** → OK. La pantalla debe marcar "Peso 0 g".
3. **Calibrar el peso.** Pon en el plato algo que hayas pesado en tu báscula de cocina (por ejemplo un vaso con 500 g de agua). Menú → **Calibrar con peso**, pon los gramos con ARRIBA/ABAJO y pulsa OK. Comprueba que el peso que marca la pantalla es el correcto. Quita el peso.
4. **Sensor de sustrato.** Con el sensor al aire y seco: Menú → **Suelo: al aire** → OK. Luego mételo en un vaso de agua hasta la línea blanca: Menú → **Suelo: en agua** → OK. Sécalo y clávalo en la maceta.
5. **Peso SECO.** Pon la maceta con la planta en el plato **cuando el sustrato está seco** (cuando normalmente la regarías). Menú → **Guardar peso SECO** → OK.
6. **Peso MOJADO.** Riégala a fondo como lo harías a mano, deja que escurra **15 minutos**, vuelve a ponerla en el plato y: Menú → **Guardar peso MOJADO** → OK.
7. **Ajustar la dosis.** Menú → **Regar 1 dosis**. Al minuto, la pantalla RIEGO (2/3) enseña "Ultima dosis: +25 g" (lo que ha subido el peso). Pon ese número en Menú → **Gramos por dosis**. Si es demasiada agua, baja **Dosis (ms)** (1000 ms = 1 segundo).
8. **Encender el riego automático.** Menú → **Riego auto** → OK, hasta que ponga **SI**.

Los ajustes se guardan aunque se desenchufe la maceta.

---

## 9. Cómo riega

- El **% de agua** se calcula con el peso: 0 % es el peso SECO y 100 % el peso MOJADO.
- Cuando el agua lleva **30 minutos** por debajo del **Umbral** (15 % de serie), la maceta da una dosis.
- Al minuto comprueba en la báscula que el peso ha subido. Después espera **15 minutos** a que escurra y, si aún le falta agua, da otra dosis (como máximo **3 dosis** por riego).
- Entre dos riegos automáticos pasan como mínimo **24 horas** (se cambia en *Horas entre riegos*).
- Si **mueves la maceta** o la riegas a mano, el riego automático espera 30 minutos para que el peso se estabilice.
- El sensor de sustrato y el de aire **solo informan**: la decisión de regar se toma por peso.

### Seguridad

La bomba **nunca** funciona más de 10 segundos seguidos. La maceta se **bloquea** (para la bomba y pone el aviso arriba en negro) si:

| Aviso | Qué pasa | Qué hacer |
|---|---|---|
| **El agua no llega** | Ha regado y el peso no ha subido | Llena el depósito, revisa el tubo y la bomba |
| **Bascula sin datos** | La báscula ha dejado de responder mientras regaba | Revisa el HX711 y el cable de la célula |
| **Bomba >10 s** | La bomba estuvo demasiado tiempo encendida | Revisa los ajustes de *Dosis (ms)* |

Cuando lo hayas solucionado: Menú → **Desbloquear** → OK.

---

## 10. Las pantallas

Cambias de pantalla con ARRIBA y ABAJO. La pantalla se apaga sola a los 5 minutos sin tocarla (alarga su vida); el primer toque solo la enciende.

| Pantalla | Qué enseña |
|---|---|
| **1/3 RESUMEN** | % de agua (grande), peso, temperatura y humedad del aire, humedad del sustrato |
| **2/3 RIEGO** | Riego automático SI/NO, estado, umbral y dosis, si pide agua, lo que subió la última dosis |
| **3/3 SENSORES** | Lectura cruda del sustrato, pesos seco y mojado guardados, si el SHT45 y la báscula responden |

Mientras riega, el título aparece en negro sobre blanco con la palabra **REGANDO**.

### Todo el menú

| Opción | Qué hace |
|---|---|
| Volver | Vuelve a las pantallas de datos |
| Regar 1 dosis | Riega una vez a mano (para probar) |
| Riego auto | Enciende o apaga el riego automático |
| Tara (bascula vacia) | Pone la báscula a cero |
| Calibrar con peso | Ajusta la báscula con un peso conocido |
| Guardar peso SECO / MOJADO | Guarda los límites del % de agua |
| Suelo: al aire / en agua | Calibra el sensor de sustrato |
| Dosis (ms) | Cuánto tiempo funciona la bomba en cada dosis |
| Gramos por dosis | Cuánta agua debería aportar cada dosis |
| Umbral riego % | Por debajo de este % de agua, riega |
| Horas entre riegos | Tiempo mínimo entre dos riegos automáticos |
| Desbloquear | Quita un bloqueo de seguridad |
| Borrar ajustes | Vuelve a los ajustes de fábrica (hay que calibrar otra vez) |

---

## 11. Problemas frecuentes

| Problema | Solución |
|---|---|
| La pantalla no enciende | Revisa el cable PANTALLA. Si sigue sin verse, en el programa cambia `DIR_PANTALLA` de `0x3C` a `0x3D` y vuelve a subirlo |
| Un botón no responde | Revisa su cable (J9, J10 u J11) y que la cara táctil está pegada a la tapa |
| El peso sale negativo o al revés | Repite la **Tara** y **Calibrar con peso**; el programa corrige solo el sentido |
| El peso cambia solo | El plato roza con algo o hay corrientes de aire fuertes |
| "Sin calibrar" en el resumen | Faltan los pasos 5 y 6 de la calibración |
| "Calibra antes" al encender el riego | Faltan el peso SECO y el MOJADO |
| La bomba no arranca | Revisa la polaridad del cable de la bomba y que la fuente está enchufada |

Para ver todo lo que mide la maceta, enchúfala al ordenador por USB, abre el **Monitor Serie** del Arduino IDE a **115200** baudios y verás una línea cada 2 segundos.

---

## Para el técnico

- Placa: Arduino Nano (ATmega328P) o Nano ESP32. Librería: U8g2. La báscula (HX711) y el SHT45 se leen sin librería.
- Pines: SUELO 1 A0, HX711 DAT D2 / CLK D3, botones TTP223 ARRIBA D4 / ABAJO D5 / OK D6 (HIGH al tocar), bomba D9 (MOSFET Q1), I2C A4/A5 (OLED 0x3C, SHT45 0x44). Boyas D7/D8 sin usar.
- Ajustes guardados en EEPROM. Si se cambia la estructura `Ajustes`, cambia `MARCA_AJUSTES` para que cargue los de fábrica.
- Basado en la PCB v0.3, la *Guía de montaje v0.3* y el firmware v0.2 (sin wifi ni boyas).
