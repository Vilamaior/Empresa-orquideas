// ============================================================
//  MACETA INTELIGENTE · PROGRAMA DEL KIT  (v1.0)
//  cuidandoorquideas
//
//  Placa: Arduino Nano (ATmega328P). También vale para el
//  Arduino Nano ESP32 (mismos pines).
//
//  Qué hace:
//   - Pesa la maceta (báscula: célula de carga + HX711) y calcula
//     cuánta agua le queda a la planta (0 % = seca, 100 % = recién
//     regada), según los pesos SECO y MOJADO que guardas tú.
//   - Lee la temperatura y la humedad del aire (sensor SHT45).
//   - Lee la humedad del sustrato con el sensor SUELO 1
//     (solo informativo: en corteza de orquídea mide regular).
//   - Riega sola con la bomba cuando el agua baja del umbral,
//     a dosis cortas, y comprueba con la báscula que el agua
//     ha llegado. Si no llega (depósito vacío, tubo suelto...),
//     para la bomba y se bloquea por seguridad.
//   - Todo se ve en la pantalla y se maneja con 3 botones táctiles:
//       ARRIBA / ABAJO : cambian de pantalla, mueven el menú
//                        o cambian un número (mantener = rápido)
//       OK             : entra en el menú, acepta y guarda
//   - Guarda los ajustes aunque se desenchufe.
//   - En el Monitor Serie (115200 baudios) escribe todas las
//     lecturas cada 2 segundos (útil para revisar el montaje).
//
//  Riego automático APAGADO de fábrica: se enciende desde el
//  menú cuando la maceta está calibrada (ver instrucciones).
//
//  Conexiones (placa de la maceta v0.3):
//   - Pantalla OLED SH1106 (J8) ......... I2C: SDA A4, SCL A5
//   - Sensor SHT45 (J7) ................. I2C: SDA A4, SCL A5 (dirección 0x44)
//   - Báscula HX711 (U2, célula en J6) .. DAT D2, CLK D3
//   - Botones TTP223 ARRIBA/ABAJO/OK .... D4 (J9), D5 (J10), D6 (J11)
//   - Bomba 12 V (J12) .................. D9 -> MOSFET Q1
//   - Sensor SUELO 1 (J2) ............... A0
//   Las boyas (J13, J14) no se usan en este kit.
//
//  Librería necesaria: solo "U8g2" de oliver (olikraus).
//  La báscula y el SHT45 se leen sin librería, para que no
//  haya que instalar nada más.
//
//  Cómo está ordenado el programa (cada función lleva encima
//  un comentario que explica qué hace):
//   1. Pines             7. Lecturas (suelo, todos los sensores, % de agua)
//   2. Tiempos y límites 8. Riego (bomba, avisos, bloqueo, estados)
//   3. Ajustes guardados 9. Botones táctiles
//   4. Variables         10. Menú
//   5. Báscula HX711     11. Pantalla
//   6. Sensor SHT45      12. Monitor Serie
//                        13. setup() y loop()
// ============================================================

#include <Arduino.h>
#include <Wire.h>
#include <EEPROM.h>
#include <U8g2lib.h>

// Los textos fijos van en la memoria de programa (PSTR / F) porque la RAM del Nano
// es solo de 2 KB.
//
// copiaP: copia un texto guardado en la memoria de programa a la RAM,
// para poder escribirlo en la pantalla.
//   buf = dónde se copia, p = texto original, n = tamaño máximo.
void copiaP(char* buf, const char* p, size_t n) { strncpy_P(buf, p, n - 1); buf[n - 1] = 0; }

// ------------------------------------------------------------
// 1. PINES
// ------------------------------------------------------------
const int PIN_SUELO1     = A0;   // Sensor de sustrato SUELO 1
const int PIN_HX_DAT     = 2;    // HX711: datos (DAT / DOUT)
const int PIN_HX_CLK     = 3;    // HX711: reloj (CLK / SCK)
const int PIN_BTN_ARRIBA = 4;    // Botón táctil ARRIBA
const int PIN_BTN_ABAJO  = 5;    // Botón táctil ABAJO
const int PIN_BTN_OK     = 6;    // Botón táctil OK
const int PIN_BOMBA      = 9;    // Puerta del MOSFET de la bomba

const uint8_t DIR_PANTALLA = 0x3C;   // Si la pantalla no enciende, prueba 0x3D
const uint8_t DIR_SHT45    = 0x44;   // SHT40 / SHT41 / SHT45 usan la misma

// ------------------------------------------------------------
// 2. TIEMPOS Y LÍMITES DE SEGURIDAD
// ------------------------------------------------------------
const unsigned long MEDIDA_MS       = 2000;            // Lectura de sensores cada 2 s
const unsigned long VERIFICAR_MS    = 60UL * 1000;     // Espera tras regar antes de pesar (1 min)
const unsigned long ESCURRIR_MS     = 15UL * 60 * 1000;// Espera entre dosis (15 min)
const unsigned long BOMBA_MAX_MS    = 10UL * 1000;     // La bomba NUNCA más de 10 s seguidos
const unsigned long PANTALLA_OFF_MS = 5UL * 60 * 1000; // Pantalla se apaga tras 5 min sin tocar
const unsigned long MOVIDA_MS       = 30UL * 60 * 1000;// Tras mover la maceta, 30 min sin riego auto
const int  LECTURAS_PARA_REGAR      = 900;             // 900 x 2 s = 30 min seguidos bajo el umbral
const long SALTO_MOVIDA_G           = 150;             // Salto de peso que indica maceta movida
const int  NO_DATO                  = -32000;          // Marca de "sin dato"

