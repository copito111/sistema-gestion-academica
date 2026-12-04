-- Ejecutar con el cliente mysql, usando una base de pruebas.
USE `sistema-gestion-academico`;
SET SESSION sql_mode = 'STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION';

DELIMITER $$

CREATE PROCEDURE probar_fase1()
BEGIN
    DECLARE doc VARCHAR(32);
    DECLARE doc_extra VARCHAR(32);
    DECLARE doc_faltante VARCHAR(32);
    DECLARE rechazo BOOLEAN DEFAULT FALSE;
    DECLARE comprobaciones INT DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    SET doc = CONCAT('00', LEFT(REPLACE(UUID(), '-', ''), 14));
    SET doc_extra = CONCAT(doc, '_b');
    SET doc_faltante = CONCAT(doc, '_x');

    START TRANSACTION;
    INSERT INTO persona VALUES
        (doc, 'profesor', 'Lina de prueba', 32),
        (doc, 'aprendiz', 'Mateo de prueba', 20),
        (doc_extra, 'profesor', 'Ana de prueba', 35),
        (doc_extra, 'aprendiz', 'Sara de prueba', 22);
    INSERT INTO profesor (documento, codigo, profesion, especialidad)
        VALUES (doc, doc, 'Ingeniera', 'Python');
    INSERT INTO aprendiz (documento, contacto)
        VALUES (doc, 'mateo@example.com'), (doc_extra, 'sara@example.com');

    INSERT INTO curso VALUES
        (doc, 'Python basico', 'Curso de ejemplo', 40, '1', doc),
        (doc_extra, 'Redes basicas', 'Curso de ejemplo', 20, '2', doc);
    INSERT INTO inscripcion (aprendiz_documento, curso_codigo)
        VALUES (doc, doc), (doc, doc_extra), (doc_extra, doc);
    INSERT INTO calificacion VALUES (doc, doc, 1, 0), (doc, doc, 2, 5);

    IF NOT ((SELECT COUNT(*) FROM persona WHERE documento = doc AND LEFT(documento, 2) = '00') = 2) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: identidad por rol y ceros iniciales';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    IF NOT ((SELECT COUNT(*) FROM curso AS c
            JOIN profesor AS p ON p.documento = c.profesor_documento
            JOIN modalidad AS m ON m.codigo = c.modalidad_codigo
            JOIN inscripcion AS i ON i.curso_codigo = c.codigo
            WHERE c.codigo = doc AND m.codigo = '1') = 2) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: consulta de profesor, modalidad e inscripciones por curso';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    IF NOT ((SELECT COUNT(*) FROM inscripcion WHERE aprendiz_documento = doc) = 2) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: consulta de cursos por aprendiz';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    IF NOT (EXISTS (SELECT 1 FROM inscripcion
            WHERE aprendiz_documento = doc AND curso_codigo = doc
              AND fecha = CURRENT_DATE AND estado = 'activa')) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: fecha y estado iniciales';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    IF NOT (EXISTS (SELECT 1 FROM rendimiento_academico
            WHERE aprendiz_documento = doc AND curso_codigo = doc
              AND cantidad_notas = 2 AND promedio IS NULL AND resultado = 'Pendiente')) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: notas limite y pendiente con dos notas';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 3819, 4025 SET rechazo = TRUE;
        INSERT INTO persona VALUES (' ', 'aprendiz', 'Prueba', 20);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: documento sin texto';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 3819, 4025 SET rechazo = TRUE;
        INSERT INTO persona VALUES (doc_extra, 'aprendiz', 'Prueba', 0);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: edad no positiva';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1062 SET rechazo = TRUE;
        INSERT INTO persona VALUES (doc, 'profesor', 'Otro', 30);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: documento repetido en el mismo rol';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1062 SET rechazo = TRUE;
        INSERT INTO profesor (documento, codigo, profesion, especialidad) VALUES (doc_extra, doc, 'Ingeniera', 'Python');
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: codigo de profesor repetido';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 3819, 4025 SET rechazo = TRUE;
        INSERT INTO aprendiz (documento, rol, contacto) VALUES (doc_extra, 'profesor', 'contacto');
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: subtipo con rol incorrecto';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 3819, 4025 SET rechazo = TRUE;
        INSERT INTO aprendiz (documento, contacto) VALUES (doc_extra, CHAR(9));
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: contacto en blanco';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 3819, 4025 SET rechazo = TRUE;
        INSERT INTO curso VALUES (doc_faltante, 'Curso', 'Prueba', 0, '1', doc);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: duracion cero';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1452 SET rechazo = TRUE;
        INSERT INTO curso VALUES (doc_faltante, 'Curso', 'Prueba', 40, 'X_PRUEBA', doc);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: modalidad inexistente';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1452 SET rechazo = TRUE;
        INSERT INTO curso VALUES (doc_faltante, 'Curso', 'Prueba', 40, '1', doc_faltante);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: profesor inexistente';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1062 SET rechazo = TRUE;
        INSERT INTO curso VALUES (doc, 'Otro curso', 'Prueba', 40, '1', doc);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: codigo de curso repetido';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1452 SET rechazo = TRUE;
        INSERT INTO inscripcion (aprendiz_documento, curso_codigo) VALUES (doc_faltante, doc);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: aprendiz inexistente';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1452 SET rechazo = TRUE;
        INSERT INTO inscripcion (aprendiz_documento, curso_codigo) VALUES (doc, doc_faltante);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: curso inexistente';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1062 SET rechazo = TRUE;
        INSERT INTO inscripcion (aprendiz_documento, curso_codigo) VALUES (doc, doc);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: inscripcion duplicada';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1265 SET rechazo = TRUE;
        UPDATE inscripcion SET estado = 'otro' WHERE aprendiz_documento = doc AND curso_codigo = doc;
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: estado invalido';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1452 SET rechazo = TRUE;
        INSERT INTO calificacion VALUES (doc, doc_faltante, 1, 3);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: nota sin inscripcion';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 3819, 4025 SET rechazo = TRUE;
        INSERT INTO calificacion VALUES (doc, doc, 3, -0.1);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: nota negativa';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 3819, 4025 SET rechazo = TRUE;
        INSERT INTO calificacion VALUES (doc, doc, 3, 5.1);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: nota mayor a cinco';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1366 SET rechazo = TRUE;
        INSERT INTO calificacion VALUES (doc, doc, 3, 'NaN');
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: nota no numerica';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 3819, 4025 SET rechazo = TRUE;
        INSERT INTO calificacion VALUES (doc, doc, 0, 3);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: posicion cero';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1062 SET rechazo = TRUE;
        INSERT INTO calificacion VALUES (doc, doc, 1, 3);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: posicion repetida';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1451 SET rechazo = TRUE;
        DELETE FROM profesor WHERE documento = doc;
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: profesor con cursos no se elimina';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    INSERT INTO calificacion VALUES (doc, doc, 3, 4);
    IF NOT (EXISTS (SELECT 1 FROM rendimiento_academico
            WHERE aprendiz_documento = doc AND curso_codigo = doc
              AND cantidad_notas = 3 AND promedio = 3 AND resultado = 'Aprobado')) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: aprueba con promedio exacto de tres';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    UPDATE calificacion SET valor = 1
    WHERE aprendiz_documento = doc AND curso_codigo = doc AND posicion = 3;
    IF NOT (EXISTS (SELECT 1 FROM rendimiento_academico
            WHERE aprendiz_documento = doc AND curso_codigo = doc
              AND promedio = 2 AND resultado = 'Reprobado')) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: modifica nota y calcula reprobacion';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    UPDATE inscripcion SET estado = 'cancelada'
    WHERE aprendiz_documento = doc AND curso_codigo = doc;
    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1644 SET rechazo = TRUE;
        INSERT INTO calificacion VALUES (doc, doc, 4, 3);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: agregar nota a inscripcion cancelada';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1644 SET rechazo = TRUE;
        UPDATE calificacion SET valor = 3 WHERE aprendiz_documento = doc AND curso_codigo = doc AND posicion = 3;
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: modificar nota de inscripcion cancelada';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1062 SET rechazo = TRUE;
        INSERT INTO inscripcion (aprendiz_documento, curso_codigo) VALUES (doc, doc);
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: duplicar inscripcion cancelada';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    IF NOT (EXISTS (SELECT 1 FROM rendimiento_academico
            WHERE aprendiz_documento = doc AND curso_codigo = doc
              AND fecha = CURRENT_DATE AND estado = 'cancelada' AND cantidad_notas = 3)) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: conserva fecha y notas al cancelar';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SET rechazo = FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR 1451 SET rechazo = TRUE;
        DELETE FROM inscripcion WHERE aprendiz_documento = doc AND curso_codigo = doc;
    END;
    IF NOT rechazo THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: eliminar inscripcion con notas';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    DELETE FROM inscripcion WHERE aprendiz_documento = doc AND curso_codigo = doc_extra;
    IF NOT (ROW_COUNT() = 1 AND NOT EXISTS (SELECT 1 FROM inscripcion
            WHERE aprendiz_documento = doc AND curso_codigo = doc_extra)) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: elimina inscripcion sin notas';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    ROLLBACK;
    IF NOT (NOT EXISTS (SELECT 1 FROM persona WHERE documento IN (doc, doc_extra))) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Fallo: rollback elimina datos ficticios';
    END IF;
    SET comprobaciones = comprobaciones + 1;

    SELECT comprobaciones AS comprobaciones_aprobadas;
END$$

DELIMITER ;

CALL probar_fase1();
DROP PROCEDURE probar_fase1;
