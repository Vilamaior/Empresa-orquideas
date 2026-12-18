// ============================================================
//  PRUEBA DE PANTALLA + BOMBA + SUELO 1 + BOTONES · Maceta inteligente v0.3
//  Placa: Arduino Nano normal (ATmega328P). También vale para
//  el Nano ESP32 (mismos pines).
//
//  Qué hace:
//   - Bomba encendida 2 segundos, apagada 5 segundos, y repite.
//   - En la pantalla: "BOMBA ACTIVA" o "BOMBA PARADA", con los
//     segundos que faltan para el cambio y el número de ciclos.
//   - Lee el sensor de humedad SUELO 1 y muestra el valor crudo
//     y el porcentaje (0 % = seco, 100 % = en agua).
//   - Los 3 botones táctiles funcionan:
//       ARRIBA -> +0,5 s de bomba encendida (máximo 10 s)
//       ABAJO  -> -0,5 s de bomba encendida (mínimo 0,5 s)
//       OK     -> PAUSA (bomba apagada) / sigue el ciclo
//     Al tocar uno, su nombre sale 1 segundo en la última línea
//     de la pantalla y en el Monitor Serie.
//   - En el Monitor Serie (115200) avisa de cada cambio y
//     escribe la lectura del suelo cada segundo.
//
//  Conexiones:
//   - Pantalla OLED SH1106 por I2C: SDA = A4, SCL = A5.
//   - Bomba: pin D9 -> puerta del MOSFET Q1 de la placa
//     (conector BOMBA, J12). La bomba va a 12 V.
//     Fuera de la placa: D9 a un módulo MOSFET o relé, NUNCA
//     la bomba directa al pin del Arduino.
//   - Sensor SUELO 1: conector SUELO 1 (J2) -> pin A0.
//     Cable: AOUT -> pin 1, VCC -> pin 2, GND -> pin 3.
//     Fuera de la placa: AOUT a A0, VCC a 3,3 V (o 5 V), GND a GND.
//   - Botones táctiles TTP223 (dan HIGH mientras se tocan):
//       ARRIBA -> D4 (conector J9)
//       ABAJO  -> D5 (conector J10)
//       OK     -> D6 (conector J11)
//     Cable de cada uno: pin 1 GND, pin 2 señal (I/O), pin 3 VCC (3,3 V).
//     Fuera de la placa: I/O al pin, VCC a 3,3 V (o 5 V), GND a GND.
//     (Pines sacados de la Guía de montaje v0.3 y del firmware v0.2.)
//
//  CALIBRAR EL SUELO (2 minutos):
//   1. Sensor seco, al aire: mira el valor "crudo" en el Monitor
//      Serie y ponlo en SUELO_SECO.
//   2. Sensor metido en un vaso de agua hasta la línea blanca:
//      pon ese valor en SUELO_MOJADO.
//   3. Vuelve a cargar el programa.
//
//  Librería: "U8g2" de oliver.
// ============================================================

#include <Arduino.h>
#include <Wire.h>
#include <U8g2lib.h>

// Pantalla SH1106 en modo "página" (_1_) para que quepa en la RAM del Nano
U8G2_SH1106_128X64_NONAME_1_HW_I2C oled(U8G2_R0, U8X8_PIN_NONE);
const uint8_t DIRECCION_PANTALLA = 0x3C;   // Si no se ve nada, prueba 0x3D

// ---- Ajustes de la prueba ----
const int PIN_BOMBA = 9;                   // D9: puerta del MOSFET de la bomba
unsigned long tiempoOn = 2000;             // Bomba encendida: 2 s (se cambia con ARRIBA/ABAJO)
const unsigned long TIEMPO_OFF = 5000;     // Bomba apagada: 5 s
const unsigned long PASO_ON  = 500;        // Cada toque cambia 0,5 s
const unsigned long ON_MIN   = 500;        // Mínimo 0,5 s
const unsigned long ON_MAX   = 10000;      // Máximo 10 s (tope de seguridad, como el firmware v0.2)

