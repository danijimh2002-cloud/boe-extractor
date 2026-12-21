"""Paso 1: descarga extractos de convocatorias de ayudas y becas del BOE (datos abiertos).

Uso (PowerShell):
    python -m src.descargar --cuantos 10

Guarda cada documento como texto limpio en datos/crudo/<identificador>.txt.
Fuente: Agencia Estatal Boletín Oficial del Estado, https://www.boe.es
"""
import argparse
import json
import re
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path

SUMARIO = "https://www.boe.es/datosabiertos/api/boe/sumario/{}"
SALIDA = Path(__file__).resolve().parent.parent / "datos" / "crudo"
MAX_DIAS = 365


def leer(url: str) -> str:
    peticion = urllib.request.Request(url, headers={"User-Agent": "boe-reader/1.0", "Accept": "application/json, application/xml"})
    time.sleep(0.5)   # no saturar el servidor
    with urllib.request.urlopen(peticion, timeout=60) as r:
        return r.read().decode("utf-8")


def _anuncios(nodo):
    """Recorre el sumario (diccionarios y listas anidados) y devuelve cada anuncio."""
    if isinstance(nodo, dict):
        if "identificador" in nodo and "url_xml" in nodo:
            yield nodo
        for valor in nodo.values():
            yield from _anuncios(valor)
    elif isinstance(nodo, list):
        for valor in nodo:
            yield from _anuncios(valor)


def extractos(sumario: dict) -> list[dict]:
    """Anuncios que son extractos de ayudas, becas, subvenciones o premios."""
    return [a for a in _anuncios(sumario)
            if a["titulo"].startswith("Extracto") and re.search(r"ayuda|beca|subvenc|premio", a["titulo"], re.I)]


def texto(xml: str) -> str:
    """El cuerpo del documento, un párrafo por línea."""
    cuerpo = ET.fromstring(xml).find("texto")
    parrafos = (" ".join("".join(p.itertext()).split()) for p in cuerpo) if cuerpo is not None else []
    return "\n".join(p for p in parrafos if p)


def es_convocatoria(contenido: str) -> bool:
    """Los extractos de convocatorias llevan su código de la base de datos de subvenciones (BDNS)."""
    return "BDNS" in contenido


def dias(desde: date, cuantos: int):
    """Fechas AAAAMMDD hacia atrás. Los domingos no hay BOE."""
    dia, hechos = desde, 0
    while hechos < cuantos:
        if dia.weekday() != 6:
            hechos += 1
            yield dia.strftime("%Y%m%d")
        dia -= timedelta(days=1)


def main() -> None:
    ap = argparse.ArgumentParser(prog="src.descargar")
    ap.add_argument("--cuantos", type=int, default=10, help="documentos que quieres tener")
    cuantos = ap.parse_args().cuantos
    SALIDA.mkdir(parents=True, exist_ok=True)
    total = len(list(SALIDA.glob("*.txt")))
    for dia in dias(date.today(), MAX_DIAS):
        if total >= cuantos:
            break
        try:
            anuncios = extractos(json.loads(leer(SUMARIO.format(dia))))
        except urllib.error.HTTPError as e:
            print(f"{dia}: sin sumario ({e.code})")
            continue
        for a in anuncios:
            ruta = SALIDA / f"{a['identificador']}.txt"
            if total >= cuantos or ruta.exists():
                continue
            contenido = texto(leer(a["url_xml"]))
            if es_convocatoria(contenido):
                ruta.write_text(f"{a['titulo']}\n{contenido}\n", encoding="utf-8")
                total += 1
                print(f"{total}. {a['identificador']}")
    print(f"Tienes {total} documentos en {SALIDA}")


if __name__ == "__main__":
    main()
