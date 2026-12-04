"""Pruebas de integración de la API REST y los repositorios SQL."""

from django.db import connection
from rest_framework import status
from rest_framework.test import APITestCase

from almacenamiento.memoria import RepositorioEnMemoria
from modelos.aprendiz import Aprendiz
from modelos.profesor import Profesor
from servicios.gestion_academica import GestionAcademica
from servicios.informes import resumen_academico


SCHEMA_PRUEBA_SQL = (
    """
    CREATE TABLE IF NOT EXISTS persona (
        documento VARCHAR(32) NOT NULL,
        rol VARCHAR(16) NOT NULL,
        nombre VARCHAR(120) NOT NULL,
        edad INTEGER NOT NULL,
        PRIMARY KEY (documento, rol)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS profesor (
        documento VARCHAR(32) NOT NULL PRIMARY KEY,
        rol VARCHAR(16) NOT NULL DEFAULT 'profesor',
        codigo VARCHAR(32) NOT NULL UNIQUE,
        profesion VARCHAR(100) NOT NULL,
        especialidad VARCHAR(100) NOT NULL,
        FOREIGN KEY (documento, rol) REFERENCES persona (documento, rol)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS aprendiz (
        documento VARCHAR(32) NOT NULL PRIMARY KEY,
        rol VARCHAR(16) NOT NULL DEFAULT 'aprendiz',
        contacto VARCHAR(150) NOT NULL,
        FOREIGN KEY (documento, rol) REFERENCES persona (documento, rol)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS modalidad (
        codigo VARCHAR(16) NOT NULL PRIMARY KEY,
        nombre VARCHAR(80) NOT NULL UNIQUE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS curso (
        codigo VARCHAR(32) NOT NULL PRIMARY KEY,
        nombre VARCHAR(120) NOT NULL,
        descripcion TEXT NOT NULL,
        horas INTEGER NOT NULL,
        modalidad_codigo VARCHAR(16) NOT NULL,
        profesor_documento VARCHAR(32) NOT NULL,
        FOREIGN KEY (modalidad_codigo) REFERENCES modalidad (codigo),
        FOREIGN KEY (profesor_documento) REFERENCES profesor (documento)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS inscripcion (
        aprendiz_documento VARCHAR(32) NOT NULL,
        curso_codigo VARCHAR(32) NOT NULL,
        fecha DATE NOT NULL,
        estado VARCHAR(16) NOT NULL DEFAULT 'activa',
        PRIMARY KEY (aprendiz_documento, curso_codigo),
        FOREIGN KEY (aprendiz_documento) REFERENCES aprendiz (documento),
        FOREIGN KEY (curso_codigo) REFERENCES curso (codigo)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS calificacion (
        aprendiz_documento VARCHAR(32) NOT NULL,
        curso_codigo VARCHAR(32) NOT NULL,
        posicion INTEGER NOT NULL,
        valor DECIMAL(65,30) NOT NULL,
        PRIMARY KEY (aprendiz_documento, curso_codigo, posicion),
        FOREIGN KEY (aprendiz_documento, curso_codigo)
            REFERENCES inscripcion (aprendiz_documento, curso_codigo)
    )
    """,
)