// ------------------------------------------------------------
// 3. AJUSTES GUARDADOS (se cambian desde el menú)
// ------------------------------------------------------------
const uint16_t MARCA_AJUSTES = 0x4B31;   // Cambia si cambian los ajustes: obliga a recargar los de fábrica

struct Ajustes {
  uint16_t marca;
  long  tara;          // Lectura del HX711 con la báscula vacía
  float factor;        // Cuentas del HX711 por gramo
  long  pesoSeco;      // g: maceta cuando ya pide agua
  long  pesoMojado;    // g: maceta regada a fondo y escurrida
  uint8_t autoRiego;   // 1 = riego automático encendido
  int   dosisMs;       // Duración de cada dosis de bomba (ms)
  int   gDosis;        // Gramos que debería aportar cada dosis
  uint8_t umbral;      // % de agua por debajo del cual se riega
  uint8_t rearme;      // % de agua al que se da por regada
  uint8_t maxDosis;    // Máximo de dosis por riego
  uint8_t horasCiclo;  // Horas mínimas entre dos riegos automáticos
  int   sueloSeco;     // Lectura cruda del sensor al aire
  int   sueloMojado;   // Lectura cruda del sensor en agua
} cfg;

// ajustesFabrica: pone todos los ajustes con sus valores de fábrica
// (sin calibrar y con el riego automático apagado).
// Se usa la primera vez que se enciende y con "Borrar ajustes".
void ajustesFabrica() {
  cfg.marca      = MARCA_AJUSTES;
  cfg.tara       = 0;
  cfg.factor     = 420.0;
  cfg.pesoSeco   = 0;
  cfg.pesoMojado = 0;
  cfg.autoRiego  = 0;          // Apagado hasta calibrar
  cfg.dosisMs    = 1500;       // Bomba potente: dosis corta
  cfg.gDosis     = 25;
  cfg.umbral     = 15;
  cfg.rearme     = 60;
  cfg.maxDosis   = 3;
  cfg.horasCiclo = 24;
#if defined(ARDUINO_ARCH_ESP32)
  cfg.sueloSeco = 2600; cfg.sueloMojado = 1200;   // Escala 0-4095
#else
  cfg.sueloSeco = 456;  cfg.sueloMojado = 118;    // Escala 0-1023
#endif
}

// guardar: guarda los ajustes en la EEPROM (memoria que no se borra
// al desenchufar). Se llama cada vez que cambias algo en el menú.
void guardar() {
  EEPROM.put(0, cfg);
#if defined(ARDUINO_ARCH_ESP32)
  EEPROM.commit();
#endif
}

// cargar: lee los ajustes guardados al encender. Si no hay ajustes
// válidos (primera vez), carga los de fábrica y los guarda.
void cargar() {
#if defined(ARDUINO_ARCH_ESP32)
  EEPROM.begin(sizeof(Ajustes) + 8);
#endif
  EEPROM.get(0, cfg);
  if (cfg.marca != MARCA_AJUSTES) {   // Primera vez (o ajustes de otro programa)
    ajustesFabrica();
    guardar();
  }
}

// ------------------------------------------------------------
// 4. ESTADO
// ------------------------------------------------------------
U8G2_SH1106_128X64_NONAME_1_HW_I2C oled(U8G2_R0, U8X8_PIN_NONE);  // Modo página: cabe en el Nano

enum Estado { VIGILANCIA, REGANDO, VERIFICANDO, ESCURRIENDO, BLOQUEADO };
enum Tecla  { T_NINGUNA, T_ARRIBA, T_ABAJO, T_OK };
enum Modo   { PAGINAS, MENU, EDITAR, CONFIRMAR };
// leerTecla: mira los 3 botones táctiles y devuelve el que se acaba de
// tocar (una vez por toque). Al cambiar un número, mantener ARRIBA
// o ABAJO lo repite rápido.
Tecla leerTecla();                 // Prototipo aquí: el IDE lo pondría antes del enum y fallaría

Estado estado = VIGILANCIA;
Modo   modo   = PAGINAS;

long peso = 0, pesoPrevio = 0;      // g
bool basculaOK = false;
bool hayPesoPrevio = false;
int  temp10 = NO_DATO;              // Temperatura en décimas de °C
int  hr     = NO_DATO;              // Humedad del aire (%)
int  sueloCrudo = 0, sueloPorc = 0;
bool pesoMovido = false;
unsigned long tMovido = 0;

bool avisoRiego = false;            // Lleva 30 min bajo el umbral
int  lecturasBajas = 0;
bool dosisManual = false;           // La dosis en curso es "Regar 1 dosis"
int  dosisHechas = 0;
long pesoAntesDosis = 0;
long ultimaSubida = NO_DATO;        // g que subió la última dosis
bool hayCicloPrevio = false;
unsigned long tUltimoCiclo = 0, tEstado = 0, tBombaOn = 0;
bool bombaEncendida = false;
const char* motivoBloqueo = nullptr;    // Texto en PROGMEM

unsigned long tMedida = 0, tUltimoToque = 0, tDibujo = 0;
bool pantallaApagada = false;
const char* mensaje = nullptr;      // Aviso que sale 2 s a pantalla completa (texto en PROGMEM)
unsigned long tMensaje = 0;

int pagina = 0;
const int N_PAGINAS = 3;
int opcion = 0;
int valorEdit = 0, pasoEdit = 1, minEdit = 0, maxEdit = 100;
int opcionPendiente = -1;

// ------------------------------------------------------------
// 5. BÁSCULA (HX711, leída sin librería)
// ------------------------------------------------------------
const uint8_t HX_N = 8;             // Media de las últimas 8 lecturas (0,8 s)
long hxMuestras[HX_N];
uint8_t hxCuenta = 0, hxPos = 0;
unsigned long tUltimaMuestra = 0;

