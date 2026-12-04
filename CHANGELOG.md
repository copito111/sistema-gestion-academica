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

---

## [0.2.2] - 2026-12-03

### Cambiado

- `README.md`: actualización completa del perfil del repositorio con la arquitectura actual (consola, base de datos MySQL/MariaDB y API REST Django), instrucciones de configuración de `.env` y tabla completa de endpoints `/api/`.

## [0.2.1] - 2026-12-03

### Corregido

- `base_datos/sistema-gestion-academico.sql`: uso de `REGEXP '[^[:space:]]'` en restricciones `CHECK` para compatibilidad con MariaDB (Laragon) y MySQL 8.4.
- `base_datos/pruebas.sql`: manejo de códigos `3819, 4025` en `DECLARE CONTINUE HANDLER` para validar restricciones `CHECK` en MySQL 8.4 y MariaDB (35/35 comprobaciones aprobadas en vivo).

## [0.2.0] - 2026-12-03

Integración de la base de datos MySQL 8.4, adaptadores SQL del dominio, API REST en Django/DRF y estandarización del flujo de trabajo (`develop` → `qa` → `main`).

### Agregado

- `docs/COMMITS.md`: guía oficial de formato de commits (`tipo(alcance): descripción corta`).
- `CHANGELOG.md`: registro histórico y continuo de cambios del aplicativo.
- `CONTRIBUTING.md`: lineamientos de Pull Requests, flujo de ramas (`main`, `qa`, `develop`) y registro de cambios intercambiados por rama.
- `base_datos/`: diseño relacional, diccionario de datos (`base-db.md`), esquema MySQL 8.4 (`sistema-gestion-academico.sql`) con triggers y vista `rendimiento_academico`, y pruebas SQL (`pruebas.sql`).
- `almacenamiento/mysql.py`: adaptadores MySQL del contrato `Repositorio` para profesores, aprendices, cursos, inscripciones y calificaciones.
- `api_python/`: API REST en Django + DRF integrada con `GestionAcademica`, `informes.py` y el esquema MySQL (`health`, `modalidades`, `profesores`, `aprendices`, `cursos`, `inscripciones`, `notas` e `informes`), junto con suite de pruebas aisladas en `api/tests.py` (8 pruebas).
- `GestionAcademica.listar_inscripciones()` para consulta directa de inscripciones sin consultas repetidas por curso.

### Cambiado

- `modelos/` y `servicios/`: propiedades de solo lectura en `Profesor`, `Aprendiz` y `Curso`; reconstrucción hidratada en `Inscripcion`; persistencia de cambios de estado y notas desde `GestionAcademica` y estructuración reutilizable en `servicios/informes.py`.
- `api_python/config/`: reemplazo de la plantilla `Producto`/PostgreSQL por configuración MySQL (`PyMySQL`) y rutas del dominio académico.
- `README.md`: documentación de la fase de base de datos MySQL y ejecución de la API REST.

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
