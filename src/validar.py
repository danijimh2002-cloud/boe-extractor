"""Tercer método: el modelo local y, después, comprobaciones sin IA sobre su respuesta.

Las comprobaciones salen de los fallos vistos en los documentos de desarrollo.
"""
import re

from src import reglas

CIFRA = r"\d{1,3}(?:\.\d{3})+(?:,\d{1,2}(?!\d))?|\d+(?:,\d{1,2}(?!\d))?"
# «Primero. Beneficiarios:» delante de la frase, cuando va todo en la misma línea.
ENCABEZADO = (rf"^(?:{reglas.ORDINAL[1:]})?(?:(?:Entidades )?[Bb]eneficiari[^.:]{{0,40}}(?:[.:]\s*|$))?")
MARCA_DE_LISTA = r"([a-z]\)|\d+\.|-)\s"


def _cifras(frase: str) -> set[float]:
    halladas = {float(reglas._numero(c)) for c in re.findall(CIFRA, frase)}
    for c in re.findall(rf"({CIFRA}) millones", frase):
        halladas.add(float(reglas._numero(c)) * 1_000_000)
    return halladas


def _solo_mensual(valor: float, documento: str) -> bool:
    """True si todas las frases donde sale la cifra hablan de una mensualidad."""
    frases = [f for f in re.split(r"(?<=\.)\s+(?=[A-ZÁ])|\n", documento) if valor in _cifras(f)]
    return bool(frases) and all(re.search(r"mensual|al mes", f, re.I) for f in frases)


def _un_solo_beneficiario(titulo: str) -> bool:
    return bool(re.search(r"\b(la beca|el premio|la subvención a)\b", titulo, re.I))


def _parrafo(frase: str, documento: str) -> str:
    """El párrafo completo del texto en el que empieza la frase del modelo."""
    lineas = [" ".join(l.split()) for l in documento.splitlines() if l.strip()]
    buscada = " ".join(frase.split())
    for n, linea in enumerate(lineas[1:], 1):
        limpia = re.sub(ENCABEZADO, "", linea)
        # El modelo puede haber cortado el párrafo, o haber seguido con el siguiente.
        if buscada[:40] not in linea and not (len(limpia) > 15 and buscada.startswith(limpia)):
            continue
        parrafo = [limpia]
        if parrafo[0].endswith(":"):
            for siguiente in lineas[n + 1:]:
                if not re.match(MARCA_DE_LISTA, siguiente):
                    break
                parrafo.append(siguiente)
        return " ".join(parrafo) or frase
    return frase


def validar(prediccion: dict, documento: str) -> dict:
    """Devuelve una copia corregida de la respuesta del modelo."""
    r = dict(prediccion)
    cifras = _cifras(documento)
    for campo in ("cuantia_total", "cuantia_max_beneficiario"):
        if r[campo] is not None and float(r[campo]) not in cifras:
            r[campo] = None

    otras = reglas.extraer(documento)
    if r["plazo_numero"] is None:
        r["plazo_numero"] = otras["plazo_numero"]
    if r["plazo_unidad"] is None and r["plazo_numero"] == otras["plazo_numero"]:
        r["plazo_unidad"] = otras["plazo_unidad"]
    for campo in ("cuantia_total", "cuantia_max_beneficiario"):
        if r[campo] is None:
            r[campo] = otras[campo]

    maximo = r["cuantia_max_beneficiario"]
    if maximo is not None:
        titulo = documento.strip().splitlines()[0]
        if _solo_mensual(float(maximo), documento) or (
                maximo == r["cuantia_total"] and not _un_solo_beneficiario(titulo)):
            r["cuantia_max_beneficiario"] = None

    if r["beneficiarios"]:
        r["beneficiarios"] = _parrafo(r["beneficiarios"], documento)
    return r
