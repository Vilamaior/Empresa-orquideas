/*
  nano-boton-ok — Función del botón "OK" para Arduino Nano

  Botón: módulo táctil TTP223 de la maceta inteligente v0.3 (conector J11 "OK").
    - GND  (pin 1) -> GND
    - I/O  (pin 2) -> D6 del Nano
    - VCC  (pin 3) -> 3,3 V (o 5 V)
  El TTP223 da HIGH mientras se toca y LOW en reposo. No necesita pull-up.
  (Pin sacado de la Guía de montaje v0.3 y del firmware v0.2.)

  Qué hace:
    - Filtra los rebotes del botón (antirrebote de 30 ms).
    - Distingue PULSACIÓN CORTA (al soltar) y PULSACIÓN LARGA (al pasar 1 s).
    - No usa delay(), así el resto del programa sigue funcionando.

  Uso en tu programa:
      EventoOk e = leerBotonOk();
      if (e == OK_CORTO) { ... confirmar / entrar ... }
      if (e == OK_LARGO) { ... volver / cancelar ... }
*/

const uint8_t PIN_BOTON_OK = 6;            // D6: botón táctil OK (J11)
const unsigned long ANTIRREBOTE_MS = 30;   // tiempo para ignorar rebotes
const unsigned long PULSACION_LARGA_MS = 1000;

enum EventoOk { OK_NADA, OK_CORTO, OK_LARGO };

void iniciarBotonOk() {
  pinMode(PIN_BOTON_OK, INPUT);          // El TTP223 ya da HIGH/LOW
}

// Llamar en cada vuelta de loop(). Devuelve el evento ocurrido (o OK_NADA).
EventoOk leerBotonOk() {
  static bool estadoEstable = LOW;        // LOW = sin tocar
  static bool ultimaLectura = LOW;
  static unsigned long tCambio = 0;       // último cambio de lectura
  static unsigned long tPulsado = 0;      // cuándo se pulsó
  static bool largoAvisado = false;

  bool lectura = digitalRead(PIN_BOTON_OK);
  unsigned long ahora = millis();

  if (lectura != ultimaLectura) {         // ha cambiado: esperar a que se estabilice
    ultimaLectura = lectura;
    tCambio = ahora;
  }

  if ((ahora - tCambio) >= ANTIRREBOTE_MS && lectura != estadoEstable) {
    estadoEstable = lectura;
    if (estadoEstable == HIGH) {          // se acaba de tocar
      tPulsado = ahora;
      largoAvisado = false;
    } else if (!largoAvisado) {           // se acaba de soltar tras pulsación corta
      return OK_CORTO;
    }
  }

  // Pulsación larga: se avisa una sola vez mientras se mantiene pulsado
  if (estadoEstable == HIGH && !largoAvisado && (ahora - tPulsado) >= PULSACION_LARGA_MS) {
    largoAvisado = true;
    return OK_LARGO;
  }

  return OK_NADA;
}

// ---------- Ejemplo de prueba ----------
void setup() {
  Serial.begin(9600);
  pinMode(LED_BUILTIN, OUTPUT);
  iniciarBotonOk();
  Serial.println(F("Listo. Pulsa OK (corto o largo)."));
}

void loop() {
  switch (leerBotonOk()) {
    case OK_CORTO:
      Serial.println(F("OK corto"));
      digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));  // cambia el LED
      break;
    case OK_LARGO:
      Serial.println(F("OK largo"));
      break;
    default:
      break;
  }
}