// ---- Botones táctiles TTP223 ----
const int PIN_BTN_ARRIBA = 4;              // D4
const int PIN_BTN_ABAJO  = 5;              // D5
const int PIN_BTN_OK     = 6;              // D6
const unsigned long ANTIRREBOTE_MS = 30;   // Ignora cambios más cortos que esto
enum Tecla { T_NINGUNA, T_ARRIBA, T_ABAJO, T_OK };
Tecla ultimaTecla = T_NINGUNA;             // Para enseñarla en pantalla
unsigned long tUltimaTecla = 0;

// ---- Sensor de sustrato SUELO 1 ----
const int PIN_SUELO1 = A0;
#if defined(ARDUINO_ARCH_ESP32)
const int SUELO_SECO   = 2600;             // Valor al aire (Nano ESP32, escala 0-4095). CALIBRAR
const int SUELO_MOJADO = 1200;             // Valor en agua. CALIBRAR
#else
const int SUELO_SECO   = 456;              // Valor al aire (Nano normal, escala 0-1023). CALIBRAR
const int SUELO_MOJADO = 118;              // Valor en agua. CALIBRAR
#endif
int sueloCrudo = 0;                        // Última lectura (media de 10)
int sueloPorc  = 0;                        // 0 % seco, 100 % mojado

bool bombaActiva = false;
bool enPausa = false;                      // OK pone o quita la pausa
unsigned long inicioFase = 0;              // Momento en que empezó la fase actual
unsigned long ciclos = 0;                  // Veces que ha arrancado la bomba

void ponerBomba(bool encender) {
  bombaActiva = encender;
  digitalWrite(PIN_BOMBA, encender ? HIGH : LOW);   // HIGH abre el MOSFET y arranca la bomba
  inicioFase = millis();
  if (encender) ciclos++;
  Serial.println(encender ? "Bomba ACTIVA" : "Bomba PARADA");
}

// Devuelve el botón que se acaba de tocar (una vez por toque) o T_NINGUNA.
// Llamar en cada vuelta de loop().
Tecla leerTecla() {
  const int pines[3] = {PIN_BTN_ARRIBA, PIN_BTN_ABAJO, PIN_BTN_OK};
  const Tecla teclas[3] = {T_ARRIBA, T_ABAJO, T_OK};
  static bool estable[3] = {false, false, false};   // true = se está tocando
  static bool lecturaAnt[3] = {false, false, false};
  static unsigned long tCambio[3] = {0, 0, 0};

  Tecla t = T_NINGUNA;
  for (int i = 0; i < 3; i++) {
    bool lectura = digitalRead(pines[i]) == HIGH;    // TTP223: HIGH = tocado
    if (lectura != lecturaAnt[i]) { lecturaAnt[i] = lectura; tCambio[i] = millis(); }
    if (millis() - tCambio[i] >= ANTIRREBOTE_MS && lectura != estable[i]) {
      estable[i] = lectura;
      if (estable[i] && t == T_NINGUNA) t = teclas[i];   // Solo cuenta el momento de tocar
    }
  }
  return t;
}

const char* nombreTecla(Tecla t) {
  switch (t) {
    case T_ARRIBA: return "ARRIBA";
    case T_ABAJO:  return "ABAJO";
    case T_OK:     return "OK";
    default:       return "";
  }
}

void manejarBotones() {
  Tecla t = leerTecla();
  if (t == T_NINGUNA) return;
  ultimaTecla = t;
  tUltimaTecla = millis();

  switch (t) {
    case T_ARRIBA:
      if (tiempoOn + PASO_ON <= ON_MAX) tiempoOn += PASO_ON;
      break;
    case T_ABAJO:
      if (tiempoOn - PASO_ON >= ON_MIN) tiempoOn -= PASO_ON;
      break;
    case T_OK:
      enPausa = !enPausa;
      if (enPausa) ponerBomba(false);      // Al pausar, bomba apagada siempre
      else inicioFase = millis();          // Al seguir, empieza con 5 s de bomba parada
      break;
    default:
      break;
  }

  Serial.print("Boton ");
  Serial.print(nombreTecla(t));
  Serial.print("  ->  bomba ON ");
  Serial.print(tiempoOn);
  Serial.print(" ms");
  Serial.println(enPausa ? "  (PAUSA)" : "");
}