// leerHX711: lee un dato de la báscula si el HX711 tiene uno listo.
// No espera nunca: si no hay dato, sale enseguida para no frenar
// los botones. Guarda las 8 últimas lecturas para hacer la media.
// Se llama en cada vuelta de loop().
void leerHX711() {
  if (digitalRead(PIN_HX_DAT) != LOW) return;   // Aún no hay dato
  long v = 0;
  noInterrupts();                               // El HX711 se apaga si el reloj se queda alto > 60 µs
  for (uint8_t i = 0; i < 24; i++) {
    digitalWrite(PIN_HX_CLK, HIGH); delayMicroseconds(1);
    v = (v << 1) | (digitalRead(PIN_HX_DAT) == HIGH ? 1 : 0);
    digitalWrite(PIN_HX_CLK, LOW);  delayMicroseconds(1);
  }
  digitalWrite(PIN_HX_CLK, HIGH); delayMicroseconds(1);   // Pulso 25: canal A, ganancia 128
  digitalWrite(PIN_HX_CLK, LOW);  delayMicroseconds(1);
  interrupts();
  if (v & 0x800000L) v |= 0xFF000000L;          // Número negativo (24 bits con signo)
  hxMuestras[hxPos] = v;
  hxPos = (hxPos + 1) % HX_N;
  if (hxCuenta < HX_N) hxCuenta++;
  tUltimaMuestra = millis();
}

// hxMedia: devuelve la media de las últimas 8 lecturas de la báscula,
// en "cuentas" del HX711 (todavía no son gramos).
long hxMedia() {
  if (hxCuenta == 0) return 0;
  long s = 0;                                   // 8 x 24 bits cabe en un long
  for (uint8_t i = 0; i < hxCuenta; i++) s += hxMuestras[i];
  return s / hxCuenta;
}

// ------------------------------------------------------------
// 6. SENSOR DEL AIRE SHT45 (leído sin librería)
// ------------------------------------------------------------
// crc8: calcula el código de comprobación que manda el SHT45 con cada
// dato. Si no coincide, el dato ha llegado mal y se descarta.
uint8_t crc8(const uint8_t* d, uint8_t n) {
  uint8_t c = 0xFF;
  for (uint8_t i = 0; i < n; i++) {
    c ^= d[i];
    for (uint8_t b = 0; b < 8; b++) c = (c & 0x80) ? (c << 1) ^ 0x31 : (c << 1);
  }
  return c;
}

// leerSHT45: pide una medida al sensor de aire SHT45 y guarda la
// temperatura (en décimas de grado) y la humedad del aire (%).
// Devuelve false si el sensor no responde o el dato llega mal.
bool leerSHT45() {
  Wire.beginTransmission(DIR_SHT45);
  Wire.write(0xFD);                             // Medida de alta precisión
  if (Wire.endTransmission() != 0) return false;
  delay(10);
  if (Wire.requestFrom(DIR_SHT45, (uint8_t)6) != 6) return false;
  uint8_t b[6];
  for (uint8_t i = 0; i < 6; i++) b[i] = Wire.read();
  if (crc8(b, 2) != b[2] || crc8(b + 3, 2) != b[5]) return false;
  unsigned long rt = ((unsigned long)b[0] << 8) | b[1];
  unsigned long rh = ((unsigned long)b[3] << 8) | b[4];
  temp10 = (int)(-450L + (long)(1750UL * rt / 65535UL));
  hr     = constrain((int)(-6L + (long)(125UL * rh / 65535UL)), 0, 100);
  return true;
}

// ------------------------------------------------------------
// 7. LECTURAS
// ------------------------------------------------------------
// leerSuelo: lee el sensor de sustrato SUELO 1 (media de 10 lecturas)
// y lo pasa a % con la calibración: 0 % = al aire, 100 % = en agua.
void leerSuelo() {
  long suma = 0;
  for (int i = 0; i < 10; i++) { suma += analogRead(PIN_SUELO1); delay(2); }
  sueloCrudo = suma / 10;
  int rango = cfg.sueloSeco - cfg.sueloMojado;
  if (rango == 0) { sueloPorc = 0; return; }
  long p = (long)(cfg.sueloSeco - sueloCrudo) * 100 / rango;   // Más crudo = más seco
  sueloPorc = constrain(p, 0, 100);
}

// leerSensores: lee todos los sensores (báscula, aire y sustrato).
// Pasa la báscula a gramos y detecta si alguien ha movido la maceta
// (un salto de más de 150 g sin estar regando). Se llama cada 2 s.
void leerSensores() {
  // Báscula
  basculaOK = hxCuenta > 0 && millis() - tUltimaMuestra < 1000;
  if (basculaOK) {
    pesoPrevio = peso;
    peso = lround((hxMedia() - cfg.tara) / cfg.factor);
    if (hayPesoPrevio && labs(peso - pesoPrevio) > SALTO_MOVIDA_G && estado == VIGILANCIA) {
      pesoMovido = true;                       // Alguien ha movido o regado la maceta a mano
      tMovido = millis();
    }
    hayPesoPrevio = true;
  }
  if (pesoMovido && millis() - tMovido > MOVIDA_MS) pesoMovido = false;

  // Aire
  if (!leerSHT45()) { temp10 = NO_DATO; hr = NO_DATO; }

  // Sustrato
  leerSuelo();
}

// calibrada: dice si ya se han guardado el peso SECO y el MOJADO
// (con al menos 20 g de diferencia). Sin eso no se puede calcular
// el % de agua ni encender el riego automático.
bool calibrada() { return cfg.pesoMojado - cfg.pesoSeco >= 20; }

