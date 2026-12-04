# Fase 1 · Base de datos del sistema de gestión académica

Esta entrega parte de la aplicación Python de consola y deja lista una base relacional en **MySQL 8.4**. Incluye el análisis del código, el modelo entidad–relación, el diccionario de datos y las pruebas SQL. La consola todavía arranca con los repositorios en memoria. La integración con MySQL y la API REST corresponden a las fases posteriores.

## 1. Análisis de la aplicación actual

| Clase o archivo | Atributos y responsabilidades |
|---|---|
| `Persona` | Clase abstracta con nombre, documento y edad. Valida los datos comunes y exige `obtener_rol()` y `mostrar_informacion()`. |
| `Profesor` | Hereda de `Persona` y añade profesión, código y especialidad. Expone su código e implementa los métodos de rol y presentación. |
| `Aprendiz` | Hereda de `Persona` y añade contacto. Implementa el rol y la presentación. |
| `Curso` | Tiene código, nombre, descripción, horas, modalidad y un objeto `Profesor` responsable. Valida los campos, las horas y la modalidad. Expone el código, nombre y profesor, y formatea su información. |
| `Inscripcion` | Relaciona un `Aprendiz` con un `Curso`. Guarda fecha, estado y una lista de objetos `Calificacion`. Permite cambiar el estado, registrar y modificar notas por posición, y consultarlas. |
| `Calificacion` | Guarda un valor `Decimal`. `cambiar_valor()` admite coma o punto decimal y valida el rango de 0 a 5. |
| `GestionAcademica` | Recibe cuatro repositorios por constructor. Valida duplicados y referencias, registra y busca objetos, filtra cursos e inscripciones, y comprueba qué profesor puede consultar o editar notas. |
| `Lectura`, `Escritura`, `Repositorio` | Definen los contratos `buscar()`, `listar()` y `guardar()` que usa el servicio. |
| `RepositorioEnMemoria` | Mantiene un diccionario privado por instancia. Profesores y aprendices se buscan por documento, cursos por código e inscripciones por la pareja documento–curso. Las notas están dentro de la inscripción. Cerrar la consola descarta los datos de la sesión. |
| `informes.py` | `calcular_promedio()` y `resumen_academico()` muestran el resultado por inscripción. |
| `main.py` | Crea los repositorios y el servicio. Los menús permiten registrar, listar y buscar profesores, aprendices y cursos, asignar el profesor al crear un curso, inscribir, cambiar estados y consultar notas e informes desde el panel del profesor. |

`Modalidad` es una entidad del diseño relacional. En Python, los códigos `1` y `2` provienen del catálogo `MODALIDADES` en [curso.py](../modelos/curso.py).

## 2. Modelo entidad–relación

El diagrama está en Mermaid. Se puede abrir en la vista previa Markdown de VS Code o en GitHub. `PK` identifica la clave primaria, `FK` la foránea y `UK` una clave única.

```mermaid
erDiagram
    PERSONA ||--o| PROFESOR : "perfil profesor"
    PERSONA ||--o| APRENDIZ : "perfil aprendiz"
    PROFESOR ||..o{ CURSO : "es responsable de"
    MODALIDAD ||..o{ CURSO : "clasifica"
    APRENDIZ ||--o{ INSCRIPCION : "se registra en"
    CURSO ||--o{ INSCRIPCION : "recibe"
    INSCRIPCION ||--o{ CALIFICACION : "contiene"

    PERSONA {
        varchar documento PK
        enum rol PK
        varchar nombre
        int edad
    }
    PROFESOR {
        varchar documento PK, FK
        enum rol FK
        varchar codigo UK
        varchar profesion
        varchar especialidad
    }
    APRENDIZ {
        varchar documento PK, FK
        enum rol FK
        varchar contacto
    }
    MODALIDAD {
        varchar codigo PK
        varchar nombre UK
    }
    CURSO {
        varchar codigo PK
        varchar nombre
        text descripcion
        int horas
        varchar modalidad_codigo FK
        varchar profesor_documento FK
    }
    INSCRIPCION {
        varchar aprendiz_documento PK, FK
        varchar curso_codigo PK, FK
        date fecha
        enum estado
    }
    CALIFICACION {
        varchar aprendiz_documento PK, FK
        varchar curso_codigo PK, FK
        int posicion PK
        decimal valor
    }
```

