"""Repositorios MySQL para el sistema de gestión académica.

Implementan el contrato ``Repositorio`` usando SQL parametrizado sobre el
esquema definido en ``base_datos/sistema-gestion-academico.sql``.
"""

from contextlib import nullcontext
from datetime import date
from decimal import Decimal
from typing import Callable

from modelos.aprendiz import Aprendiz
from modelos.calificacion import Calificacion
from modelos.curso import Curso
from modelos.inscripcion import Inscripcion
from modelos.profesor import Profesor


def _django_db():
    from django.db import connection, transaction

    return connection, transaction.atomic


def _normalizar_fecha(valor) -> date:
    if isinstance(valor, date):
        return valor
    return date.fromisoformat(str(valor))


def _normalizar_nota(valor) -> Decimal:
    numero = Decimal(str(valor)).normalize()
    if numero == numero.to_integral_value():
        return numero.quantize(Decimal("1"))
    return numero


def _construir_profesor(fila: tuple) -> Profesor:
    documento, nombre, edad, profesion, codigo, especialidad = fila
    return Profesor(nombre, documento, int(edad), profesion, codigo, especialidad)


def _construir_aprendiz(fila: tuple) -> Aprendiz:
    documento, nombre, edad, contacto = fila
    return Aprendiz(nombre, documento, int(edad), contacto)


def _construir_curso(fila: tuple) -> Curso:
    codigo, nombre, descripcion, horas, modalidad, prof_doc, prof_nom, prof_edad, prof_prof, prof_cod, prof_esp = fila
    profesor = Profesor(prof_nom, prof_doc, int(prof_edad), prof_prof, prof_cod, prof_esp)
    return Curso(codigo, nombre, descripcion, int(horas), modalidad, profesor)


class _RepositorioSQLBase:
    """Base compartida para ejecutar consultas SQL parametrizadas."""

    def __init__(self, conexion=None, atomic_factory: Callable | None = None):
        if conexion is None or atomic_factory is None:
            default_conn, default_atomic = _django_db()
            conexion = conexion or default_conn
            atomic_factory = atomic_factory or default_atomic
        self._conexion = conexion
        self._atomic = atomic_factory

    def _consultar_uno(self, sql: str, params: tuple = ()) -> tuple | None:
        with self._conexion.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchone()

    def _consultar_todos(self, sql: str, params: tuple = ()) -> list[tuple]:
        with self._conexion.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()

    def _transaccion(self):
        return self._atomic() if self._atomic is not None else nullcontext()


class RepositorioProfesoresMySQL(_RepositorioSQLBase):
    """Persistencia MySQL para profesores (tablas ``persona`` y ``profesor``)."""

    _SELECT = (
        "SELECT p.documento, p.nombre, p.edad, pr.profesion, pr.codigo, pr.especialidad "
        "FROM persona AS p "
        "INNER JOIN profesor AS pr ON pr.documento = p.documento AND pr.rol = p.rol "
        "WHERE p.rol = 'profesor'"
    )

    def buscar(self, clave: str) -> Profesor | None:
        fila = self._consultar_uno(f"{self._SELECT} AND p.documento = %s", (clave,))
        return _construir_profesor(fila) if fila else None

    def listar(self) -> tuple[Profesor, ...]:
        filas = self._consultar_todos(f"{self._SELECT} ORDER BY p.nombre, p.documento")
        return tuple(_construir_profesor(fila) for fila in filas)

    def guardar(self, clave: str, entidad: Profesor) -> None:
        with self._transaccion():
            with self._conexion.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO persona (documento, rol, nombre, edad) VALUES (%s, 'profesor', %s, %s)",
                    (entidad.documento, entidad.nombre, entidad.edad),
                )
                cursor.execute(
                    "INSERT INTO profesor (documento, rol, codigo, profesion, especialidad) "
                    "VALUES (%s, 'profesor', %s, %s, %s)",
                    (entidad.documento, entidad.codigo, entidad.profesion, entidad.especialidad),
                )


