/*
  nano-boton-ok — Función del botón "OK" para Arduino Nano

  Conexión (sin resistencia externa):
    - Una pata del botón  -> pin D2 del Nano
    - La otra pata        -> GND
  Se usa la resistencia pull-up interna: sin pulsar se lee HIGH, pulsado LOW.

  Qué hace:
    - Filtra los rebotes del botón (antirrebote de 30 ms).
    - Distingue PULSACIÓN CORTA (al soltar) y PULSACIÓN LARGA (al pasar 1 s).
    - No usa delay(), así el resto del programa sigue funcionando.

  Uso en tu programa:
      EventoOk e = leerBotonOk();
      if (e == OK_CORTO) { ... confirmar / entrar ... }
      if (e == OK_LARGO) { ... volver / cancelar ... }
*/

const uint8_t PIN_BOTON_OK = 2;            // cambia el pin si lo tienes en otro
const unsigned long ANTIRREBOTE_MS = 30;   // tiempo para ignorar rebotes
const unsigned long PULSACION_LARGA_MS = 1000;

enum EventoOk { OK_NADA, OK_CORTO, OK_LARGO };

void iniciarBotonOk() {
  pinMode(PIN_BOTON_OK, INPUT_PULLUP);
}

// Llamar en cada vuelta de loop(). Devuelve el evento ocurrido (o OK_NADA).
EventoOk leerBotonOk() {
  static bool estadoEstable = HIGH;       // HIGH = suelto
  static bool ultimaLectura = HIGH;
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
    if (estadoEstable == LOW) {           // se acaba de pulsar
      tPulsado = ahora;
      largoAvisado = false;
    } else if (!largoAvisado) {           // se acaba de soltar tras pulsación corta
      return OK_CORTO;
    }
  }

  // Pulsación larga: se avisa una sola vez mientras se mantiene pulsado
  if (estadoEstable == LOW && !largoAvisado && (ahora - tPulsado) >= PULSACION_LARGA_MS) {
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
