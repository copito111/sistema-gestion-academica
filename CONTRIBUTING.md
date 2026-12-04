# Guía de Contribución y Flujo de Ramas

Este documento define cómo se organizan las ramas del repositorio, cómo se trabajan los **Pull Requests (PR)** y cómo se registran los cambios intercambiados entre **`main`**, **`qa`** y **`develop`**.

---

## 1. Estrategia de ramas

El repositorio trabaja con tres ramas principales permanentes y ramas de trabajo temporales:

### Ramas permanentes

| Rama | Propósito | Quién puede integrarse aquí | Estabilidad esperada |
|---|---|---|---|
| **`main`** | Rama de producción / entrega final. Refleja la versión estable y liberada del aplicativo. | Únicamente **`qa`** (o **`hotfix/*`** en emergencias críticas). | Máxima (código probado y aprobado). |
| **`qa`** | Rama de aseguramiento de calidad (pre-producción). Sirve para pruebas integrales, validación funcional y verificación antes de pasar a `main`. | **`develop`** (para validar releases) y **`fix/*`** (correcciones detectadas durante QA). | Alta (candidata a producción). |
| **`develop`** | Rama principal de integración del desarrollo diario. Reúne las funcionalidades terminadas antes de pasar a pruebas de QA. | **`feature/*`**, **`fix/*`**, **`docs/*`**, **`refactor/*`** y sincronizaciones desde `qa`/`main`. | Media-alta (integración continua). |

### Ramas temporales

Todas las ramas de trabajo diario nacen desde **`develop`** (salvo `hotfix/*`, que nace desde `main`):

- `feature/<descripcion-corta>`: nuevas funcionalidades (ej. `feature/api-autenticacion`).
- `fix/<descripcion-corta>`: corrección de errores encontrados en `develop` o `qa` (ej. `fix/validacion-notas`).
- `docs/<descripcion-corta>`: cambios exclusivos de documentación (ej. `docs/flujo-trabajo`).
- `refactor/<descripcion-corta>`: mejoras internas sin alterar comportamiento (ej. `refactor/repositorio-mysql`).
- `hotfix/<descripcion-corta>`: corrección urgente sobre un fallo en producción (`main`).

---

## 2. Flujo entre ramas (`develop` → `qa` → `main`)

```mermaid
flowchart LR
    F["feature/* / fix/* / docs/*"] -->|"PR + Revisión"| D["develop"]
    D -->|"PR de integración a pruebas"| Q["qa"]
    Q -->|"PR de liberación (validado)"| M["main"]
    H["hotfix/* (desde main)"] -->|"PR urgente"| M
    M -.->|"Sync / Merge de retorno"| Q
    Q -.->|"Sync / Merge de retorno"| D
```

### Ciclo normal de desarrollo

1. **Crear rama de trabajo desde `develop`**:
   ```powershell
   git checkout develop
   git pull origin develop
   git checkout -b feature/nombre-del-cambio
   ```
2. **Desarrollar y hacer commits** siguiendo estrictamente la guía en [docs/COMMITS.md](docs/COMMITS.md).
3. **Abrir Pull Request hacia `develop`**:
   - La rama debe estar actualizada con `origin/develop`.
   - Incluir actualización en [CHANGELOG.md](CHANGELOG.md) bajo `[No publicado]` cuando aplique.
4. **Promover de `develop` a `qa`**:
   - Cuando un conjunto de cambios en `develop` esté listo para validación, se abre un PR `develop → qa`.
   - En `qa` se ejecutan las pruebas funcionales, de consola/API y de base de datos correspondientes (ver [Pruebas.md](Pruebas.md)).
   - Si en `qa` aparecen fallos, se crea una rama `fix/*`, se corrige mediante PR hacia `qa` y **se sincroniza ese mismo arreglo de vuelta hacia `develop`** para evitar que el error reaparezca.
5. **Promover de `qa` a `main`**:
   - Una vez aprobadas todas las pruebas en `qa`, se abre un PR `qa → main`.
   - Al aprobarse, se cierra la versión en [CHANGELOG.md](CHANGELOG.md) (pasando los ítems de `[No publicado]` a la versión correspondiente) y se registra el intercambio en la sección 4 de este documento.
6. **Flujo de emergencia (`hotfix/*`)**:
   - Solo para fallos críticos en `main`.
   - Se crea desde `main`, se integra por PR a `main`, y luego se sincroniza obligatoriamente hacia `qa` y `develop`.

---

## 3. Reglas para trabajar los Pull Requests (PR)

### Antes de abrir un PR

- [ ] Tu rama está actualizada con la rama destino (`git pull` / `git merge` o `rebase` local antes de subir).
- [ ] Todos los commits cumplen el formato `tipo(alcance): descripción corta` ([docs/COMMITS.md](docs/COMMITS.md)).
- [ ] Las pruebas aplicables se ejecutaron localmente sin errores.
- [ ] No se incluyen archivos locales ni credenciales (`.env`, `venv/`, `__pycache__/`, `db.sqlite3`).
- [ ] Se actualizó [CHANGELOG.md](CHANGELOG.md) (sección `[No publicado]`) si el cambio afecta funcionalidades, API, BD o documentación clave.
- [ ] Si el PR intercambia cambios entre **`develop`**, **`qa`** o **`main`**, se añade la fila correspondiente en el **Registro de cambios intercambiados por rama** (sección 4).

### Reglas de revisión y aprobación

