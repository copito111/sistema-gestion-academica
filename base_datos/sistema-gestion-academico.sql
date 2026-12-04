CREATE DATABASE IF NOT EXISTS `sistema-gestion-academico`
    CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin;
USE `sistema-gestion-academico`;

CREATE TABLE persona (
    documento VARCHAR(32) NOT NULL,
    rol ENUM('profesor', 'aprendiz') NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    edad INT UNSIGNED NOT NULL,
    PRIMARY KEY (documento, rol),
    CONSTRAINT chk_persona_documento CHECK (REGEXP_LIKE(documento, '[^[:space:]]')),
    CONSTRAINT chk_persona_nombre CHECK (REGEXP_LIKE(nombre, '[^[:space:]]')),
    CONSTRAINT chk_persona_edad CHECK (edad > 0),
    CONSTRAINT chk_persona_rol CHECK (rol IN ('profesor', 'aprendiz'))
) ENGINE=InnoDB;

CREATE TABLE profesor (
    documento VARCHAR(32) NOT NULL,
    rol ENUM('profesor', 'aprendiz') NOT NULL DEFAULT 'profesor',
    codigo VARCHAR(32) NOT NULL,
    profesion VARCHAR(100) NOT NULL,
    especialidad VARCHAR(100) NOT NULL,
    PRIMARY KEY (documento),
    CONSTRAINT uq_profesor_codigo UNIQUE (codigo),
    CONSTRAINT fk_profesor_persona FOREIGN KEY (documento, rol) REFERENCES persona (documento, rol),
    CONSTRAINT chk_profesor_rol CHECK (rol = 'profesor'),
    CONSTRAINT chk_profesor_codigo CHECK (REGEXP_LIKE(codigo, '[^[:space:]]')),
    CONSTRAINT chk_profesor_profesion CHECK (REGEXP_LIKE(profesion, '[^[:space:]]')),
    CONSTRAINT chk_profesor_especialidad CHECK (REGEXP_LIKE(especialidad, '[^[:space:]]'))
) ENGINE=InnoDB;

CREATE TABLE aprendiz (
    documento VARCHAR(32) NOT NULL,
    rol ENUM('profesor', 'aprendiz') NOT NULL DEFAULT 'aprendiz',
    contacto VARCHAR(150) NOT NULL,
    PRIMARY KEY (documento),
    CONSTRAINT fk_aprendiz_persona FOREIGN KEY (documento, rol) REFERENCES persona (documento, rol),
    CONSTRAINT chk_aprendiz_rol CHECK (rol = 'aprendiz'),
    CONSTRAINT chk_aprendiz_contacto CHECK (REGEXP_LIKE(contacto, '[^[:space:]]'))
) ENGINE=InnoDB;

CREATE TABLE modalidad (
    codigo VARCHAR(16) NOT NULL,
    nombre VARCHAR(80) NOT NULL,
    PRIMARY KEY (codigo),
    CONSTRAINT uq_modalidad_nombre UNIQUE (nombre),
    CONSTRAINT chk_modalidad_codigo CHECK (REGEXP_LIKE(codigo, '[^[:space:]]')),
    CONSTRAINT chk_modalidad_nombre CHECK (REGEXP_LIKE(nombre, '[^[:space:]]'))
) ENGINE=InnoDB;

INSERT INTO modalidad (codigo, nombre) VALUES
    ('1', 'Formación titulada'),
    ('2', 'Formación complementaria');

CREATE TABLE curso (
    codigo VARCHAR(32) NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    descripcion TEXT NOT NULL,
    horas INT UNSIGNED NOT NULL,
    modalidad_codigo VARCHAR(16) NOT NULL,
    profesor_documento VARCHAR(32) NOT NULL,
    PRIMARY KEY (codigo),
    CONSTRAINT fk_curso_modalidad FOREIGN KEY (modalidad_codigo) REFERENCES modalidad (codigo),
    CONSTRAINT fk_curso_profesor FOREIGN KEY (profesor_documento) REFERENCES profesor (documento),
    CONSTRAINT chk_curso_codigo CHECK (REGEXP_LIKE(codigo, '[^[:space:]]')),
    CONSTRAINT chk_curso_nombre CHECK (REGEXP_LIKE(nombre, '[^[:space:]]')),
    CONSTRAINT chk_curso_descripcion CHECK (REGEXP_LIKE(descripcion, '[^[:space:]]')),
    CONSTRAINT chk_curso_horas CHECK (horas > 0)
) ENGINE=InnoDB;

