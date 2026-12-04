# Changelog

Todos los cambios notables del proyecto **Sistema de gestión académica** se documentan en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y sigue el esquema de [Versionado Semántico](https://semver.org/lang/es/).

## Cómo registrar cambios

- Todo cambio nuevo debe agregarse primero en la sección **`[No publicado]`** dentro de la categoría que corresponda:
  - `Agregado` (`Added`): nuevas funcionalidades o módulos.
  - `Cambiado` (`Changed`): modificaciones a funcionalidades existentes.
  - `Obsoleto` (`Deprecated`): funcionalidades próximas a retirarse.
  - `Eliminado` (`Removed`): funcionalidades o archivos retirados.
  - `Corregido` (`Fixed`): corrección de errores.
  - `Seguridad` (`Security`): correcciones o mejoras de seguridad.
- Al promover cambios desde `qa` hacia `main`, se crea una nueva sección de versión con su fecha (`[X.Y.Z] - AAAA-MM-DD`) y se trasladan allí los ítems validados.

---

## [No publicado]

### Agregado

- `docs/COMMITS.md`: guía oficial de formato de commits (`tipo(alcance): descripción corta`).
- `CHANGELOG.md`: registro histórico y continuo de cambios del aplicativo.
- `CONTRIBUTING.md`: lineamientos de Pull Requests, flujo de ramas (`main`, `qa`, `develop`) y registro de cambios intercambiados por rama.

---

## [0.1.0] - 2026-11-26

Primera versión funcional de la aplicación de consola en Python con almacenamiento en memoria.

### Agregado

- Estructura base del sistema académico con modelos (`Persona`, `Profesor`, `Aprendiz`, `Curso`, `Inscripcion`, `Calificacion`), contratos/repositorio en memoria y menú principal de consola (`main.py`) — PR `#1` (`3d0f464`).
- Módulo de gestión de profesores: registro, listado y búsqueda por documento — PR `#2` (`7d89d13`).
- Módulo de gestión de aprendices: registro, listado y búsqueda por documento — PR `#3` (`81b8b26`).
- Módulo de gestión de cursos: registro, asignación de profesor y consulta — PR `#4` (`8a0ea11`).
- Módulo de inscripciones: inscripción de aprendices a cursos y consultas por aprendiz y por curso — PR `#5` y PR `#6` (`82471bd`).
- Módulo de calificaciones: registro, modificación y consulta de notas por inscripción — PR `#7` (`4c8e576`).
- Panel del profesor con cálculo de promedios e informes de desempeño — PR `#7` (`0af535e`).
- Documentación de casos de prueba y verificación manual del sistema en `Pruebas.md` (58 comprobaciones documentadas) — PR `#8` (`6f8f054`).

### Cambiado

- Integración de `develop` hacia `main` — PR `#9` (`c03045e`).
- Simplificación de la documentación principal en `README.md` en `main` (`99fb9cf`).
