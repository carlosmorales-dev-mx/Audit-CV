import fitz  # PyMuPDF

def extraer_texto_cv(ruta_pdf: str) -> str:
    """
    Extrae el texto completo de un CV en PDF.
    Devuelve el texto plano concatenado de todas las páginas.
    """
    documento = fitz.open(ruta_pdf)
    texto_completo = ""

    for pagina in documento:
        texto_completo += pagina.get_text()

    documento.close()

    if not texto_completo.strip():
        raise ValueError("El PDF no contiene texto extraíble (¿es una imagen escaneada?)")

    return texto_completo.strip()