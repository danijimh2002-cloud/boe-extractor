"""Segundo método: un modelo pequeño que se ejecuta en el propio ordenador con Ollama.

Las instrucciones salen de la guía de etiquetado tal como estaba al congelar las reglas
(commit 3b161c5), para que los dos métodos partan de la misma información.
Solo se ajustan mirando los documentos de desarrollo.
"""
import hashlib
import json
import time
import urllib.request
from pathlib import Path

from src.preparar import CAMPOS

MODELO = "qwen3.5:4b"
URL = "http://localhost:11434/api/chat"

INSTRUCCIONES = """Extraes datos de convocatorias de ayudas publicadas en el BOE.
La regla de oro: solo lo que dice el texto; si no aparece, null.

Campos:
- tipo: "convocatoria" o "modificacion" (cambia una cuantía o un plazo de una convocatoria anterior).
- organismo: el órgano que firma, copiado tal como aparece en el título, con su cargo y sus tildes: en "Resolución de la Dirección del Instituto X" es "Dirección del Instituto X", no "Instituto X"; en "Resolución de la Secretaría General de Y" es "Secretaría General de Y", no el ministerio. Si el título solo dice "Orden", el ministerio que se mencione en el texto.
- plazo_numero: el número del plazo de solicitud, esté en cifras o en letras: "Diez días" es 10, "veinte días hábiles" es 20, "dos meses" es 2. Anótalo siempre que el texto diga cuánto dura el plazo. Solo es null (y plazo_unidad también) cuando no dice ninguna duración y únicamente da fechas concretas: no cuentes los días entre fechas.
- plazo_unidad: "dias_habiles", "dias_naturales" o "meses".
- plazo_fecha_fin: solo si el texto da una fecha límite, en formato "AAAA-MM-DD".
- cuantia_total: total vigente de la convocatoria, en euros y sin separador de miles (decimales con punto). En una modificación, el total actualizado, no lo que se añade. "La cuantía máxima de las ayudas convocadas" o "destinada a financiar la convocatoria" es este total. "12.000.000,00 euros" es 12000000.
- cuantia_max_beneficiario: máximo por beneficiario, proyecto o premio, aunque esté fuera del apartado "Cuantía". La cuantía máxima de toda la convocatoria NO es este dato: si el texto no dice un máximo para cada uno, es null.
- beneficiarios: copia literal del primer párrafo del apartado "Beneficiarios", entero: desde su primera palabra (incluido "Podrán ser beneficiarias...") hasta el final del párrafo, sin resumir ni recortar.

Casos dudosos:
1. Un solo premio, beca o entidad beneficiaria: cuantia_max_beneficiario es igual a cuantia_total.
2. No se calcula: si el total solo sale de sumar o multiplicar cifras, cuantia_total es null.
3. Solo dan una mensualidad: cuantia_max_beneficiario es null.
4. Varios máximos según el tipo de proyecto: se anota el más alto.
5. Días sin decir si son hábiles o naturales: se anota el número y plazo_unidad es null.
6. "Finalizará el tercer día hábil": 3 y "dias_habiles".
7. Si el primer párrafo de beneficiarios es un título, se toma el que dice quién puede pedirla; si solo presenta una lista, se incluye la lista, con los puntos separados por un espacio.

Responde solo con el JSON."""


def _o_nulo(tipo: str, **extra) -> dict:
    return {"anyOf": [{"type": tipo, **extra}, {"type": "null"}]}


ESQUEMA = {
    "type": "object",
    "properties": {
        "tipo": _o_nulo("string", enum=["convocatoria", "modificacion"]),
        "organismo": _o_nulo("string"),
        "plazo_numero": _o_nulo("integer"),
        "plazo_unidad": _o_nulo("string", enum=["dias_habiles", "dias_naturales", "meses"]),
        "plazo_fecha_fin": _o_nulo("string"),
        "cuantia_total": _o_nulo("number"),
        "cuantia_max_beneficiario": _o_nulo("number"),
        "beneficiarios": _o_nulo("string"),
    },
    "required": list(CAMPOS),
}


def peticion(texto: str) -> dict:
    return {
        "model": MODELO,
        "messages": [{"role": "system", "content": INSTRUCCIONES},
                     {"role": "user", "content": texto}],
        "format": ESQUEMA,
        "stream": False,
        "think": False,   # sin razonamiento previo: en procesador tardaría mucho más
        "options": {"temperature": 0, "num_ctx": 8192},
    }


def enviar_a_ollama(datos: dict) -> dict:
    pedido = urllib.request.Request(URL, data=json.dumps(datos).encode("utf-8"),
                                    headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=900) as r:
        return json.load(r)


def extraer(texto: str, enviar=enviar_a_ollama) -> dict:
    """Los ocho campos. Una respuesta que no se entiende cuenta como todo vacío."""
    contenido = enviar(peticion(texto))["message"]["content"]
    try:
        leido = json.loads(contenido)
    except json.JSONDecodeError:
        leido = {}
    if not isinstance(leido, dict):
        leido = {}
    return {c: None if leido.get(c) in ("", "null") else leido.get(c) for c in CAMPOS}


def _huella() -> str:
    """Cambia si cambia el modelo, las instrucciones o el formato pedido."""
    return hashlib.sha256((MODELO + INSTRUCCIONES + json.dumps(ESQUEMA)).encode("utf-8")).hexdigest()[:12]


def predecir(textos: dict[str, str], ruta: Path, extraer=extraer) -> dict:
    """Pregunta solo por lo que falta y guarda tras cada documento, porque es lento."""
    guardado = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}
    if guardado.get("huella") != _huella():
        guardado = {"huella": _huella(), "modelo": MODELO, "predicciones": {}}
    hechas = guardado["predicciones"]
    for numero, (i, texto) in enumerate(textos.items(), 1):
        if i in hechas:
            continue
        inicio = time.monotonic()
        hechas[i] = extraer(texto)
        ruta.write_text(json.dumps(guardado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{numero}/{len(textos)} {i}: {time.monotonic() - inicio:.0f} s", flush=True)
    return {i: hechas[i] for i in textos}
