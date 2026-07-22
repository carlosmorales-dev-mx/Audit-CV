from pydantic import BaseModel, Field

class ReporteAnalisis(BaseModel):
    nombre_candidato: str = Field(
        description=(
            "Nombre completo de la persona dueña de este CV, extraido "
            "directamente del texto del documento (normalmente aparece al "
            "inicio o en una seccion de datos personales/contacto). Si "
            "genuinamente no logras identificar un nombre real en el "
            "texto, deja este campo como cadena vacia, no inventes uno."
        )
    )
    puntuacion: int = Field(
        description="Que tan bien encaja el CV con el puesto, del 1 al 10",
        ge=1, le=10
    )
    cobertura_requisitos: int = Field(
        description=(
            "Porcentaje (0-100) de que tan bien el candidato cubre los "
            "requisitos del puesto. DEBE ser coherente con la puntuacion: "
            "no lo calcules contando habilidades sueltas, calcula que "
            "proporcion de los requisitos IMPORTANTES realmente cumple, "
            "usando el mismo juicio con el que decidiste la puntuacion. "
            "Ambos numeros deben contar la misma historia (ej. si diste "
            "7/10, la cobertura no deberia ser 93%, deberia rondar un "
            "rango similar y consistente)."
        ),
        ge=0, le=100
    )
    habilidades_detectadas: list[str] = Field(
        description="Habilidades tecnicas encontradas en el CV que coinciden con el puesto"
    )
    habilidades_faltantes: list[str] = Field(
        description="Habilidades que pide el puesto pero no aparecen en el CV"
    )
    justificacion: str = Field(
        description="Explicacion breve de por que se dio esa puntuacion"
    )
