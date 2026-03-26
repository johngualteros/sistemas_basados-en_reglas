# Sistema de Rutas TransMilenio - Basado en Reglas Lógicas

Sistema inteligente que usa reglas lógicas e inferencia hacia adelante para encontrar la mejor ruta entre dos estaciones de TransMilenio.

## Requisitos

- Python 3.8+ (sin dependencias externas)

## Cómo ejecutar

```bash
cd src
python3 transmilenio.py
```

## Reglas lógicas implementadas

- **R1:** SI conexion(A, B, T) ENTONCES ruta_directa(A, B, T)
- **R2:** SI transbordo(A, B, T) ENTONCES ruta_transbordo(A, B, T+2)
- **R3:** SI estacion(A, Linea) Y estacion(B, Linea) ENTONCES misma_linea(A, B)
- **R4:** SI hora_pico ENTONCES factor_tiempo(1.5)

## Estructura

- `src/transmilenio.py` — Código fuente completo (base de conocimiento, motor de inferencia, búsqueda de rutas)