- **1:1 opcional.** Cada profesor o aprendiz tiene exactamente una fila base `persona` de su propio rol. Una fila base admite como máximo un perfil del rol indicado. La clave compuesta `(documento, rol)` conserva la independencia de documentos por rol del Python actual. El alta de una persona y su perfil se debe hacer en una misma transacción.
- **1:N.** Un profesor puede tener varios cursos y una modalidad puede clasificar varios cursos. Cada curso tiene exactamente un profesor y una modalidad.
- **N:M.** Un aprendiz puede cursar varios cursos y un curso puede tener varios aprendices. `inscripcion` resuelve esa relación con dos FK y una PK compuesta que impide repetir la pareja, incluso si está cancelada.
- **1:N.** Una inscripción puede tener cero o varias calificaciones. Cada nota pertenece a una sola inscripción. La posición es única dentro de la pareja aprendiz–curso.

## 3. Modelo relacional y diccionario de datos

Todas las columnas son `NOT NULL`. El tamaño de `VARCHAR` se expresa en caracteres y `TEXT` admite hasta 65.535 bytes. `INT UNSIGNED` usa 4 bytes. Las FK de los perfiles apuntan a `persona(documento, rol)` como una sola clave compuesta. Las FK de las dos primeras columnas de `calificacion` también forman una sola clave compuesta hacia `inscripcion`.

| Tabla | Atributo | Tipo o tamaño | Claves y restricciones | Descripción |
|---|---|---|---|---|
| persona | documento | VARCHAR(32) | PK compuesta, obligatorio | Identificador de texto, conserva ceros iniciales. |
| persona | rol | ENUM | PK compuesta, profesor o aprendiz | Tipo de perfil. |
| persona | nombre | VARCHAR(120) | Obligatorio | Nombre de la persona. |
| persona | edad | INT UNSIGNED | Mayor que 0 | Edad en años. |
| profesor | documento | VARCHAR(32) | PK, parte de FK a persona | Documento del profesor. |
| profesor | rol | ENUM | Parte de FK a persona, fijo en profesor | Discriminador del perfil. |
| profesor | codigo | VARCHAR(32) | UNIQUE, obligatorio | Código interno del profesor. |
| profesor | profesion | VARCHAR(100) | Obligatorio | Profesión declarada. |
| profesor | especialidad | VARCHAR(100) | Obligatorio | Especialidad docente. |
| aprendiz | documento | VARCHAR(32) | PK, parte de FK a persona | Documento del aprendiz. |
| aprendiz | rol | ENUM | Parte de FK a persona, fijo en aprendiz | Discriminador del perfil. |
| aprendiz | contacto | VARCHAR(150) | Obligatorio | Dato de contacto. |
| modalidad | codigo | VARCHAR(16) | PK, obligatorio | Código del catálogo. |
| modalidad | nombre | VARCHAR(80) | UNIQUE, obligatorio | Nombre de la modalidad. |
| curso | codigo | VARCHAR(32) | PK, obligatorio | Identificador del curso. |
| curso | nombre | VARCHAR(120) | Obligatorio | Nombre del curso. |
| curso | descripcion | TEXT | Obligatorio | Contenido o descripción. |
| curso | horas | INT UNSIGNED | Mayor que 0 | Duración en horas. |
| curso | modalidad_codigo | VARCHAR(16) | FK a modalidad | Modalidad del curso. |
| curso | profesor_documento | VARCHAR(32) | FK a profesor | Profesor responsable. |
| inscripcion | aprendiz_documento | VARCHAR(32) | PK compuesta, FK a aprendiz | Aprendiz inscrito. |
| inscripcion | curso_codigo | VARCHAR(32) | PK compuesta, FK a curso | Curso de la inscripción. |
| inscripcion | fecha | DATE | Fecha actual por defecto | Día de registro. |
| inscripcion | estado | ENUM | Activa por defecto, activa o cancelada | Estado de la inscripción. |
| calificacion | aprendiz_documento | VARCHAR(32) | PK compuesta, parte de FK a inscripción | Aprendiz de la inscripción. |
| calificacion | curso_codigo | VARCHAR(32) | PK compuesta, parte de FK a inscripción | Curso de la inscripción. |
| calificacion | posicion | INT UNSIGNED | PK compuesta, mayor que 0 | Orden de la nota dentro de la inscripción. |
| calificacion | valor | DECIMAL(65,30) | Entre 0 y 5, inclusive | Nota almacenada con hasta 30 decimales. |

Los campos de texto marcados como obligatorios rechazan valores vacíos o compuestos solo de espacios en blanco. Las FK usan el comportamiento restrictivo de InnoDB: se bloquea, por ejemplo, el borrado de un profesor con cursos y el de una inscripción con notas. [Manual de claves foráneas](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html)