class RepositorioAprendicesMySQL(_RepositorioSQLBase):
    """Persistencia MySQL para aprendices (tablas ``persona`` y ``aprendiz``)."""

    _SELECT = (
        "SELECT p.documento, p.nombre, p.edad, a.contacto "
        "FROM persona AS p "
        "INNER JOIN aprendiz AS a ON a.documento = p.documento AND a.rol = p.rol "
        "WHERE p.rol = 'aprendiz'"
    )

    def buscar(self, clave: str) -> Aprendiz | None:
        fila = self._consultar_uno(f"{self._SELECT} AND p.documento = %s", (clave,))
        return _construir_aprendiz(fila) if fila else None

    def listar(self) -> tuple[Aprendiz, ...]:
        filas = self._consultar_todos(f"{self._SELECT} ORDER BY p.nombre, p.documento")
        return tuple(_construir_aprendiz(fila) for fila in filas)

    def guardar(self, clave: str, entidad: Aprendiz) -> None:
        with self._transaccion():
            with self._conexion.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO persona (documento, rol, nombre, edad) VALUES (%s, 'aprendiz', %s, %s)",
                    (entidad.documento, entidad.nombre, entidad.edad),
                )
                cursor.execute(
                    "INSERT INTO aprendiz (documento, rol, contacto) VALUES (%s, 'aprendiz', %s)",
                    (entidad.documento, entidad.contacto),
                )


class RepositorioCursosMySQL(_RepositorioSQLBase):
    """Persistencia MySQL para cursos (tabla ``curso``)."""

    _SELECT = (
        "SELECT c.codigo, c.nombre, c.descripcion, c.horas, c.modalidad_codigo, "
        "p.documento, p.nombre, p.edad, pr.profesion, pr.codigo, pr.especialidad "
        "FROM curso AS c "
        "INNER JOIN profesor AS pr ON pr.documento = c.profesor_documento "
        "INNER JOIN persona AS p ON p.documento = pr.documento AND p.rol = pr.rol"
    )

    def buscar(self, clave: str) -> Curso | None:
        fila = self._consultar_uno(f"{self._SELECT} WHERE c.codigo = %s", (clave,))
        return _construir_curso(fila) if fila else None

    def listar(self) -> tuple[Curso, ...]:
        filas = self._consultar_todos(f"{self._SELECT} ORDER BY c.codigo")
        return tuple(_construir_curso(fila) for fila in filas)

    def guardar(self, clave: str, entidad: Curso) -> None:
        with self._transaccion():
            with self._conexion.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO curso (codigo, nombre, descripcion, horas, modalidad_codigo, profesor_documento) "
                    "VALUES (%s, %s, %s, %s, %s, %s)",
                    (
                        entidad.codigo,
                        entidad.nombre,
                        entidad.descripcion,
                        entidad.horas,
                        entidad.modalidad,
                        entidad.profesor.documento,
                    ),
                )