// indiceAgua: calcula el % de agua de la maceta por su peso.
// 0 % = peso SECO, 100 % = peso MOJADO. Devuelve NO_DATO si la
// báscula no responde o la maceta no está calibrada.
int indiceAgua() {                             // % de agua por peso
  if (!basculaOK || !calibrada()) return NO_DATO;
  long i = 100L * (peso - cfg.pesoSeco) / (cfg.pesoMojado - cfg.pesoSeco);
  return constrain(i, -20, 130);
}

// ------------------------------------------------------------
// 8. RIEGO
// ------------------------------------------------------------
// bomba: enciende (true) o apaga (false) la bomba y apunta cuándo
// se encendió, para el tope de seguridad de 10 s.
void bomba(bool on) {
  digitalWrite(PIN_BOMBA, on ? HIGH : LOW);    // HIGH abre el MOSFET y la bomba arranca
  bombaEncendida = on;
  if (on) tBombaOn = millis();
}

// avisar: enseña un aviso en la pantalla durante 2 segundos
// (y lo escribe en el Monitor Serie). Enciende la pantalla si estaba apagada.
void avisar(const char* txt) {
  mensaje = txt;
  tMensaje = millis();
  tUltimoToque = millis();                     // Enciende la pantalla para que se vea
  Serial.print(F(">> "));
  Serial.println((const __FlashStringHelper*)txt);
}

// bloquear: apaga la bomba y deja la maceta BLOQUEADA por seguridad,
// con el motivo. Solo se sale con Menú > Desbloquear.
void bloquear(const char* motivo) {
  bomba(false);
  estado = BLOQUEADO;
  tEstado = millis();
  motivoBloqueo = motivo;
  avisar(motivo);
}

// nombreEstado: devuelve el nombre del estado del riego para la
// pantalla (Vigilando, REGANDO, Comprobando, Escurriendo, BLOQUEADA).
const char* nombreEstado() {
  switch (estado) {
    case VIGILANCIA:  return PSTR("Vigilando");
    case REGANDO:     return PSTR("REGANDO");
    case VERIFICANDO: return PSTR("Comprobando");
    case ESCURRIENDO: return PSTR("Escurriendo");
    case BLOQUEADO:   return PSTR("BLOQUEADA");
  }
  return PSTR("?");
}

// evaluarAviso: decide si la planta pide agua. Cuenta cuántas lecturas
// seguidas está el % de agua por debajo del umbral; tras 30 min,
// activa el aviso de riego. El aviso se quita al superar el 60 %.
void evaluarAviso() {
  int i = indiceAgua();
  if (i == NO_DATO || pesoMovido) return;
  if (i <= cfg.umbral) { if (lecturasBajas < LECTURAS_PARA_REGAR) lecturasBajas++; }
  else lecturasBajas = 0;
  if (!avisoRiego && lecturasBajas >= LECTURAS_PARA_REGAR) avisoRiego = true;
  if (avisoRiego && i >= cfg.rearme) avisoRiego = false;
}

// puedeRegarAuto: dice si el riego automático puede funcionar ahora:
// está encendido, la báscula responde, la maceta no se ha movido
// y está calibrada.
bool puedeRegarAuto() {
  return cfg.autoRiego && basculaOK && !pesoMovido && indiceAgua() != NO_DATO;
}

// empezarDosis: arranca una dosis de riego. Apunta el peso de antes
// para comprobar luego que ha subido. manual = true si viene de
// Menú > Regar 1 dosis.
void empezarDosis(bool manual) {
  dosisManual = manual;
  pesoAntesDosis = peso;
  dosisHechas++;
  estado = REGANDO;
  tEstado = millis();
  bomba(true);
  Serial.println(manual ? F(">> Dosis manual") : F(">> Dosis automatica"));
}

// maquinaEstados: el "cerebro" del riego. Según el estado:
//   VIGILANCIA : espera a que la planta pida agua y empieza un riego
//   REGANDO    : apaga la bomba al acabar la dosis
//   VERIFICANDO: al minuto mira si el peso ha subido; si no, bloquea
//   ESCURRIENDO: espera 15 min y da otra dosis si aún falta agua
//   BLOQUEADO  : no hace nada hasta que lo desbloquees
// También vigila que la bomba nunca pase de 10 s seguidos.
void maquinaEstados() {
  unsigned long ahora = millis();
  if (bombaEncendida && ahora - tBombaOn > BOMBA_MAX_MS) { bloquear(PSTR("Bomba >10 s")); return; }

  switch (estado) {
    case VIGILANCIA: {
      bool cicloLibre = !hayCicloPrevio ||
                        ahora - tUltimoCiclo > (unsigned long)cfg.horasCiclo * 3600000UL;
      if (avisoRiego && cicloLibre && puedeRegarAuto()) {
        dosisHechas = 0;
        tUltimoCiclo = ahora; hayCicloPrevio = true;
        empezarDosis(false);
      }
      break;
    }
    case REGANDO:
      if (ahora - tEstado >= (unsigned long)cfg.dosisMs) {
        bomba(false);
        estado = VERIFICANDO; tEstado = ahora;
      }
      break;
    case VERIFICANDO:
      if (ahora - tEstado >= VERIFICAR_MS) {
        ultimaSubida = basculaOK ? peso - pesoAntesDosis : NO_DATO;
        Serial.print(F(">> Subida de peso: ")); Serial.print(ultimaSubida); Serial.println(F(" g"));
        if (dosisManual) {                     // Prueba a mano: solo informa
          estado = VIGILANCIA; tEstado = ahora;
          avisar(PSTR("Dosis hecha"));
        } else if (!basculaOK || ultimaSubida == NO_DATO || ultimaSubida * 10 < cfg.gDosis * 3) {
          bloquear(PSTR("El agua no llega"));        // Subió menos del 30 % de lo esperado
        } else {
          estado = ESCURRIENDO; tEstado = ahora;
        }
      }
      break;
    case ESCURRIENDO:
      if (ahora - tEstado >= ESCURRIR_MS) {
        int i = indiceAgua();
        if (i != NO_DATO && i < cfg.rearme && dosisHechas < cfg.maxDosis && puedeRegarAuto())
          empezarDosis(false);                 // Aún le falta agua: otra dosis
        else { estado = VIGILANCIA; tEstado = ahora; }
      }
      break;
    case BLOQUEADO:                            // Solo se sale con "Desbloquear"
      break;
  }
}

