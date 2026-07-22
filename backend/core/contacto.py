import re

REGEX_EMAIL = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")

REGEX_TELEFONO = re.compile(
    r"(\+?\d{1,3}[\s.-]?)?(\(?\d{2,3}\)?[\s.-]?)?\d{3,4}[\s.-]?\d{4}"
)

REGEX_URL = re.compile(
    r"(https?://[^\s,;()]+|(?:www\.)?(?:github|linkedin|gitlab)\.com/[^\s,;()]+"
    r"|(?:www\.)?[a-zA-Z0-9-]+\.(?:dev|io|com|me|net|xyz)(?:/[^\s,;()]*)?)"
)


def _es_telefono_valido(candidato: str) -> bool:
    """Descarta coincidencias que en realidad son solo digitos sueltos
    de fechas, años, o numeros de pagina — exige al menos 8 digitos
    reales dentro del match."""
    digitos = re.sub(r"\D", "", candidato)
    return 8 <= len(digitos) <= 15


def _priorizar_enlace(enlaces: list[str]) -> str:
    """De todos los enlaces encontrados, prioriza github > linkedin >
    cualquier otro (portafolio personal, etc.) — el orden en que un
    reclutador normalmente los revisaria."""
    if not enlaces:
        return ""
    for patron in ("github.com", "linkedin.com"):
        for enlace in enlaces:
            if patron in enlace.lower():
                return enlace
    return enlaces[0]


def extraer_contacto(texto_cv: str) -> dict:
    """Extrae correo, telefono, y un enlace principal (GitHub/LinkedIn/
    portafolio) directo del texto del CV usando expresiones regulares —
    determinista y sin depender de que la IA "se acuerde" de incluirlos.
    """
    email_match = REGEX_EMAIL.search(texto_cv)
    correo = email_match.group(0) if email_match else ""

    telefono = ""
    for match in REGEX_TELEFONO.finditer(texto_cv):
        candidato = match.group(0)
        if _es_telefono_valido(candidato):
            telefono = candidato.strip()
            break

    enlaces_crudos = REGEX_URL.findall(texto_cv)
    # findall con grupos anidados a veces devuelve tuplas — nos quedamos
    # solo con URLs que no sean en realidad el correo ya capturado.
    enlaces = [e for e in enlaces_crudos if correo not in e]
    enlace = _priorizar_enlace(enlaces)
    if enlace and not enlace.startswith("http"):
        enlace = "https://" + enlace

    return {"correo": correo, "telefono": telefono, "enlace": enlace}