class RepositorioInscripcionesMySQL(_RepositorioSQLBase):
    """Persistencia MySQL para inscripciones y sus calificaciones."""

    _SELECT = (
        "SELECT i.fecha, i.estado, "
        "pa.documento, pa.nombre, pa.edad, a.contacto, "
        "c.codigo, c.nombre, c.descripcion, c.horas, c.modalidad_codigo, "
        "pp.documento, pp.nombre, pp.edad, pr.profesion, pr.codigo, pr.especialidad "
        "FROM inscripcion AS i "
        "INNER JOIN aprendiz AS a ON a.documento = i.aprendiz_documento "
        "INNER JOIN persona AS pa ON pa.documento = a.documento AND pa.rol = a.rol "
        "INNER JOIN curso AS c ON c.codigo = i.curso_codigo "
        "INNER JOIN profesor AS pr ON pr.documento = c.profesor_documento "
        "INNER JOIN persona AS pp ON pp.documento = pr.documento AND pp.rol = pr.rol"
    )

    def _hidratar(self, fila: tuple, notas_por_clave: dict[tuple[str, str], list[Calificacion]]) -> Inscripcion:
        fecha, estado = _normalizar_fecha(fila[0]), fila[1]
        aprendiz = _construir_aprendiz(fila[2:6])
        curso = _construir_curso(fila[6:17])
        calificaciones = notas_por_clave.get((aprendiz.documento, curso.codigo), [])
        return Inscripcion(aprendiz, curso, fecha=fecha, estado=estado, calificaciones=calificaciones)

    def _cargar_notas(self, clave: tuple[str, str] | None = None) -> dict[tuple[str, str], list[Calificacion]]:
        sql = "SELECT aprendiz_documento, curso_codigo, valor FROM calificacion"
        params: tuple = ()
        if clave is not None:
            sql += " WHERE aprendiz_documento = %s AND curso_codigo = %s"
            params = clave
        sql += " ORDER BY aprendiz_documento, curso_codigo, posicion ASC"

        agrupadas: dict[tuple[str, str], list[Calificacion]] = {}
        for doc_apr, cod_cur, valor in self._consultar_todos(sql, params):
            agrupadas.setdefault((doc_apr, cod_cur), []).append(Calificacion(_normalizar_nota(valor)))
        return agrupadas

    def buscar(self, clave: tuple[str, str]) -> Inscripcion | None:
        fila = self._consultar_uno(
            f"{self._SELECT} WHERE i.aprendiz_documento = %s AND i.curso_codigo = %s",
            clave,
        )
        if not fila:
            return None
        return self._hidratar(fila, self._cargar_notas(clave))

    def listar(self) -> tuple[Inscripcion, ...]:
        filas = self._consultar_todos(f"{self._SELECT} ORDER BY i.curso_codigo, i.aprendiz_documento")
        if not filas:
            return ()
        notas = self._cargar_notas()
        return tuple(self._hidratar(fila, notas) for fila in filas)

    def guardar(self, clave: tuple[str, str], entidad: Inscripcion) -> None:
        doc_apr, cod_cur = clave
        with self._transaccion():
            with self._conexion.cursor() as cursor:
                cursor.execute(
                    "SELECT estado FROM inscripcion WHERE aprendiz_documento = %s AND curso_codigo = %s",
                    (doc_apr, cod_cur),
                )
                existente = cursor.fetchone()
                if existente is None:
                    cursor.execute(
                        "INSERT INTO inscripcion (aprendiz_documento, curso_codigo, fecha, estado) "
                        "VALUES (%s, %s, %s, %s)",
                        (doc_apr, cod_cur, entidad.fecha, entidad.estado),
                    )
                elif existente[0] != entidad.estado:
                    cursor.execute(
                        "UPDATE inscripcion SET estado = %s "
                        "WHERE aprendiz_documento = %s AND curso_codigo = %s",
                        (entidad.estado, doc_apr, cod_cur),
                    )

                self._sincronizar_calificaciones(cursor, doc_apr, cod_cur, entidad.notas)

    @staticmethod
    def _sincronizar_calificaciones(cursor, doc_apr: str, cod_cur: str, notas: tuple) -> None:
        cursor.execute(
            "SELECT posicion, valor FROM calificacion "
            "WHERE aprendiz_documento = %s AND curso_codigo = %s ORDER BY posicion ASC",
            (doc_apr, cod_cur),
        )
        existentes = {pos: Decimal(str(valor)) for pos, valor in cursor.fetchall()}

        for posicion, valor in enumerate(notas, 1):
            if posicion not in existentes:
                cursor.execute(
                    "INSERT INTO calificacion (aprendiz_documento, curso_codigo, posicion, valor) "
                    "VALUES (%s, %s, %s, %s)",
                    (doc_apr, cod_cur, posicion, str(valor)),
                )
            elif existentes[posicion] != valor:
                cursor.execute(
                    "UPDATE calificacion SET valor = %s "
                    "WHERE aprendiz_documento = %s AND curso_codigo = %s AND posicion = %s",
                    (str(valor), doc_apr, cod_cur, posicion),
                )
