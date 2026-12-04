"""Vistas REST del sistema de gestión académica."""

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from modelos.aprendiz import Aprendiz
from modelos.curso import MODALIDADES
from modelos.profesor import Profesor
from servicios.informes import datos_resumen_academico, resumen_academico

from .serializers import (
    AprendizInputSerializer,
    CursoInputSerializer,
    EstadoInscripcionInputSerializer,
    InscripcionInputSerializer,
    NotaInputSerializer,
    ProfesorInputSerializer,
    serializar_aprendiz,
    serializar_curso,
    serializar_inscripcion,
    serializar_profesor,
    validar_entrada,
)
from .servicios import (
    crear_gestion_academica,
    manejar_errores_dominio,
    verificar_conexion_bd,
)


def _serializar_informe(inscripcion) -> dict:
    datos = datos_resumen_academico(inscripcion)
    datos["resumen"] = resumen_academico(inscripcion)
    return datos


@api_view(["GET"])
def health_check(request):
    conectado, engine = verificar_conexion_bd()
    if not conectado:
        return Response(
            {
                "status": "error",
                "database": "unreachable",
                "engine": engine,
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return Response(
        {
            "status": "ok",
            "database": "ok",
            "engine": engine,
            "mensaje": "API Sistema de Gestión Académica funcionando",
        }
    )


@api_view(["GET"])
def listar_modalidades(request):
    return Response(
        [{"codigo": codigo, "nombre": nombre} for codigo, nombre in MODALIDADES.items()]
    )


@api_view(["GET", "POST"])
@manejar_errores_dominio
def profesores_coleccion(request):
    gestion = crear_gestion_academica()
    if request.method == "GET":
        return Response([serializar_profesor(p) for p in gestion.listar_profesores()])

    datos = validar_entrada(ProfesorInputSerializer, request.data)
    profesor = Profesor(
        datos["nombre"],
        datos["documento"],
        datos["edad"],
        datos["profesion"],
        datos["codigo"],
        datos["especialidad"],
    )
    gestion.registrar_profesor(profesor)
    return Response(serializar_profesor(profesor), status=status.HTTP_201_CREATED)


@api_view(["GET"])
@manejar_errores_dominio
def profesor_detalle(request, documento: str):
    gestion = crear_gestion_academica()
    profesor = gestion.buscar_profesor(documento)
    return Response(serializar_profesor(profesor))


@api_view(["GET"])
@manejar_errores_dominio
def profesor_cursos(request, documento: str):
    gestion = crear_gestion_academica()
    cursos = gestion.cursos_del_profesor(documento)
    return Response([serializar_curso(c) for c in cursos])


@api_view(["GET"])
@manejar_errores_dominio
def profesor_informes(request, documento: str):
    gestion = crear_gestion_academica()
    codigo_curso = request.query_params.get("codigo_curso")
    if codigo_curso:
        inscripciones = gestion.inscripciones_para_profesor(documento, codigo_curso)
    else:
        cursos = gestion.cursos_del_profesor(documento)
        inscripciones = tuple(
            inscripcion
            for curso in cursos
            for inscripcion in gestion.inscripciones_del_curso(curso.codigo)
        )
    return Response([_serializar_informe(inscripcion) for inscripcion in inscripciones])


@api_view(["GET", "POST"])
@manejar_errores_dominio
def aprendices_coleccion(request):
    gestion = crear_gestion_academica()
    if request.method == "GET":
        return Response([serializar_aprendiz(a) for a in gestion.listar_aprendices()])

    datos = validar_entrada(AprendizInputSerializer, request.data)
    aprendiz = Aprendiz(
        datos["nombre"],
        datos["documento"],
        datos["edad"],
        datos["contacto"],
    )
    gestion.registrar_aprendiz(aprendiz)
    return Response(serializar_aprendiz(aprendiz), status=status.HTTP_201_CREATED)


@api_view(["GET"])
@manejar_errores_dominio
def aprendiz_detalle(request, documento: str):
    gestion = crear_gestion_academica()
    aprendiz = gestion.buscar_aprendiz(documento)
    return Response(serializar_aprendiz(aprendiz))


@api_view(["GET"])
@manejar_errores_dominio
def aprendiz_inscripciones(request, documento: str):
    gestion = crear_gestion_academica()
    inscripciones = gestion.inscripciones_del_aprendiz(documento)
    return Response([serializar_inscripcion(i) for i in inscripciones])


@api_view(["GET", "POST"])
@manejar_errores_dominio
def cursos_coleccion(request):
    gestion = crear_gestion_academica()
    if request.method == "GET":
        return Response([serializar_curso(c) for c in gestion.listar_cursos()])

    datos = validar_entrada(CursoInputSerializer, request.data)
    gestion.registrar_curso(
        datos["codigo"],
        datos["nombre"],
        datos["descripcion"],
        datos["horas"],
        datos["modalidad"],
        datos["documento_profesor"],
    )
    curso = gestion.buscar_curso(datos["codigo"])
    return Response(serializar_curso(curso), status=status.HTTP_201_CREATED)


@api_view(["GET"])
@manejar_errores_dominio
def curso_detalle(request, codigo: str):
    gestion = crear_gestion_academica()
    curso = gestion.buscar_curso(codigo)
    return Response(serializar_curso(curso))


@api_view(["GET"])
@manejar_errores_dominio
def curso_inscripciones(request, codigo: str):
    gestion = crear_gestion_academica()
    inscripciones = gestion.inscripciones_del_curso(codigo)
    return Response([serializar_inscripcion(i) for i in inscripciones])


@api_view(["GET", "POST"])
@manejar_errores_dominio
def inscripciones_coleccion(request):
    gestion = crear_gestion_academica()
    if request.method == "GET":
        # Reutiliza el listado completo del repositorio mediante cursos o directo si no hay filtro.
        inscripciones = tuple(
            inscripcion
            for curso in gestion.listar_cursos()
            for inscripcion in gestion.inscripciones_del_curso(curso.codigo)
        )
        return Response([serializar_inscripcion(i) for i in inscripciones])

    datos = validar_entrada(InscripcionInputSerializer, request.data)
    gestion.inscribir(datos["documento_aprendiz"], datos["codigo_curso"])
    inscripcion = gestion.buscar_inscripcion(datos["documento_aprendiz"], datos["codigo_curso"])
    return Response(serializar_inscripcion(inscripcion), status=status.HTTP_201_CREATED)


@api_view(["GET"])
@manejar_errores_dominio
def inscripcion_detalle(request, documento_aprendiz: str, codigo_curso: str):
    gestion = crear_gestion_academica()
    inscripcion = gestion.buscar_inscripcion(documento_aprendiz, codigo_curso)
    return Response(serializar_inscripcion(inscripcion))


@api_view(["PATCH"])
@manejar_errores_dominio
def inscripcion_estado(request, documento_aprendiz: str, codigo_curso: str):
    gestion = crear_gestion_academica()
    datos = validar_entrada(EstadoInscripcionInputSerializer, request.data)
    gestion.cambiar_estado_inscripcion(documento_aprendiz, codigo_curso, datos["estado"])
    inscripcion = gestion.buscar_inscripcion(documento_aprendiz, codigo_curso)
    return Response(serializar_inscripcion(inscripcion))


@api_view(["GET", "POST"])
@manejar_errores_dominio
def inscripcion_notas(request, documento_aprendiz: str, codigo_curso: str):
    gestion = crear_gestion_academica()
    if request.method == "GET":
        documento_profesor = request.query_params.get("documento_profesor", "").strip()
        if not documento_profesor:
            return Response(
                {"detail": "El parámetro de consulta 'documento_profesor' es obligatorio."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        notas = gestion.consultar_notas(documento_profesor, documento_aprendiz, codigo_curso)
        return Response(
            {
                "aprendiz_documento": documento_aprendiz.strip(),
                "curso_codigo": codigo_curso.strip(),
                "notas": [str(valor) for valor in notas],
            }
        )

    datos = validar_entrada(NotaInputSerializer, request.data)
    gestion.registrar_nota(
        datos["documento_profesor"],
        documento_aprendiz,
        codigo_curso,
        datos["valor"],
    )
    inscripcion = gestion.buscar_inscripcion(documento_aprendiz, codigo_curso)
    return Response(serializar_inscripcion(inscripcion), status=status.HTTP_201_CREATED)


@api_view(["PUT", "PATCH"])
@manejar_errores_dominio
def inscripcion_nota_detalle(request, documento_aprendiz: str, codigo_curso: str, posicion: int):
    gestion = crear_gestion_academica()
    datos = validar_entrada(NotaInputSerializer, request.data)
    gestion.modificar_nota(
        datos["documento_profesor"],
        documento_aprendiz,
        codigo_curso,
        posicion,
        datos["valor"],
    )
    inscripcion = gestion.buscar_inscripcion(documento_aprendiz, codigo_curso)
    return Response(serializar_inscripcion(inscripcion))


@api_view(["GET"])
@manejar_errores_dominio
def inscripcion_informe(request, documento_aprendiz: str, codigo_curso: str):
    gestion = crear_gestion_academica()
    inscripcion = gestion.buscar_inscripcion(documento_aprendiz, codigo_curso)
    return Response(_serializar_informe(inscripcion))