class SistemaGestionAcademicaAPITests(APITestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with connection.cursor() as cursor:
            for sentencia in SCHEMA_PRUEBA_SQL:
                cursor.execute(sentencia)
            cursor.execute(
                "INSERT OR IGNORE INTO modalidad (codigo, nombre) VALUES ('1', 'Formación titulada'), ('2', 'Formación complementaria')"
            )

    def _crear_datos_base(self):
        self.client.post(
            "/api/profesores/",
            {
                "nombre": "Lina",
                "documento": "001",
                "edad": 32,
                "profesion": "Ingeniera",
                "codigo": "P01",
                "especialidad": "Python",
            },
        )
        self.client.post(
            "/api/aprendices/",
            {
                "nombre": "Mateo",
                "documento": "002",
                "edad": 20,
                "contacto": "mateo@example.com",
            },
        )
        self.client.post(
            "/api/cursos/",
            {
                "codigo": "C01",
                "nombre": "Python básico",
                "descripcion": "Curso Python",
                "horas": 40,
                "modalidad": "1",
                "documento_profesor": "001",
            },
        )

    def test_health_y_modalidades(self):
        health = self.client.get("/api/health/")
        self.assertEqual(health.status_code, status.HTTP_200_OK)
        self.assertEqual(health.data["status"], "ok")

        modalidades = self.client.get("/api/modalidades/")
        self.assertEqual(modalidades.status_code, status.HTTP_200_OK)
        self.assertEqual(len(modalidades.data), 2)

    def test_profesores_crud_y_validaciones(self):
        respuesta = self.client.post(
            "/api/profesores/",
            {
                "nombre": "Lina",
                "documento": "001",
                "edad": 32,
                "profesion": "Ingeniera",
                "codigo": "P01",
                "especialidad": "Python",
            },
        )
        self.assertEqual(respuesta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(respuesta.data["documento"], "001")

        duplicado = self.client.post(
            "/api/profesores/",
            {
                "nombre": "Otra",
                "documento": "001",
                "edad": 40,
                "profesion": "Docente",
                "codigo": "P99",
                "especialidad": "SQL",
            },
        )
        self.assertEqual(duplicado.status_code, status.HTTP_400_BAD_REQUEST)

        detalle = self.client.get("/api/profesores/001/")
        self.assertEqual(detalle.status_code, status.HTTP_200_OK)
        self.assertEqual(detalle.data["codigo"], "P01")

        no_encontrado = self.client.get("/api/profesores/999/")
        self.assertEqual(no_encontrado.status_code, status.HTTP_404_NOT_FOUND)

    def test_flujo_completo_inscripciones_notas_e_informes(self):
        self._crear_datos_base()

        insc = self.client.post(
            "/api/inscripciones/",
            {"documento_aprendiz": "002", "codigo_curso": "C01"},
        )
        self.assertEqual(insc.status_code, status.HTTP_201_CREATED)
        self.assertEqual(insc.data["estado"], "activa")

        # Duplicado rechazado
        insc_dup = self.client.post(
            "/api/inscripciones/",
            {"documento_aprendiz": "002", "codigo_curso": "C01"},
        )
        self.assertEqual(insc_dup.status_code, status.HTTP_400_BAD_REQUEST)

        # Cancelar impide registrar notas
        cancelar = self.client.patch(
            "/api/inscripciones/002/C01/estado/",
            {"estado": "cancelada"},
        )
        self.assertEqual(cancelar.status_code, status.HTTP_200_OK)
        self.assertEqual(cancelar.data["estado"], "cancelada")

        nota_cancelada = self.client.post(
            "/api/inscripciones/002/C01/notas/",
            {"documento_profesor": "001", "valor": "4"},
        )
        self.assertEqual(nota_cancelada.status_code, status.HTTP_400_BAD_REQUEST)

        # Reactivar y registrar 3 notas (incluyendo coma decimal)
        reactivar = self.client.patch(
            "/api/inscripciones/002/C01/estado/",
            {"estado": "activa"},
        )
        self.assertEqual(reactivar.status_code, status.HTTP_200_OK)

        for valor in ("2", "3,0", "4"):
            r = self.client.post(
                "/api/inscripciones/002/C01/notas/",
                {"documento_profesor": "001", "valor": valor},
            )
            self.assertEqual(r.status_code, status.HTTP_201_CREATED)

        # Informe con 3 notas -> promedio 3.00 Aprobado
        informe = self.client.get("/api/inscripciones/002/C01/informe/")
        self.assertEqual(informe.status_code, status.HTTP_200_OK)
        self.assertEqual(informe.data["promedio"], "3.00")
        self.assertEqual(informe.data["resultado"], "Aprobado")

        # Modificar nota 2 a 1.0 -> promedio 2.33 Reprobado
        editar = self.client.put(
            "/api/inscripciones/002/C01/notas/2/",
            {"documento_profesor": "001", "valor": "1.0"},
        )
        self.assertEqual(editar.status_code, status.HTTP_200_OK)

        informes_prof = self.client.get("/api/profesores/001/informes/?codigo_curso=C01")
        self.assertEqual(informes_prof.status_code, status.HTTP_200_OK)
        self.assertEqual(informes_prof.data[0]["promedio"], "2.33")
        self.assertEqual(informes_prof.data[0]["resultado"], "Reprobado")

        # Consultar notas exige documento_profesor válido
        sin_prof = self.client.get("/api/inscripciones/002/C01/notas/")
        self.assertEqual(sin_prof.status_code, status.HTTP_400_BAD_REQUEST)

        con_prof = self.client.get("/api/inscripciones/002/C01/notas/?documento_profesor=001")
        self.assertEqual(con_prof.status_code, status.HTTP_200_OK)
        self.assertEqual(con_prof.data["notas"], ["2", "1", "4"])

        # Profesor no asignado al curso no puede consultar ni editar notas
        self.client.post(
            "/api/profesores/",
            {
                "nombre": "Ana",
                "documento": "003",
                "edad": 35,
                "profesion": "Ingeniera",
                "codigo": "P02",
                "especialidad": "Redes",
            },
        )
        otro_prof = self.client.get("/api/inscripciones/002/C01/notas/?documento_profesor=003")
        self.assertEqual(otro_prof.status_code, status.HTTP_400_BAD_REQUEST)

        # Endpoints de consulta por aprendiz, curso y profesor
        self.assertEqual(self.client.get("/api/profesores/001/cursos/").status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get("/api/aprendices/002/inscripciones/").status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get("/api/cursos/C01/inscripciones/").status_code, status.HTTP_200_OK)

    def test_compatibilidad_repositorio_en_memoria(self):
        gestion = GestionAcademica(
            RepositorioEnMemoria(),
            RepositorioEnMemoria(),
            RepositorioEnMemoria(),
            RepositorioEnMemoria(),
        )
        gestion.registrar_profesor(Profesor("Ana", "003", 35, "Ingeniera", "P02", "Redes"))
        gestion.registrar_aprendiz(Aprendiz("Sara", "004", 22, "sara@example.com"))
        gestion.registrar_curso("C02", "Redes", "Curso Redes", 20, "2", "003")
        gestion.inscribir("004", "C02")
        gestion.registrar_nota("003", "004", "C02", "2")
        gestion.registrar_nota("003", "004", "C02", "3")
        gestion.registrar_nota("003", "004", "C02", "4")
        inscripcion = gestion.buscar_inscripcion("004", "C02")
        self.assertIn("Promedio 3.00 | Aprobado", resumen_academico(inscripcion))

    def test_normalizacion_decimal_mysql(self):
        from decimal import Decimal
        from almacenamiento.mysql import _normalizar_nota

        self.assertEqual(str(_normalizar_nota(Decimal("3.500000000000000000000000000000"))), "3.5")
        self.assertEqual(str(_normalizar_nota(Decimal("0.000000000000000000000000000000"))), "0")
        self.assertEqual(str(_normalizar_nota(Decimal("5.000000000000000000000000000000"))), "5")
        self.assertEqual(str(_normalizar_nota(Decimal("4.250000000000000000000000000000"))), "4.25")

    def test_aprendices_cursos_y_listados_completos(self):
        self._crear_datos_base()

        # Listados completos de profesores, aprendices y cursos
        self.assertEqual(len(self.client.get("/api/profesores/").data), 1)
        self.assertEqual(len(self.client.get("/api/aprendices/").data), 1)
        self.assertEqual(len(self.client.get("/api/cursos/").data), 1)

        # Código duplicado de profesor con distinto documento -> 400
        dup_cod = self.client.post(
            "/api/profesores/",
            {
                "nombre": "Carlos",
                "documento": "010",
                "edad": 40,
                "profesion": "Docente",
                "codigo": "P01",
                "especialidad": "SQL",
            },
        )
        self.assertEqual(dup_cod.status_code, status.HTTP_400_BAD_REQUEST)

        # Detalle, duplicado y error de aprendiz
        self.assertEqual(self.client.get("/api/aprendices/002/").data["contacto"], "mateo@example.com")
        self.assertEqual(self.client.get("/api/aprendices/999/").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            self.client.post(
                "/api/aprendices/",
                {"nombre": "Mateo", "documento": "002", "edad": 20, "contacto": "x@x.com"},
            ).status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.post(
                "/api/aprendices/",
                {"nombre": "SinEdad", "documento": "020", "edad": 0, "contacto": "x@x.com"},
            ).status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        # Detalle, duplicado, modalidad inválida y profesor inexistente en cursos
        self.assertEqual(self.client.get("/api/cursos/C01/").data["modalidad_nombre"], "Formación titulada")
        self.assertEqual(self.client.get("/api/cursos/C99/").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            self.client.post(
                "/api/cursos/",
                {
                    "codigo": "C02",
                    "nombre": "Invalido",
                    "descripcion": "Desc",
                    "horas": 10,
                    "modalidad": "9",
                    "documento_profesor": "001",
                },
            ).status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.post(
                "/api/cursos/",
                {
                    "codigo": "C02",
                    "nombre": "SinProf",
                    "descripcion": "Desc",
                    "horas": 10,
                    "modalidad": "1",
                    "documento_profesor": "999",
                },
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_inscripciones_pendiente_y_rechazos_de_notas(self):
        self._crear_datos_base()
        self.client.post("/api/inscripciones/", {"documento_aprendiz": "002", "codigo_curso": "C01"})

        # Listado general y detalle de inscripción
        listado = self.client.get("/api/inscripciones/")
        self.assertEqual(listado.status_code, status.HTTP_200_OK)
        self.assertEqual(len(listado.data), 1)
        self.assertEqual(
            self.client.get("/api/inscripciones/002/C01/").data["curso_codigo"],
            "C01",
        )
        self.assertEqual(
            self.client.get("/api/inscripciones/002/NOEXISTE/").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        # Estado inválido rechazado
        self.assertEqual(
            self.client.patch("/api/inscripciones/002/C01/estado/", {"estado": "pausada"}).status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        # Notas fuera de rango o no numéricas rechazadas
        for invalida in ("5.1", "-0.1", "abc"):
            self.assertEqual(
                self.client.post(
                    "/api/inscripciones/002/C01/notas/",
                    {"documento_profesor": "001", "valor": invalida},
                ).status_code,
                status.HTTP_400_BAD_REQUEST,
            )

        # Menos de 3 notas -> informe Pendiente; posición inexistente -> 400
        self.client.post(
            "/api/inscripciones/002/C01/notas/",
            {"documento_profesor": "001", "valor": "4.5"},
        )
        self.assertEqual(
            self.client.patch(
                "/api/inscripciones/002/C01/notas/99/",
                {"documento_profesor": "001", "valor": "4.0"},
            ).status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        informes = self.client.get("/api/profesores/001/informes/")
        self.assertEqual(informes.status_code, status.HTTP_200_OK)
        self.assertEqual(informes.data[0]["resultado"], "Pendiente")
        self.assertIsNone(informes.data[0]["promedio"])

    def test_persona_abstracta_y_repositorios_aislados(self):
        from modelos.persona import Persona

        with self.assertRaises(TypeError):
            Persona("Test", "100", 25)

        repo_a = RepositorioEnMemoria()
        repo_b = RepositorioEnMemoria()
        repo_a.guardar("001", Profesor("Lina", "001", 32, "Ing", "P01", "Python"))
        self.assertIsNotNone(repo_a.buscar("001"))
        self.assertIsNone(repo_b.buscar("001"))
