"""Fábrica del servicio académico y manejo uniforme de errores de dominio/BD."""

from functools import wraps

from django.db import DatabaseError, IntegrityError, connection
from rest_framework import status
from rest_framework.response import Response

from almacenamiento.mysql import (
    RepositorioAprendicesMySQL,
    RepositorioCursosMySQL,
    RepositorioInscripcionesMySQL,
    RepositorioProfesoresMySQL,
)
from servicios.gestion_academica import GestionAcademica


def crear_gestion_academica() -> GestionAcademica:
    """Construye ``GestionAcademica`` conectado a los repositorios SQL activos."""
    return GestionAcademica(
        profesores=RepositorioProfesoresMySQL(),
        aprendices=RepositorioAprendicesMySQL(),
        cursos=RepositorioCursosMySQL(),
        inscripciones=RepositorioInscripcionesMySQL(),
    )


def verificar_conexion_bd() -> tuple[bool, str]:
    """Comprueba conectividad básica contra la base de datos configurada."""
    engine = connection.settings_dict.get("ENGINE", "")
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        return True, engine
    except DatabaseError:
        return False, engine


def manejar_errores_dominio(vista):
    """Traduce ``ValueError`` y errores de BD en respuestas JSON consistentes."""

    @wraps(vista)
    def wrapper(*args, **kwargs):
        try:
            return vista(*args, **kwargs)
        except ValueError as error:
            mensaje = str(error)
            codigo = (
                status.HTTP_404_NOT_FOUND
                if mensaje.endswith(("no encontrado.", "no encontrada."))
                else status.HTTP_400_BAD_REQUEST
            )
            return Response({"detail": mensaje}, status=codigo)
        except IntegrityError:
            return Response(
                {"detail": "Conflicto de integridad con registros existentes o relacionados."},
                status=status.HTTP_409_CONFLICT,
            )
        except DatabaseError:
            return Response(
                {"detail": "Error al consultar o persistir datos en la base de datos."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    return wrapper
