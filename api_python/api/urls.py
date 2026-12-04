"""Rutas REST de la aplicación ``api``."""

from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health_check, name="health-check"),
    path("modalidades/", views.listar_modalidades, name="modalidades-list"),
    path("profesores/", views.profesores_coleccion, name="profesores-list"),
    path("profesores/<str:documento>/", views.profesor_detalle, name="profesor-detail"),
    path("profesores/<str:documento>/cursos/", views.profesor_cursos, name="profesor-cursos"),
    path("profesores/<str:documento>/informes/", views.profesor_informes, name="profesor-informes"),
    path("aprendices/", views.aprendices_coleccion, name="aprendices-list"),
    path("aprendices/<str:documento>/", views.aprendiz_detalle, name="aprendiz-detail"),
    path(
        "aprendices/<str:documento>/inscripciones/",
        views.aprendiz_inscripciones,
        name="aprendiz-inscripciones",
    ),
    path("cursos/", views.cursos_coleccion, name="cursos-list"),
    path("cursos/<str:codigo>/", views.curso_detalle, name="curso-detail"),
    path("cursos/<str:codigo>/inscripciones/", views.curso_inscripciones, name="curso-inscripciones"),
    path("inscripciones/", views.inscripciones_coleccion, name="inscripciones-list"),
    path(
        "inscripciones/<str:documento_aprendiz>/<str:codigo_curso>/",
        views.inscripcion_detalle,
        name="inscripcion-detail",
    ),
    path(
        "inscripciones/<str:documento_aprendiz>/<str:codigo_curso>/estado/",
        views.inscripcion_estado,
        name="inscripcion-estado",
    ),
    path(
        "inscripciones/<str:documento_aprendiz>/<str:codigo_curso>/notas/",
        views.inscripcion_notas,
        name="inscripcion-notas",
    ),
    path(
        "inscripciones/<str:documento_aprendiz>/<str:codigo_curso>/notas/<int:posicion>/",
        views.inscripcion_nota_detalle,
        name="inscripcion-nota-detail",
    ),
    path(
        "inscripciones/<str:documento_aprendiz>/<str:codigo_curso>/informe/",
        views.inscripcion_informe,
        name="inscripcion-informe",
    ),
]
