import json
import os
import re

from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv

from models.schemas import ReporteAnalisis
from core.prompts import PROMPT_ANALISIS, PROMPT_TRADUCCION

load_dotenv()

modelo = ChatDeepSeek(
    model="deepseek-v4-flash",
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    temperature=0.1,
    extra_body={"thinking": {"type": "disabled"}},
)

modelo_estructurado = modelo.with_structured_output(
    ReporteAnalisis, strict=True, include_raw=True
)

cadena_analisis = PROMPT_ANALISIS | modelo_estructurado
cadena_traduccion = PROMPT_TRADUCCION | modelo_estructurado


def _reparar_json(args_crudos: str) -> dict | None:
    try:
        return json.loads(args_crudos)
    except json.JSONDecodeError:
        pass

    patron = re.search(r'("justificacion"\s*:\s*)([^"].*?)(\}\s*)$', args_crudos, re.DOTALL)
    if not patron:
        return None

    prefijo, valor, sufijo = patron.groups()
    valor_seguro = valor.strip().replace("\\", "\\\\").replace('"', '\\"')
    args_reparados = args_crudos[: patron.start()] + prefijo + f'"{valor_seguro}"' + sufijo

    try:
        return json.loads(args_reparados)
    except json.JSONDecodeError:
        return None


def _invocar_con_reparo(cadena, variables: dict, intentos: int = 5) -> ReporteAnalisis:
    for _ in range(intentos):
        resultado = cadena.invoke(variables)

        if resultado.get("parsed") is not None:
            return resultado["parsed"]

        raw_msg = resultado.get("raw")
        if raw_msg is not None and getattr(raw_msg, "invalid_tool_calls", None):
            args_crudos = raw_msg.invalid_tool_calls[0].get("args", "")
            reparado = _reparar_json(args_crudos)
            if reparado is not None:
                try:
                    return ReporteAnalisis(**reparado)
                except Exception:
                    pass

    raise ValueError("El modelo no pudo generar un resultado valido tras varios intentos.")


def analizar_cv(texto_cv: str, descripcion_puesto: str) -> dict:
    """
    Analiza el CV UNA SOLA VEZ en español (fuente de verdad) — puntuacion
    y cobertura_requisitos nacen del mismo razonamiento, garantizando que
    sean consistentes entre si. Genera de inmediato su traduccion al
    ingles. Ambas versiones se guardan juntas y nunca se vuelven a
    regenerar — el toggle de idioma en el frontend solo elige cual
    mostrar, sin volver a llamar a la IA.
    """
    reporte_es = _invocar_con_reparo(cadena_analisis, {
        "cv": texto_cv,
        "puesto": descripcion_puesto,
    })

    try:
        reporte_en = _invocar_con_reparo(cadena_traduccion, {
            "habilidades_detectadas": ", ".join(reporte_es.habilidades_detectadas),
            "habilidades_faltantes": ", ".join(reporte_es.habilidades_faltantes),
            "justificacion": reporte_es.justificacion,
            "puntuacion": reporte_es.puntuacion,
            "cobertura_requisitos": reporte_es.cobertura_requisitos,
        })
        # Los numeros nunca dependen de la traduccion del modelo — se
        # copian directo del analisis original en español, que es la
        # unica fuente de verdad para puntuacion y cobertura. Solo el
        # texto (habilidades, justificacion) pasa por el traductor.
        reporte_en.puntuacion = reporte_es.puntuacion
        reporte_en.cobertura_requisitos = reporte_es.cobertura_requisitos
        reporte_en.nombre_candidato = reporte_es.nombre_candidato
    except ValueError:
        reporte_en = reporte_es

    return {"es": reporte_es, "en": reporte_en}


if __name__ == "__main__":
    from core.pdf_reader import extraer_texto_cv

    cv_texto = extraer_texto_cv("data/mi_cv_prueba.pdf")
    puesto_ejemplo = """
    Backend Developer Remoto - España
    Requisitos: Python, FastAPI, PostgreSQL, Docker, experiencia con APIs REST.
    """

    resultado = analizar_cv(cv_texto, puesto_ejemplo)
    print("ES:", resultado["es"])
    print("EN:", resultado["en"])