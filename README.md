# Sistema de gestión académica

Aplicación en Python para gestionar profesores, aprendices, cursos, inscripciones, calificaciones e informes académicos. Cuenta con **aplicación de consola** (`main.py`), **base de datos relacional** en MySQL 8.4 / MariaDB (`base_datos/`) y **API REST** con Django y Django REST Framework (`api_python/`) conectada al mismo núcleo de negocio.

| Integrante | GitHub |
|---|---|
| Camilo Andrés Tamayo Durán | `copito111` |
| Santiago Ortiz Claros | `Ortiz-png` |

---

## Arquitectura y estructura

```text
sistema-gestion-academica/
├── main.py                     # Interfaz de consola (almacenamiento en memoria)
├── modelos/                    # Entidades y validaciones del dominio
├── servicios/                  # Lógica de negocio (GestionAcademica, informes)
├── almacenamiento/             # Contratos (Repositorio), memoria y adaptador MySQL
├── base_datos/                 # Diseño ER, diccionario, esquema SQL y pruebas SQL
├── api_python/                 # Proyecto Django + DRF conectado a MySQL/MariaDB
├── docs/                       # Guías internas (convención de commits)
├── Pruebas.md                  # Escenarios de prueba de la aplicación de consola
├── CHANGELOG.md                # Historial de versiones y cambios
└── CONTRIBUTING.md             # Flujo de ramas (develop -> qa -> main) y Pull Requests
```

---

## 1. Aplicación de consola

Requiere Python 3.10 o posterior. Desde la raíz del repositorio ejecuta:

```powershell
py main.py
```

*(Si tu equipo usa `python`, ejecuta `python main.py`.)*

### Ejemplo rápido

Registra a un profesor y a un aprendiz, crea un curso asignado al profesor e inscribe al aprendiz. Luego entra al panel del profesor con su documento y registra las notas `2`, `3` y `4`. El informe mostrará promedio `3.00` y resultado **Aprobado**.

En [Pruebas.md](Pruebas.md) están documentados los casos de prueba paso a paso para la consola.

---

## 2. Base de datos relacional (MySQL / MariaDB)

El diseño relacional, diccionario de datos, esquema SQL y batería de pruebas están en [base_datos/base-db.md](base_datos/base-db.md), [base_datos/sistema-gestion-academico.sql](base_datos/sistema-gestion-academico.sql) y [base_datos/pruebas.sql](base_datos/pruebas.sql).

- **Tablas**: `persona`, `profesor`, `aprendiz`, `modalidad` (`1` Formación titulada, `2` Formación complementaria), `curso`, `inscripcion`, `calificacion`.
- **Integridad y lógica en BD**: claves primarias/foráneas compuestas, restricciones `CHECK`, triggers que impiden registrar o modificar notas en inscripciones canceladas y la vista `rendimiento_academico`.
- **Validación SQL**: `base_datos/pruebas.sql` ejecuta **35 comprobaciones** dentro de una transacción con `ROLLBACK` automático.

---

## 3. API REST (Django + DRF + MySQL/MariaDB)

La API vive en `api_python/` y reutiliza `modelos/`, `servicios/gestion_academica.py` y `servicios/informes.py` a través de los repositorios SQL de [almacenamiento/mysql.py](almacenamiento/mysql.py) (driver `PyMySQL`).

### Configuración y ejecución

1. Crea `api_python/.env` a partir de [api_python/.env.example](api_python/.env.example) con tus credenciales locales (`DB_PORT=3307` en Laragon o `3306` en MySQL):

```ini
SECRET_KEY=tu-clave-secreta
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_ENGINE=mysql
DB_NAME=sistema-gestion-academico
DB_USER=tu_usuario
DB_PASSWORD=tu_password
DB_HOST=127.0.0.1
DB_PORT=3307
```

2. Desde `api_python/` verifica, prueba y levanta el servidor:

```powershell
Set-Location -LiteralPath .\api_python
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe manage.py test -v 2
.\venv\Scripts\python.exe manage.py runserver
```

### Endpoints disponibles (`/api/`)

| Recurso | Métodos | Ruta | Descripción |
|---|---|---|---|
| Salud | `GET` | `/api/health/` | Verifica estado de la API y conexión a la base de datos |
| Modalidades | `GET` | `/api/modalidades/` | Lista el catálogo de modalidades (`1`, `2`) |
| Profesores | `GET`, `POST` | `/api/profesores/` | Lista o registra profesores |
| Profesor | `GET` | `/api/profesores/<documento>/` | Consulta un profesor por documento |
| Cursos del profesor | `GET` | `/api/profesores/<documento>/cursos/` | Lista cursos asignados al profesor |
| Informes del profesor | `GET` | `/api/profesores/<documento>/informes/` | Informes por curso (`?codigo_curso=` opcional) |
| Aprendices | `GET`, `POST` | `/api/aprendices/` | Lista o registra aprendices |
| Aprendiz | `GET` | `/api/aprendices/<documento>/` | Consulta un aprendiz por documento |
| Inscripciones del aprendiz | `GET` | `/api/aprendices/<documento>/inscripciones/` | Cursos en los que está inscrito |
| Cursos | `GET`, `POST` | `/api/cursos/` | Lista o registra cursos |
| Curso | `GET` | `/api/cursos/<codigo>/` | Consulta un curso por código |
| Inscritos del curso | `GET` | `/api/cursos/<codigo>/inscripciones/` | Aprendices inscritos en un curso |
| Inscripciones | `GET`, `POST` | `/api/inscripciones/` | Lista o registra inscripciones |
| Inscripción | `GET` | `/api/inscripciones/<documento_aprendiz>/<codigo_curso>/` | Detalle de una inscripción |
| Estado de inscripción | `PATCH` | `/api/inscripciones/<documento_aprendiz>/<codigo_curso>/estado/` | Cambia estado (`activa` / `cancelada`) |
| Notas | `GET`, `POST` | `/api/inscripciones/<documento_aprendiz>/<codigo_curso>/notas/` | Consulta (`?documento_profesor=`) o registra nota |
| Modificar nota | `PUT`, `PATCH` | `/api/inscripciones/<documento_aprendiz>/<codigo_curso>/notas/<posicion>/` | Actualiza una nota existente por posición |
| Informe de inscripción | `GET` | `/api/inscripciones/<documento_aprendiz>/<codigo_curso>/informe/` | Notas, promedio y resultado (`Pendiente`/`Aprobado`/`Reprobado`) |

---

## Flujo de trabajo y documentación

- **Commits**: formato `tipo(alcance): descripción corta` detallado en [docs/COMMITS.md](docs/COMMITS.md).
- **Ramas y Pull Requests**: flujo `develop` → `qa` → `main` y registro de intercambios en [CONTRIBUTING.md](CONTRIBUTING.md).
- **Historial de versiones**: documentado en [CHANGELOG.md](CHANGELOG.md).