// ------------------------------------------------------------
// 9. BOTONES TÁCTILES (TTP223: HIGH mientras se toca)
// ------------------------------------------------------------
Tecla leerTecla() {
  const int pines[3]   = {PIN_BTN_ARRIBA, PIN_BTN_ABAJO, PIN_BTN_OK};
  const Tecla teclas[3] = {T_ARRIBA, T_ABAJO, T_OK};
  static bool antes[3] = {false, false, false};
  static unsigned long tRepetir = 0;
  Tecla t = T_NINGUNA;
  for (int i = 0; i < 3; i++) {
    bool ahora = digitalRead(pines[i]) == HIGH;
    if (ahora && !antes[i]) { t = teclas[i]; tRepetir = millis() + 500; }      // Toque nuevo
    else if (ahora && i < 2 && modo == EDITAR && (long)(millis() - tRepetir) >= 0) {
      t = teclas[i]; tRepetir = millis() + 120;                                 // Mantener = repetir
    }
    antes[i] = ahora;
  }
  return t;
}

// ------------------------------------------------------------
// 10. MENÚ
// ------------------------------------------------------------
enum OpMenu {
  OP_VOLVER, OP_REGAR, OP_AUTO, OP_TARA, OP_CALIBRAR, OP_SECO, OP_MOJADO,
  OP_SUELO_AIRE, OP_SUELO_AGUA, OP_DOSIS_MS, OP_DOSIS_G, OP_UMBRAL, OP_HORAS,
  OP_DESBLOQUEAR, OP_FABRICA, N_MENU
};
// Textos en la memoria de programa (PROGMEM) para no gastar RAM del Nano
const char MENU_TXT[N_MENU][21] PROGMEM = {
  "Volver",
  "Regar 1 dosis",
  "Riego auto",
  "Tara (bascula vacia)",
  "Calibrar con peso",
  "Guardar peso SECO",
  "Guardar peso MOJADO",
  "Suelo: al aire",
  "Suelo: en agua",
  "Dosis (ms)",
  "Gramos por dosis",
  "Umbral riego %",
  "Horas entre riegos",
  "Desbloquear",
  "Borrar ajustes"
};

// textoMenu: copia el texto de la opción i del menú a buf.
void textoMenu(int i, char* buf, size_t n) {
  strncpy_P(buf, MENU_TXT[i], n - 1);
  buf[n - 1] = 0;
}

// empezarEdicion: abre la pantalla para cambiar un número del menú,
// con su valor inicial, mínimo, máximo y cuánto cambia en cada toque.
void empezarEdicion(int op, int valor, int mn, int mx, int paso) {
  opcionPendiente = op; valorEdit = constrain(valor, mn, mx);
  minEdit = mn; maxEdit = mx; pasoEdit = paso;
  modo = EDITAR;
}

// ejecutar: hace la acción del menú que acabas de confirmar con OK
// (regar, tara, guardar pesos, calibrar sustrato, desbloquear, borrar).
void ejecutar(int op) {                        // Acciones que piden OK para confirmar
  switch (op) {
    case OP_REGAR:
      if (estado == BLOQUEADO) avisar(PSTR("Desbloquea antes"));
      else if (estado != VIGILANCIA) avisar(PSTR("Ya esta regando"));
      else { dosisHechas = 0; empezarDosis(true); avisar(PSTR("Regando...")); }
      break;
    case OP_TARA:
      if (!basculaOK) { avisar(PSTR("Bascula sin datos")); break; }
      cfg.tara = hxMedia(); guardar(); hayPesoPrevio = false; avisar(PSTR("Tara hecha"));
      break;
    case OP_SECO:
      if (!basculaOK) { avisar(PSTR("Bascula sin datos")); break; }
      cfg.pesoSeco = peso; guardar(); avisar(PSTR("Peso SECO guardado"));
      break;
    case OP_MOJADO:
      if (!basculaOK) { avisar(PSTR("Bascula sin datos")); break; }
      cfg.pesoMojado = peso; guardar(); avisar(PSTR("Peso MOJADO guardado"));
      break;
    case OP_SUELO_AIRE:
      leerSuelo(); cfg.sueloSeco = sueloCrudo; guardar(); avisar(PSTR("Suelo seco guardado"));
      break;
    case OP_SUELO_AGUA:
      leerSuelo(); cfg.sueloMojado = sueloCrudo; guardar(); avisar(PSTR("Suelo mojado guardado"));
      break;
    case OP_DESBLOQUEAR:
      if (estado == BLOQUEADO) { estado = VIGILANCIA; tEstado = millis(); }
      motivoBloqueo = nullptr; pesoMovido = false; avisar(PSTR("Desbloqueada"));
      break;
    case OP_FABRICA:
      bomba(false); ajustesFabrica(); guardar();
      estado = VIGILANCIA; avisoRiego = false; lecturasBajas = 0; hayCicloPrevio = false;
      avisar(PSTR("Ajustes de fabrica"));
      break;
  }
}

