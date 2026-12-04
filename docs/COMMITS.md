# Guía de Commits

Este documento define la convención oficial de mensajes de commit para el proyecto **Sistema de gestión académica**. Mantener un historial limpio y uniforme facilita la revisión de código, la trazabilidad entre ramas y la actualización de [CHANGELOG.md](../CHANGELOG.md).

## Formato base

```text
tipo(alcance): descripción corta
```

Ejemplos base:

- `feat(auth): add login form`
- `fix(api): handle null token`
- `feat(calificaciones): registrar y consultar notas por inscripción`
- `fix(inscripciones): validar inscripción duplicada en el mismo curso`

### Estructura completa (opcional con cuerpo y pie)

```text
tipo(alcance): descripción corta

Cuerpo opcional: explica el motivo del cambio, el contexto técnico o qué problema
resuelve (el "por qué", no solo el "qué").

Pie opcional: Refs #12 | Closes #15 | BREAKING CHANGE: detalle del cambio incompatible
```

---

## Tipos permitidos

| Tipo | Uso |
|---|---|
| `feat` | Nueva funcionalidad para el usuario o el sistema. |
| `fix` | Corrección de un error o comportamiento inesperado. |
| `docs` | Cambios únicamente en documentación (`README.md`, `docs/`, `CHANGELOG.md`, `CONTRIBUTING.md`, comentarios). |
| `refactor` | Reestructuración interna de código sin cambiar su comportamiento observable. |
| `test` | Creación, ajuste o documentación de pruebas. |
| `style` | Formato, espacios, indentación o estilo de código sin afectar la lógica. |
| `perf` | Mejoras de rendimiento o eficiencia. |
| `build` | Cambios en dependencias, empaquetado o herramientas de compilación (`requirements.txt`, etc.). |
| `ci` | Cambios en flujos de integración o despliegue continuo. |
| `chore` | Tareas de mantenimiento general que no modifican código productivo ni pruebas (`.gitignore`, scripts auxiliares). |
| `revert` | Revierte un commit anterior (indicar el hash o mensaje revertido). |

---

## Alcance (`alcance`)

El alcance va entre paréntesis e identifica el módulo o área afectada. Debe ser corto, en minúsculas y sin espacios (usar guiones si hace falta).

Alcances recomendados para este proyecto:

- `consola` / `cli`: menú principal y flujo en `main.py`.
- `modelos`: entidades del dominio (`persona`, `profesor`, `aprendiz`, `curso`, `inscripcion`, `calificacion`).
- `servicios`: lógica de negocio (`gestion_academica`, `informes`).
- `almacenamiento`: repositorios y contratos de persistencia en memoria.
- `profesores`, `aprendices`, `cursos`, `inscripciones`, `calificaciones`, `informes`: módulos funcionales específicos.
- `api`: endpoints, serializadores, vistas y configuración de API (ej. Django).
- `auth`: autenticación, permisos o manejo de tokens.
- `db`: esquemas, migraciones o consultas SQL.
- `docs`: documentación del proyecto.
- `deps` / `config`: dependencias y configuración de entorno.

> Si el cambio abarca todo el repositorio o no aplica un módulo puntual, el alcance puede omitirse: `docs: actualizar guía de contribución`.

---

## Reglas para la descripción corta

1. **Modo imperativo**: redacta como una orden o acción directa (*agregar*, *corregir*, *validar*, *add*, *handle*, *fix*), no en pasado (*agregué*, *corregido*).
2. **Longitud máxima recomendada**: hasta 72 caracteres en la primera línea (idealmente ~50).
3. **Sin punto final**: no termines el encabezado con `.`.
4. **Minúsculas después de dos puntos**: inicia la descripción en minúscula (salvo siglas o nombres propios).
5. **Consistencia de idioma**: mantén coherencia dentro de cada módulo o PR (español o inglés técnico según el contexto del cambio).
6. **Commits atómicos**: cada commit debe representar un cambio lógico completo. Evita agrupar funcionalidades distintas o mezclar `feat` con `refactor` no relacionados en el mismo commit.

---

## Buenas prácticas antes de hacer commit

1. Verifica que estás en la rama correcta (`feature/*`, `fix/*`, `docs/*`, etc.) y nunca directamente sobre `main` o `qa`.
2. Revisa `git status` y `git diff` para no incluir archivos temporales, secretos o entornos locales (`.env`, `venv/`, `__pycache__/`, `db.sqlite3`).
3. Ejecuta las pruebas correspondientes antes de confirmar el commit.
4. Si el commit introduce un cambio visible o relevante para el proyecto, actualiza la sección `[No publicado]` de [CHANGELOG.md](../CHANGELOG.md).

---

## Ejemplos válidos vs. no válidos

### Válidos

```text
feat(auth): add login form
fix(api): handle null token
feat(cursos): agregar filtro de cursos por modalidad
fix(calificaciones): impedir notas fuera del rango permitido
docs(commits): definir convención de commits del proyecto
refactor(servicios): extraer validación común de documentos
test(informes): cubrir cálculo de promedio con notas decimales
```

### No válidos (evitar)

```text
cambios varios                          # No indica tipo, alcance ni qué cambió
fix: Arreglado el bug.                  # Pasado, mayúscula inicial y punto final
feat(api): add login form and fix db    # Mezcla dos cambios independientes
wip                                     # No describe el cambio
```