## 4. Normalización

- **1FN.** Cada campo contiene un valor. Las notas pasan de una lista en Python a filas individuales. Una inscripción almacena una sola pareja aprendiz–curso.
- **2FN.** La fecha y el estado dependen de toda la clave de inscripción. El valor de cada nota depende de toda su clave, incluida la posición. Los datos de cada aprendiz y curso se guardan en sus propias tablas.
- **3FN.** En el modelo lógico, el nombre de la modalidad depende de su código y se guarda una sola vez en el catálogo. Los datos comunes y los del perfil se separan. El promedio y el resultado se calculan en una vista para que cada edición de nota se refleje al consultar. En el esquema físico, cada perfil repite el rol como constante técnica para poder validar la FK compuesta.

Esto permite crear una modalidad antes de que tenga cursos, cambiar su nombre en una sola fila y borrar una inscripción de prueba sin borrar al aprendiz ni al curso.

## 5. Validaciones y funcionamiento

| Regla | Cómo se aplica |
|---|---|
| Campos obligatorios, edades y duración positivas | `NOT NULL`, `CHECK` y tipos de columnas. En Python se valida la entrada antes de convertirla, incluidos los enteros, espacios exteriores y la coma decimal. |
| Documentos, códigos e inscripciones duplicados | Claves primarias y `UNIQUE`. |
| Referencias válidas y protección de registros relacionados | FK de InnoDB. Las modalidades iniciales son formación titulada y complementaria. |
| Notas por inscripción | FK compuesta, posición positiva y única, y rango inclusivo de 0 a 5. Los disparadores bloquean altas y cambios de notas en inscripciones canceladas. Las notas existentes siguen disponibles para consulta. |
| Flujo de notas del profesor | `GestionAcademica` verifica que el profesor tenga asignado el curso. En la próxima fase el adaptador deberá conservar esta verificación, asignar la siguiente posición de forma transaccional y tratar una edición sin filas afectadas según corresponda. |
| Promedios e informes | `rendimiento_academico` incluye inscripciones sin notas. Con menos de tres, el promedio es `NULL` y el resultado es `Pendiente`. Desde tres notas, un promedio de al menos 3,0 da `Aprobado`. Por debajo da `Reprobado`. |

Para consultar la vista, ejecuta `SELECT * FROM rendimiento_academico;`. La vista calcula el resultado incluso para inscripciones canceladas, igual que el informe del Python actual.

## 6. Crear la base y repetir las pruebas

Abre la carpeta del repo en VS Code y usa su terminal integrada de PowerShell. Con el servidor MySQL 8.4 iniciado y el cliente `mysql` en el PATH, ejecuta desde la raíz:

```powershell
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Get-Content -Raw -Encoding UTF8 base_datos/sistema-gestion-academico.sql | mysql -u root -p --default-character-set=utf8mb4 --batch
Get-Content -Raw -Encoding UTF8 base_datos/pruebas.sql | mysql -u root -p --default-character-set=utf8mb4 --batch
python -B main.py
```

Usa tu usuario de MySQL si es distinto de `root`. El primer comando instala el esquema en una base nueva llamada `sistema-gestion-academico` e inserta las dos modalidades. El segundo ejecuta las comprobaciones en una transacción, revierte los datos ficticios y muestra el número de casos aprobados. Se recomienda una base de pruebas. El último comando abre la consola actual. Puedes salir con `0`.

Las comprobaciones cubren inserciones y consultas relacionadas, edición de notas y estados, eliminación con y sin dependencias, y rechazos por duplicados, relaciones inexistentes, campos inválidos y restricciones de calificación. El script indica el caso exacto cuando una comprobación falla.

En MySQL Community Server 8.4.3 se ejecutó el script dos veces sobre una instancia local aislada. Ambas ejecuciones devolvieron **35 comprobaciones aprobadas**. Al terminar quedaron las dos modalidades iniciales y cero personas ficticias. Se ejecutó también `python -B main.py` desde la copia del escritorio y se comprobó el inicio del menú, el rechazo de una opción inválida y la salida normal.

## 7. Continuación de la migración

Los contratos en [almacenamiento/contratos.py](../almacenamiento/contratos.py) permiten incorporar repositorios MySQL por constructor en `GestionAcademica`. Ese adaptador debe reconstruir las entidades, conservar la lógica de negocio y agrupar escrituras relacionadas en transacciones. La fase de API podrá llamar al mismo servicio y ofrecer los resultados en JSON. En esta fase, los datos persistentes se gestionan ejecutando SQL directamente.
