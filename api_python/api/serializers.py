"""Serializadores de entrada y salida para la API del sistema académico."""

from rest_framework import serializers

from modelos.aprendiz import Aprendiz
from modelos.curso import Curso
from modelos.inscripcion import Inscripcion
from modelos.profesor import Profesor


class ProfesorInputSerializer(serializers.Serializer):
    nombre = serializers.CharField(trim_whitespace=False)
    documento = serializers.CharField(trim_whitespace=False)
    edad = serializers.IntegerField()
    profesion = serializers.CharField(trim_whitespace=False)
    codigo = serializers.CharField(trim_whitespace=False)
    especialidad = serializers.CharField(trim_whitespace=False)


class AprendizInputSerializer(serializers.Serializer):
    nombre = serializers.CharField(trim_whitespace=False)
    documento = serializers.CharField(trim_whitespace=False)
    edad = serializers.IntegerField()
    contacto = serializers.CharField(trim_whitespace=False)


class CursoInputSerializer(serializers.Serializer):
    codigo = serializers.CharField(trim_whitespace=False)
    nombre = serializers.CharField(trim_whitespace=False)
    descripcion = serializers.CharField(trim_whitespace=False)
    horas = serializers.IntegerField()
    modalidad = serializers.CharField(trim_whitespace=False)
    documento_profesor = serializers.CharField(trim_whitespace=False)


class InscripcionInputSerializer(serializers.Serializer):
    documento_aprendiz = serializers.CharField(trim_whitespace=False)
    codigo_curso = serializers.CharField(trim_whitespace=False)


class EstadoInscripcionInputSerializer(serializers.Serializer):
    estado = serializers.CharField(trim_whitespace=False)


class NotaInputSerializer(serializers.Serializer):
    documento_profesor = serializers.CharField(trim_whitespace=False)
    valor = serializers.CharField(trim_whitespace=False)


def validar_entrada(serializer_cls, data) -> dict:
    """Valida estructura y tipos básicos de entrada con DRF."""
    serializer = serializer_cls(data=data)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


def serializar_profesor(profesor: Profesor) -> dict:
    return {
        "documento": profesor.documento,
        "nombre": profesor.nombre,
        "edad": profesor.edad,
        "rol": profesor.obtener_rol(),
        "codigo": profesor.codigo,
        "profesion": profesor.profesion,
        "especialidad": profesor.especialidad,
    }


def serializar_aprendiz(aprendiz: Aprendiz) -> dict:
    return {
        "documento": aprendiz.documento,
        "nombre": aprendiz.nombre,
        "edad": aprendiz.edad,
        "rol": aprendiz.obtener_rol(),
        "contacto": aprendiz.contacto,
    }


def serializar_curso(curso: Curso) -> dict:
    return {
        "codigo": curso.codigo,
        "nombre": curso.nombre,
        "descripcion": curso.descripcion,
        "horas": curso.horas,
        "modalidad": curso.modalidad,
        "modalidad_nombre": curso.modalidad_nombre,
        "profesor_documento": curso.profesor.documento,
        "profesor_nombre": curso.profesor.nombre,
    }


def serializar_inscripcion(inscripcion: Inscripcion) -> dict:
    return {
        "aprendiz_documento": inscripcion.aprendiz.documento,
        "aprendiz_nombre": inscripcion.aprendiz.nombre,
        "curso_codigo": inscripcion.curso.codigo,
        "curso_nombre": inscripcion.curso.nombre,
        "fecha": inscripcion.fecha.isoformat(),
        "estado": inscripcion.estado,
        "notas": [str(valor) for valor in inscripcion.notas],
    }