- **Ningún commit directo** a `main` o `qa`; todo cambio entra por Pull Request.
- **Revisión obligatoria**: cada PR debe describir qué cambia, por qué y cómo se probó. Cuando trabajen varios integrantes, debe ser revisado por al menos otro integrante antes de hacer merge.
- **No mezclar responsabilidades**: PRs pequeños y enfocados en un solo objetivo.
- **Sincronización tras el merge**: después de fusionar en `qa` o `main`, verifica si hay commits de retorno pendientes hacia `develop` (por ejemplo, `hotfix` o ajustes de `README.md`/`CHANGELOG.md`).

### Plantilla sugerida para descripción de PR

```markdown
## Resumen
Descripción breve del cambio realizado.

## Ramas involucradas
- Origen: `<rama-origen>`
- Destino: `<rama-destino>` (`develop` | `qa` | `main`)

## Tipo de cambio
- [ ] `feat` (nueva funcionalidad)
- [ ] `fix` (corrección de error)
- [ ] `docs` (documentación)
- [ ] `refactor` / `chore` / `test`

## Pruebas realizadas
- Describe qué probaste y el resultado obtenido.

## Checklist
- [ ] Commits siguen `docs/COMMITS.md`
- [ ] `CHANGELOG.md` actualizado (si aplica)
- [ ] Registro de intercambio de ramas actualizado en `CONTRIBUTING.md` (si es PR hacia `develop`, `qa` o `main`)
```

---

## 4. Registro de cambios intercambiados por rama

Esta tabla mantiene la trazabilidad de qué cambios han pasado entre las ramas principales (**`feature/*`**, **`develop`**, **`qa`** y **`main`**). Debe actualizarse en cada Pull Request que promueva o sincronice cambios entre estas ramas.

### Convención de estados

- `Integrado`: cambios ya fusionados en la rama destino.
- `Pendiente`: rama creada o cambios en curso pendientes de PR/merge.
- `Sincronizar`: cambios presentes en una rama superior (`main` o `qa`) que deben devolverse a `develop`.

### Historial de intercambios

| Fecha | Origen → Destino | PR / Ref | Resumen de cambios intercambiados | Estado |
|---|---|---|---|---|
| 2026-11-25 | `develop` → `main` | PR `#1` (`05960dc`) | Estructura inicial del sistema académico (modelos, almacenamiento en memoria y menú `main.py`). | Integrado |
| 2026-11-25 | `feature/gestion-profesores` → `main` | PR `#2` (`9df6265`) | Registro, listado y búsqueda de profesores. | Integrado |
| 2026-11-26 | `feature/gestion-aprendices` → `main` | PR `#3` (`327de3e`) | Registro, listado y búsqueda de aprendices. | Integrado |
| 2026-11-26 | `feature/gestion-cursos` → `main` | PR `#4` (`9203bc6`) | Registro y consulta de cursos con asignación de profesor. | Integrado |
| 2026-11-26 | `feature/inscripciones` → `main` / `develop` | PR `#5` (`bcdd0ef`), PR `#6` (`dfc91a8`) | Inscripción de aprendices y consultas por aprendiz y curso. | Integrado |
| 2026-11-26 | `feature/calificaciones` → `develop` | PR `#7` (`33d1276`), PR `#8` (`e68d8b7`) | Registro, modificación y consulta de notas, promedios/informes del profesor y documentación en `Pruebas.md`. | Integrado |
| 2026-11-26 | `develop` → `main` | PR `#9` (`c03045e`) | Paso a `main` de las funcionalidades acumuladas en `develop` (inscripciones, calificaciones, informes y pruebas). | Integrado |
| 2026-11-26 | `main` (commit directo) | `99fb9cf` | Simplificación de `README.md` en `main` (sincronizado en `develop` mediante fast-forward). | Integrado |
| 2026-12-03 | `main` → `qa` | Inicialización (`99fb9cf`) | Creación de la rama `qa` desde la línea base estable de `main` y limpieza de ramas `feature/*` ya fusionadas. | Integrado |
| 2026-12-03 | `develop` → `qa` | PR `#10` (`92c3290`, `b041abd`, `6ab422c`) | Incorporación de documentación de flujo (`COMMITS.md`, `CHANGELOG.md`, `CONTRIBUTING.md`), esquema MySQL (`base_datos/`) e integración de la API REST (`api_python/` + `almacenamiento/mysql.py`). | Integrado |
| 2026-12-03 | `develop` → `qa` | PR `#12` | Mejora en `GET /api/inscripciones/` (`listar_inscripciones()`), ampliación a 8 pruebas aisladas en `api/tests.py` y cierre de versión `0.2.0` en `CHANGELOG.md`. | Integrado |
| 2026-12-03 | `qa` → `main` | PR `#11`, PR `#13` (`v0.2.0`) | Liberación de la versión `0.2.0` tras validación aislada en `qa` (API REST, repositorios SQL, consola y documentación). | Integrado |
| 2026-12-03 | `develop` → `qa` → `main` | PR `#14`, PR `#15` (`v0.2.1`) | Compatibilidad SQL de `sistema-gestion-academico.sql` y `pruebas.sql` con MariaDB/MySQL y validación en vivo (`35` pruebas SQL y API REST contra `127.0.0.1:3307`). | Integrado |
| 2026-12-03 | `develop` → `qa` → `main` | PR `#16`, PR `#17` (`v0.2.2`) | Actualización de `README.md` y metadatos del repositorio con la documentación completa de API REST, BD y flujo de trabajo. | Integrado |
