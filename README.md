# Empresa Orquídeas

Repositorio del negocio de orquídeas. Aquí se guardan las **skills de agentes IA** y los **programas de Arduino/ESP32** que usa el negocio.

## Estructura

```
empresa-orquideas/
├── skills/    # Skills de agentes IA (una carpeta por skill, con su SKILL.md)
└── arduino/   # Programas de Arduino / ESP32 (un sketch por carpeta)
```

### `skills/`
Cada skill va en su propia carpeta con un archivo `SKILL.md`. Por ejemplo:
- `ingeniero-prototipos-orquideas/`: kits de vitrina y control de clima con Arduino/ESP32.
- `editor-video-orquideas/`: montaje de vídeos verticales para redes sociales.
- `datos-una-vez/`: principio de diseño para no introducir un dato dos veces.
- `edicion-reel/`: meta-skill que entrevista a la persona y genera su propio editor de reels personalizado.
- `reel-edita-cuidandoorquideas/`: editor de reels de cuidandoorquideas (generado con `edicion-reel`, versión 1 en afinado).

### `arduino/`
Cada programa va en su propia carpeta con el mismo nombre que su archivo `.ino`
(así lo exige el IDE de Arduino). Por ejemplo:

```
arduino/
└── control-clima-vitrina/
    ├── control-clima-vitrina.ino
    └── README.md   # placa, sensores, conexiones y librerías necesarias
```

## Convenciones
- Nombres de carpetas en minúsculas y con guiones (`control-clima-vitrina`).
- Cada programa de Arduino incluye un README con la placa, los pines y las librerías.
- No subir contraseñas ni claves WiFi: guárdalas en un `secrets.h` que no se sube (ya está en `.gitignore`).