// guardarEdicion: guarda el número que acabas de cambiar (peso de
// calibración, dosis, gramos, umbral u horas) al pulsar OK.
void guardarEdicion() {
  switch (opcionPendiente) {
    case OP_CALIBRAR:
      if (!basculaOK) { avisar(PSTR("Bascula sin datos")); return; }
      if (hxMedia() - cfg.tara == 0) { avisar(PSTR("Pon el peso encima")); return; }
      // Si la célula está montada al revés el factor sale negativo y el peso igual sale positivo
      cfg.factor = (hxMedia() - cfg.tara) / (float)valorEdit;
      hayPesoPrevio = false;
      avisar(PSTR("Bascula calibrada"));
      break;
    case OP_DOSIS_MS: cfg.dosisMs    = valorEdit; avisar(PSTR("Guardado")); break;
    case OP_DOSIS_G:  cfg.gDosis     = valorEdit; avisar(PSTR("Guardado")); break;
    case OP_UMBRAL:   cfg.umbral     = valorEdit; avisar(PSTR("Guardado")); break;
    case OP_HORAS:    cfg.horasCiclo = valorEdit; avisar(PSTR("Guardado")); break;
  }
  guardar();
}

// manejarTeclas: hace lo que toca con cada botón según dónde estés
// (pantallas de datos, menú, cambiando un número o confirmando).
// Si la pantalla estaba apagada, el primer toque solo la enciende.
void manejarTeclas() {
  Tecla t = leerTecla();
  if (t == T_NINGUNA) return;
  tUltimoToque = millis();
  if (pantallaApagada) return;                 // El primer toque solo enciende la pantalla
  if (mensaje) { mensaje = nullptr; }          // Cualquier toque quita el aviso

  switch (modo) {
    case PAGINAS:
      if (t == T_ARRIBA) pagina = (pagina + N_PAGINAS - 1) % N_PAGINAS;
      if (t == T_ABAJO)  pagina = (pagina + 1) % N_PAGINAS;
      if (t == T_OK)     { modo = MENU; opcion = 0; }
      break;
    case MENU:
      if (t == T_ARRIBA) opcion = (opcion + N_MENU - 1) % N_MENU;
      if (t == T_ABAJO)  opcion = (opcion + 1) % N_MENU;
      if (t == T_OK) {
        switch (opcion) {
          case OP_VOLVER: modo = PAGINAS; break;
          case OP_AUTO:
            if (!cfg.autoRiego && !calibrada()) { avisar(PSTR("Calibra antes")); break; }
            cfg.autoRiego = !cfg.autoRiego; guardar();
            avisar(cfg.autoRiego ? PSTR("Riego auto: SI") : PSTR("Riego auto: NO"));
            break;
          case OP_CALIBRAR: empezarEdicion(OP_CALIBRAR, 500, 10, 4000, 10); break;
          case OP_DOSIS_MS: empezarEdicion(OP_DOSIS_MS, cfg.dosisMs, 200, 8000, 100); break;
          case OP_DOSIS_G:  empezarEdicion(OP_DOSIS_G, cfg.gDosis, 5, 300, 5); break;
          case OP_UMBRAL:   empezarEdicion(OP_UMBRAL, cfg.umbral, 0, 60, 1); break;
          case OP_HORAS:    empezarEdicion(OP_HORAS, cfg.horasCiclo, 1, 72, 1); break;
          default: opcionPendiente = opcion; modo = CONFIRMAR; break;
        }
      }
      break;
    case EDITAR:
      if (t == T_ARRIBA) valorEdit = min(maxEdit, valorEdit + pasoEdit);
      if (t == T_ABAJO)  valorEdit = max(minEdit, valorEdit - pasoEdit);
      if (t == T_OK)     { guardarEdicion(); modo = MENU; }
      break;
    case CONFIRMAR:
      if (t == T_OK) ejecutar(opcionPendiente);
      modo = MENU;                             // ARRIBA o ABAJO cancelan
      break;
  }
  tDibujo = 0;                                 // Redibuja enseguida
}

// ------------------------------------------------------------
// 11. PANTALLA
// ------------------------------------------------------------
char lin[5][22];                                // Título + 4 líneas de texto
int  resaltada = -1;                            // Línea del menú resaltada
bool tituloInvertido = false;
bool numeroGrande = false;

// decimas: escribe un número en décimas con su coma (225 -> "22.5").
// Se usa para la temperatura. Pone "--" si no hay dato.
void decimas(char* buf, size_t n, int d) {
  if (d == NO_DATO) { snprintf_P(buf, n, PSTR("--")); return; }
  snprintf_P(buf, n, PSTR("%s%d.%d"), d < 0 ? "-" : "", abs(d) / 10, abs(d) % 10);
}