CREATE TABLE inscripcion (
    aprendiz_documento VARCHAR(32) NOT NULL,
    curso_codigo VARCHAR(32) NOT NULL,
    fecha DATE NOT NULL DEFAULT (CURRENT_DATE),
    estado ENUM('activa', 'cancelada') NOT NULL DEFAULT 'activa',
    PRIMARY KEY (aprendiz_documento, curso_codigo),
    CONSTRAINT fk_inscripcion_aprendiz FOREIGN KEY (aprendiz_documento) REFERENCES aprendiz (documento),
    CONSTRAINT fk_inscripcion_curso FOREIGN KEY (curso_codigo) REFERENCES curso (codigo),
    CONSTRAINT chk_inscripcion_estado CHECK (estado IN ('activa', 'cancelada'))
) ENGINE=InnoDB;

CREATE TABLE calificacion (
    aprendiz_documento VARCHAR(32) NOT NULL,
    curso_codigo VARCHAR(32) NOT NULL,
    posicion INT UNSIGNED NOT NULL,
    valor DECIMAL(65,30) NOT NULL,
    PRIMARY KEY (aprendiz_documento, curso_codigo, posicion),
    CONSTRAINT fk_calificacion_inscripcion FOREIGN KEY (aprendiz_documento, curso_codigo)
        REFERENCES inscripcion (aprendiz_documento, curso_codigo),
    CONSTRAINT chk_calificacion_posicion CHECK (posicion > 0),
    CONSTRAINT chk_calificacion_valor CHECK (valor BETWEEN 0 AND 5)
) ENGINE=InnoDB;

DELIMITER $$

CREATE TRIGGER validar_al_registrar_calificacion
BEFORE INSERT ON calificacion FOR EACH ROW
BEGIN
    DECLARE estado_inscripcion VARCHAR(10);
    SELECT estado INTO estado_inscripcion
    FROM inscripcion
    WHERE aprendiz_documento = NEW.aprendiz_documento AND curso_codigo = NEW.curso_codigo
    FOR UPDATE;

    IF estado_inscripcion = 'cancelada' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Solo se pueden cambiar notas de inscripciones activas.';
    END IF;
END$$

CREATE TRIGGER validar_al_modificar_calificacion
BEFORE UPDATE ON calificacion FOR EACH ROW
BEGIN
    DECLARE estado_inscripcion VARCHAR(10);
    IF OLD.aprendiz_documento <> NEW.aprendiz_documento OR OLD.curso_codigo <> NEW.curso_codigo
        OR OLD.posicion <> NEW.posicion THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Solo se puede modificar el valor de una nota.';
    END IF;

    SELECT estado INTO estado_inscripcion
    FROM inscripcion
    WHERE aprendiz_documento = OLD.aprendiz_documento AND curso_codigo = OLD.curso_codigo
    FOR UPDATE;

    IF estado_inscripcion = 'cancelada' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Solo se pueden cambiar notas de inscripciones activas.';
    END IF;
END$$

DELIMITER ;

CREATE VIEW rendimiento_academico AS
SELECT i.aprendiz_documento, i.curso_codigo, i.fecha, i.estado,
       COUNT(n.posicion) AS cantidad_notas,
       CASE WHEN COUNT(n.posicion) >= 3 THEN AVG(n.valor) END AS promedio,
       CASE
           WHEN COUNT(n.posicion) < 3 THEN 'Pendiente'
           WHEN SUM(n.valor) >= 3 * COUNT(n.posicion) THEN 'Aprobado'
           ELSE 'Reprobado'
       END AS resultado
FROM inscripcion AS i
LEFT JOIN calificacion AS n
    ON n.aprendiz_documento = i.aprendiz_documento AND n.curso_codigo = i.curso_codigo
GROUP BY i.aprendiz_documento, i.curso_codigo, i.fecha, i.estado;