void leerSuelo() {
  long suma = 0;
  for (int i = 0; i < 10; i++) { suma += analogRead(PIN_SUELO1); delay(2); }  // Media de 10 lecturas
  sueloCrudo = suma / 10;
  // Este sensor da MÁS valor cuanto más SECO está: se invierte al pasar a %
  long p = (long)(SUELO_SECO - sueloCrudo) * 100 / (SUELO_SECO - SUELO_MOJADO);
  sueloPorc = constrain(p, 0, 100);
}

void dibujarPantalla() {
  unsigned long duracion = bombaActiva ? tiempoOn : TIEMPO_OFF;
  unsigned long pasado = millis() - inicioFase;
  unsigned long faltan = (pasado < duracion) ? (duracion - pasado + 999) / 1000 : 0;  // Segundos que faltan, redondeado arriba

  char linea1[22], linea2[22], linea3[22];
  snprintf(linea1, sizeof(linea1), "Suelo1 %d%% (%d)", sueloPorc, sueloCrudo);
  // Sin decimales en snprintf (el Nano normal no los imprime): se monta a mano
  snprintf(linea2, sizeof(linea2), "ON %lu.%lus OFF %lus", tiempoOn / 1000, (tiempoOn % 1000) / 100, TIEMPO_OFF / 1000);
  if (ultimaTecla != T_NINGUNA && millis() - tUltimaTecla < 1000)
    snprintf(linea3, sizeof(linea3), "Tocado: %s", nombreTecla(ultimaTecla));   // 1 s tras tocar
  else if (enPausa) snprintf(linea3, sizeof(linea3), "PAUSA  OK=seguir");
  else         snprintf(linea3, sizeof(linea3), "Cambia %lus Ciclo %lu", faltan, ciclos);

  oled.firstPage();
  do {
    oled.drawFrame(0, 0, 128, 64);
    oled.setFont(u8g2_font_ncenB12_tr);
    if (bombaActiva) {
      oled.drawBox(2, 2, 124, 24);                  // Fondo blanco cuando está activa
      oled.setDrawColor(0);                          // Texto en negro sobre blanco
      oled.drawStr(6, 20, "BOMBA ACTIVA");
      oled.setDrawColor(1);
    } else {
      oled.drawStr(6, 20, enPausa ? "EN PAUSA" : "BOMBA PARADA");
    }
    oled.setFont(u8g2_font_6x10_tr);
    oled.drawStr(6, 37, linea1);
    oled.drawStr(6, 48, linea2);
    oled.drawStr(6, 60, linea3);
  } while (oled.nextPage());
}

void setup() {
  pinMode(PIN_BOMBA, OUTPUT);
  digitalWrite(PIN_BOMBA, LOW);              // Bomba apagada al arrancar, siempre

  pinMode(PIN_BTN_ARRIBA, INPUT);            // TTP223: el módulo ya da HIGH/LOW, sin pull-up
  pinMode(PIN_BTN_ABAJO,  INPUT);
  pinMode(PIN_BTN_OK,     INPUT);

  Serial.begin(115200);
  delay(500);
  Serial.println("=== Prueba de pantalla, bomba y botones ===");

#if defined(ARDUINO_ARCH_ESP32)
  analogReadResolution(12);                  // Nano ESP32: lecturas de 0 a 4095
#endif
  Wire.begin();
  oled.setI2CAddress(DIRECCION_PANTALLA * 2);
  oled.begin();
  oled.setContrast(200);

  ponerBomba(false);                         // Empieza con la bomba parada
}

void loop() {
  manejarBotones();

  if (!enPausa) {
    unsigned long duracion = bombaActiva ? tiempoOn : TIEMPO_OFF;
    if (millis() - inicioFase >= duracion) {   // Se acabó la fase: cambiar
      ponerBomba(!bombaActiva);
    }
  }
  leerSuelo();

  static unsigned long ultimoAviso = 0;      // Lectura del suelo al Monitor Serie cada segundo
  if (millis() - ultimoAviso >= 1000) {
    ultimoAviso = millis();
    Serial.print("Suelo 1 crudo: ");
    Serial.print(sueloCrudo);
    Serial.print("  ->  ");
    Serial.print(sueloPorc);
    Serial.println(" %");
  }

  // Se redibuja cada 100 ms, pero sin delay() para no perder toques
  static unsigned long ultimoDibujo = 0;
  if (millis() - ultimoDibujo >= 100) {
    ultimoDibujo = millis();
    dibujarPantalla();
  }
}
