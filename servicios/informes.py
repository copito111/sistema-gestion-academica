from decimal import Decimal

from modelos.inscripcion import Inscripcion


MINIMO_NOTAS = 3
NOTA_APROBACION = Decimal("3.0")


def calcular_promedio(notas: tuple[Decimal, ...]) -> Decimal | None:
    if len(notas) < MINIMO_NOTAS:
        return None
    return sum(notas) / len(notas)


def datos_resumen_academico(inscripcion: Inscripcion) -> dict:
    """Construye los datos estructurados del rendimiento académico de una inscripción."""
    notas = inscripcion.notas
    promedio = calcular_promedio(notas)
    if promedio is None:
        resultado = "Pendiente"
        promedio_redondeado = None
    else:
        resultado = "Aprobado" if promedio >= NOTA_APROBACION else "Reprobado"
        promedio_redondeado = f"{promedio:.2f}"
    return {
        "aprendiz_documento": inscripcion.aprendiz.documento,
        "aprendiz_nombre": inscripcion.aprendiz.nombre,
        "curso_codigo": inscripcion.curso.codigo,
        "curso_nombre": inscripcion.curso.nombre,
        "estado": inscripcion.estado,
        "cantidad_notas": len(notas),
        "notas": [str(valor) for valor in notas],
        "promedio": promedio_redondeado,
        "resultado": resultado,
    }


def resumen_academico(inscripcion: Inscripcion) -> str:
    datos = datos_resumen_academico(inscripcion)
    notas = inscripcion.notas
    texto_notas = ", ".join(f"{posicion}) {valor}" for posicion, valor in enumerate(notas, 1))
    encabezado = (
        f"{datos['aprendiz_nombre']} ({datos['aprendiz_documento']}) | "
        f"{datos['curso_nombre']} ({datos['curso_codigo']}) | "
        f"Inscripción {datos['estado']} | Notas {texto_notas or 'sin notas'}"
    )
    if datos["promedio"] is None:
        return f"{encabezado} | {datos['resultado']}"
    return f"{encabezado} | Promedio {datos['promedio']} | {datos['resultado']}"