// prepararPagina: prepara los textos de la pantalla de datos actual:
// 1/3 RESUMEN, 2/3 RIEGO o 3/3 SENSORES.
void prepararPagina() {
  char t[8], h[6];
  decimas(t, sizeof(t), temp10);
  if (hr == NO_DATO) snprintf_P(h, sizeof(h), PSTR("--")); else snprintf_P(h, sizeof(h), PSTR("%d"), hr);
  int ia = indiceAgua();
  tituloInvertido = (estado == REGANDO || estado == BLOQUEADO);

  switch (pagina) {
    case 0:   // Resumen
      if (estado == VIGILANCIA) snprintf_P(lin[0], 22, PSTR("RESUMEN          1/3"));
      else                      copiaP(lin[0], nombreEstado(), 22);
      if (ia == NO_DATO) snprintf_P(lin[1], 22, calibrada() ? PSTR("Agua --%%") : PSTR("Sin calibrar"));
      else               snprintf_P(lin[1], 22, PSTR("Agua %d%%"), ia);
      if (basculaOK) snprintf_P(lin[2], 22, PSTR("Peso %ld g"), peso);
      else           snprintf_P(lin[2], 22, PSTR("Bascula: sin datos"));
      snprintf_P(lin[3], 22, PSTR("Aire %s C  %s %%HR"), t, h);
      snprintf_P(lin[4], 22, PSTR("Suelo 1: %d %%"), sueloPorc);
      break;
    case 1:   // Riego
      snprintf_P(lin[0], 22, PSTR("RIEGO            2/3"));
      { char e[12]; copiaP(e, nombreEstado(), sizeof(e));
        snprintf_P(lin[1], 22, PSTR("Auto: %s  %s"), cfg.autoRiego ? "SI" : "NO", e); }
      snprintf_P(lin[2], 22, PSTR("Umbral %d%% Dosis %d.%ds"), cfg.umbral, cfg.dosisMs / 1000, (cfg.dosisMs % 1000) / 100);
      if (estado == BLOQUEADO)      copiaP(lin[3], motivoBloqueo ? motivoBloqueo : PSTR(""), 22);
      else if (pesoMovido)          snprintf_P(lin[3], 22, PSTR("Maceta movida: espera"));
      else if (avisoRiego)          snprintf_P(lin[3], 22, PSTR("Pide agua"));
      else                          snprintf_P(lin[3], 22, PSTR("No necesita agua"));
      if (ultimaSubida == NO_DATO)  snprintf_P(lin[4], 22, PSTR("Ultima dosis: --"));
      else                          snprintf_P(lin[4], 22, PSTR("Ultima dosis: %+ld g"), ultimaSubida);
      break;
    default:  // Calibración / revisión del montaje
      snprintf_P(lin[0], 22, PSTR("SENSORES         3/3"));
      snprintf_P(lin[1], 22, PSTR("S1 %d%%  crudo %d"), sueloPorc, sueloCrudo);
      snprintf_P(lin[2], 22, PSTR("Seco %ld Moj %ld g"), cfg.pesoSeco, cfg.pesoMojado);
      snprintf_P(lin[3], 22, PSTR("SHT45: %s"), temp10 == NO_DATO ? "NO RESPONDE" : "OK");
      snprintf_P(lin[4], 22, PSTR("Bascula: %s"), basculaOK ? "OK" : "NO RESPONDE");
      break;
  }
}

// prepararMenu: prepara las 4 opciones del menú que se ven,
// con la elegida resaltada.
void prepararMenu() {
  snprintf_P(lin[0], 22, PSTR("MENU   OK = elegir"));
  int primera = constrain(opcion - 1, 0, N_MENU - 4);
  for (int k = 0; k < 4; k++) {
    int i = primera + k;
    char txt[22];
    textoMenu(i, txt, sizeof(txt));
    if (i == OP_AUTO) snprintf_P(lin[k + 1], 22, PSTR("%s: %s"), txt, cfg.autoRiego ? "SI" : "NO");
    else              snprintf_P(lin[k + 1], 22, PSTR("%s"), txt);
    if (i == opcion) resaltada = k + 1;
  }
}

// dibujar: dibuja la pantalla (aviso, datos, menú, número o
// confirmación). Apaga la pantalla tras 5 min sin tocarla,
// salvo si está regando, bloqueada o pidiendo agua.
void dibujar() {
  bool apagar = millis() - tUltimoToque > PANTALLA_OFF_MS && modo == PAGINAS &&
                estado != BLOQUEADO && estado != REGANDO && !avisoRiego;
  if (apagar != pantallaApagada) { pantallaApagada = apagar; oled.setPowerSave(apagar ? 1 : 0); }
  if (pantallaApagada) return;

  if (mensaje && millis() - tMensaje > 2000) mensaje = nullptr;
  resaltada = -1; tituloInvertido = false; numeroGrande = false;

  if (mensaje) {
    copiaP(lin[0], mensaje, 22);
  } else if (modo == PAGINAS) {
    prepararPagina();
  } else if (modo == MENU) {
    prepararMenu();
  } else if (modo == EDITAR) {
    textoMenu(opcionPendiente, lin[0], 22);
    if (opcionPendiente == OP_CALIBRAR) snprintf_P(lin[1], 22, PSTR("%d g"), valorEdit);
    else snprintf_P(lin[1], 22, PSTR("%d"), valorEdit);
    numeroGrande = true;
    snprintf_P(lin[4], 22, PSTR("Arriba/Abajo  OK=ok"));
  } else {  // CONFIRMAR
    textoMenu(opcionPendiente, lin[0], 22);
    snprintf_P(lin[2], 22, PSTR("OK = hacerlo"));
    snprintf_P(lin[3], 22, PSTR("Arriba/Abajo = no"));
  }

  oled.firstPage();
  do {
    if (mensaje) {
      oled.drawFrame(0, 0, 128, 64);
      oled.setFont(u8g2_font_6x10_tr);
      int w = oled.getStrWidth(lin[0]);
      oled.drawStr((128 - w) / 2, 36, lin[0]);
      continue;
    }
    oled.setFont(u8g2_font_6x10_tr);
    if (tituloInvertido) { oled.drawBox(0, 0, 128, 12); oled.setDrawColor(0); }
    oled.drawStr(2, 10, lin[0]);
    oled.setDrawColor(1);
    oled.drawHLine(0, 12, 128);

    if (modo == PAGINAS && pagina == 0) {        // Resumen: el agua en grande
      oled.setFont(u8g2_font_ncenB12_tr);
      oled.drawStr(2, 30, lin[1]);
      oled.setFont(u8g2_font_6x10_tr);
      oled.drawStr(2, 42, lin[2]);
      oled.drawStr(2, 53, lin[3]);
      oled.drawStr(2, 63, lin[4]);
    } else if (numeroGrande) {
      oled.setFont(u8g2_font_ncenB12_tr);
      oled.drawStr(2, 38, lin[1]);
      oled.setFont(u8g2_font_6x10_tr);
      oled.drawStr(2, 62, lin[4]);
    } else if (modo == CONFIRMAR) {
      oled.drawStr(2, 34, lin[2]);
      oled.drawStr(2, 48, lin[3]);
    } else {
      for (int k = 1; k <= 4; k++) {
        int y = 11 + k * 13;
        if (k == resaltada) { oled.drawBox(0, y - 10, 128, 12); oled.setDrawColor(0); }
        oled.drawStr(2, y, lin[k]);
        oled.setDrawColor(1);
      }
    }
  } while (oled.nextPage());
}

