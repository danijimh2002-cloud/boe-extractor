"""Método 1: saca los campos con patrones de texto, sin IA. Es la referencia a superar."""
import re

from src.preparar import CAMPOS

ORDINAL = r"^«?(Primero|Segundo|Tercero|Cuarto|Quinto|Sexto|Séptimo|Octavo|Noveno|Décimo)\b\s*[.:]?\s*"
MESES = ("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre").split()
NUMEROS = {p: n for n, p in enumerate(
    "uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis "
    "diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco "
    "veintiséis veintisiete veintiocho veintinueve treinta".split(), start=1)}
NUMEROS.update({"un": 1, "tercer": 3, "quinto": 5, "décimo": 10})
IMPORTE = r"(\d{1,3}(?:\.\d{3})+(?:[.,]\d{1,2})?|\d+(?:,\d{1,2})?)\s*(?:\.-)?\s*(?:de\s+)?(?:€|euros)"
ORGANOS = r"(Secretaría|Dirección|Presidencia|Mando|Museo|Centro|Servicio|Ministerio|Instituto|Consejo|Agencia)"
FIN_ORGANO = r"(?= de \d| de fecha|,? O\.A\.|,? por (?:la|el) que|,? mediante|, se |$)"


def secciones(lineas: list[str]) -> list[list[str]]:
    """Parte el documento por los apartados «Primero», «Segundo»... La 1.ª línea de cada uno es el encabezado."""
    grupos = []
    for linea in lineas:
        if re.match(ORDINAL, linea):
            grupos.append([re.sub(ORDINAL, "", linea)])
        elif linea.startswith("Madrid,"):
            break
        elif grupos:
            grupos[-1].append(linea)
    return grupos


def _seccion(apartados, patron: str) -> str | None:
    """Texto del primer apartado cuyo encabezado casa con el patrón."""
    for apartado in apartados:
        if re.search(patron, apartado[0][:80], re.I):
            return " ".join(apartado)
    return None


def tipo(titulo: str) -> str:
    return "modificacion" if re.search(r"modifica|nueva cuantía", titulo, re.I) else "convocatoria"


def organismo(titulo: str, contenido: str) -> str | None:
    encontrado = re.search(rf"(?:de la|del|, la) ({ORGANOS}\b.*?){FIN_ORGANO}", titulo)
    if encontrado:
        return encontrado.group(1).rstrip(" ,.")
    nombre = r"(?:de|del|para) [A-ZÁÉÍÓÚ]\w+(?:(?: |, | y | e | de )[A-ZÁÉÍÓÚ]\w+)*"
    encontrado = re.search(rf"Minist(?:ro|ra|erio) ({nombre})", contenido)
    return f"Ministerio {encontrado.group(1)}" if encontrado else None


def plazo(apartados) -> tuple[int | None, str | None, str | None]:
    """(número, unidad, fecha límite) del apartado sobre el plazo de solicitudes."""
    texto = None
    for apartado in apartados:
        encabezado = apartado[0][:80].lower()
        if "plazo" in encabezado and "ejecución" not in encabezado:
            texto = " ".join(apartado)
            break
    if texto is None:
        return None, None, None

    meses = "|".join(MESES)
    fecha = re.search(rf"(?:finalizará|hasta)(?: el)?(?: día)?(?: \w+)? (\d{{1,2}}) de ({meses})"
                      r"(?: de (\d{4})| del mismo año)", texto, re.I)
    if fecha:
        anios = re.findall(r"\b20\d\d\b", texto[:fecha.end()])
        anio = fecha.group(3) or (anios[-1] if anios else None)
        if anio:
            return None, None, f"{anio}-{MESES.index(fecha.group(2).lower()) + 1:02d}-{int(fecha.group(1)):02d}"

    palabra = "|".join(sorted(NUMEROS, key=len, reverse=True))
    cuenta = re.search(rf"\b(\d{{1,2}}|{palabra})\b(?: \(\d+\))? (días?|meses|mes)\b(?: \(\d+\))?"
                       r"(?: (hábil|hábiles|naturales|natural))?", texto, re.I)
    if not cuenta:
        return None, None, None
    valor = cuenta.group(1).lower()
    numero = int(valor) if valor.isdigit() else NUMEROS[valor]
    if cuenta.group(2).lower().startswith("mes"):
        return numero, "meses", None
    clase = (cuenta.group(3) or "").lower()
    unidad = "dias_habiles" if clase.startswith("há") else "dias_naturales" if clase else None
    return numero, unidad, None


def _numero(texto: str) -> int | float:
    """«186.592.446,25» -> 186592446.25. Un punto o coma final con 1-2 cifras son decimales."""
    decimales = re.search(r"[.,](\d{1,2})$", texto)
    entero = texto[:decimales.start()] if decimales else texto
    valor = float(entero.replace(".", "") + ("." + decimales.group(1) if decimales else ""))
    return int(valor) if valor.is_integer() else valor


def cuantia_total(apartados, contenido: str) -> int | float | None:
    fijada = re.search(rf"queda fijada en {IMPORTE}", contenido)
    if fijada:
        return _numero(fijada.group(1))
    texto = _seccion(apartados, r"cuantía|importe|crédito|financiación")
    if texto is None or "cuantías totales" in texto.lower():
        return None
    for frase in re.split(r"(?<=\.)\s+(?=[A-ZÁ])", texto):
        importe = re.search(IMPORTE, frase)
        if importe and "matrícula" not in frase.lower():
            return _numero(importe.group(1))
    return None


def cuantia_max(contenido: str) -> int | float | None:
    pistas = (r"cada beneficiario|por beneficiario|por proyecto|por alumno|cada uno de los|importe individual|"
              r"cuantía del premio|importe de la ayuda|de la beca asciende")
    importes = [_numero(m) for frase in re.split(r"(?<=\.)\s+(?=[A-ZÁ])|\n|, (?=con )", contenido)
                if re.search(pistas, frase, re.I) and "mensual" not in frase.lower()
                for m in re.findall(IMPORTE, frase)]
    return max(importes) if importes else None


def beneficiarios(apartados) -> str | None:
    for apartado in apartados:
        if not re.match(r"(Entidades )?(beneficiari|solicitantes|participantes)", apartado[0], re.I):
            continue
        # La frase puede ir en la misma línea del encabezado («Beneficiarios: centros...») o debajo.
        resto = re.sub(r"^[^.:]*(?:[.:]\s*|$)", "", apartado[0])
        if apartado[0].lower().startswith("entidades solicitantes"):
            resto = ""
        lineas = ([resto] if resto else []) + apartado[1:]
        if not lineas:
            return None
        frase = [lineas[0]]
        if lineas[0].endswith(":"):
            for linea in lineas[1:]:
                if not re.match(r"([a-z]\)|\d+\.|-)\s", linea):
                    break
                frase.append(linea)
        return " ".join(frase)
    return None


def extraer(documento: str) -> dict:
    """Recibe el texto de datos/crudo/<id>.txt (título en la primera línea) y devuelve los campos."""
    lineas = [l.strip() for l in documento.splitlines() if l.strip()]
    titulo, contenido = lineas[0], "\n".join(lineas[1:])
    apartados = secciones(lineas[1:])
    numero, unidad, fecha = plazo(apartados)
    valores = (tipo(titulo), organismo(titulo, contenido), numero, unidad, fecha,
               cuantia_total(apartados, contenido), cuantia_max(contenido), beneficiarios(apartados))
    return dict(zip(CAMPOS, valores))