// ------------------------------------------------------------
// 12. MONITOR SERIE
// ------------------------------------------------------------
// informeSerie: escribe en el Monitor Serie (115200) una línea con
// todas las lecturas. Sirve para revisar el montaje desde el ordenador.
void informeSerie() {
  char t[8];
  decimas(t, sizeof(t), temp10);
  Serial.print(F("Peso "));      if (basculaOK) { Serial.print(peso); Serial.print(F(" g")); } else Serial.print(F("SIN DATOS"));
  Serial.print(F(" (crudo "));   Serial.print(hxMedia()); Serial.print(F(")"));
  Serial.print(F(" | Agua "));   int ia = indiceAgua(); if (ia == NO_DATO) Serial.print(F("--")); else Serial.print(ia); Serial.print(F(" %"));
  Serial.print(F(" | Aire "));   Serial.print(t); Serial.print(F(" C "));
  if (hr == NO_DATO) Serial.print(F("--")); else Serial.print(hr); Serial.print(F(" %HR"));
  Serial.print(F(" | Suelo1 ")); Serial.print(sueloPorc); Serial.print(F(" % (crudo ")); Serial.print(sueloCrudo); Serial.print(F(")"));
  Serial.print(F(" | "));        Serial.print((const __FlashStringHelper*)nombreEstado());
  Serial.print(F(" | Auto "));   Serial.println(cfg.autoRiego ? F("SI") : F("NO"));
}

// ------------------------------------------------------------
// 13. ARRANQUE Y BUCLE
// ------------------------------------------------------------
// setup: se ejecuta una vez al encender. Apaga la bomba lo primero,
// prepara los pines, carga los ajustes, arranca la pantalla y enseña
// 3 segundos la comprobación de sensores.
void setup() {
  pinMode(PIN_BOMBA, OUTPUT);
  bomba(false);                                // Lo primero: bomba apagada
  pinMode(PIN_HX_DAT, INPUT_PULLUP);           // Si el HX711 falta, se lee "sin datos"
  pinMode(PIN_HX_CLK, OUTPUT);
  digitalWrite(PIN_HX_CLK, LOW);
  pinMode(PIN_BTN_ARRIBA, INPUT);              // TTP223: no necesitan resistencia
  pinMode(PIN_BTN_ABAJO,  INPUT);
  pinMode(PIN_BTN_OK,     INPUT);

  Serial.begin(115200);
  delay(300);
  Serial.println(F("=== Maceta inteligente · cuidandoorquideas · kit v1.0 ==="));

#if defined(ARDUINO_ARCH_ESP32)
  analogReadResolution(12);                    // Nano ESP32: lecturas de 0 a 4095
#endif
  cargar();

  Wire.begin();
  oled.setI2CAddress(DIR_PANTALLA * 2);
  oled.begin();
  oled.setContrast(200);

  // Pantalla de bienvenida con la comprobación de sensores
  unsigned long t0 = millis();
  while (millis() - t0 < 1500) leerHX711();    // Da tiempo al HX711 a dar datos
  leerSensores();
  snprintf_P(lin[1], 22, PSTR("Bascula: %s"), basculaOK ? "OK" : "FALLO");
  snprintf_P(lin[2], 22, PSTR("SHT45:   %s"), temp10 == NO_DATO ? "FALLO" : "OK");
  snprintf_P(lin[3], 22, PSTR("Suelo 1: crudo %d"), sueloCrudo);
  oled.firstPage();
  do {
    oled.setFont(u8g2_font_ncenB12_tr);
    oled.drawStr(2, 14, "Maceta v1.0");
    oled.setFont(u8g2_font_6x10_tr);
    oled.drawStr(2, 32, lin[1]);
    oled.drawStr(2, 45, lin[2]);
    oled.drawStr(2, 58, lin[3]);
  } while (oled.nextPage());
  Serial.println(lin[1]); Serial.println(lin[2]); Serial.println(lin[3]);
  delay(3000);

  tMedida = millis();
  tUltimoToque = millis();
}

// loop: se repite sin parar. En cada vuelta: lee la báscula y los
// botones; cada 2 s lee los sensores y decide si hay que regar;
// avanza el riego; y cada 0,25 s redibuja la pantalla.
void loop() {
  leerHX711();
  manejarTeclas();

  if (millis() - tMedida >= MEDIDA_MS) {
    tMedida = millis();
    leerSensores();
    if (!basculaOK && !dosisManual && (estado == REGANDO || estado == VERIFICANDO))
      bloquear(PSTR("Bascula sin datos"));
    evaluarAviso();
    informeSerie();
  }

  maquinaEstados();

  if (millis() - tDibujo >= 250 || tDibujo == 0) {
    tDibujo = millis();
    dibujar();
  }
}
