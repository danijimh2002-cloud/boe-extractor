"""Pruebas sin red."""
from datetime import date

from src import descargar

SUMARIO = {"data": {"sumario": {"diario": [{"seccion": [{"codigo": "5B", "departamento": [{"item": [
    {"identificador": "BOE-B-1", "titulo": "Extracto de la Resolución por la que se convocan becas", "url_xml": "u1"},
    {"identificador": "BOE-B-2", "titulo": "Anuncio de licitación", "url_xml": "u2"},
    {"identificador": "BOE-B-3", "titulo": "Extracto de la Orden de concesión de subvenciones", "url_xml": "u3"}]}]}]}]}}}

XML = """<documento><metadatos><identificador>BOE-B-1</identificador><titulo>T</titulo></metadatos>
<texto><p>BDNS(Identif.):947782</p><p>Primero.  <em>Beneficiarios</em>:</p><p></p></texto></documento>"""


def test_elige_solo_extractos_de_ayudas():
    assert [x["identificador"] for x in descargar.extractos(SUMARIO)] == ["BOE-B-1", "BOE-B-3"]


def test_texto_limpio_un_parrafo_por_linea():
    assert descargar.texto(XML) == "BDNS(Identif.):947782\nPrimero. Beneficiarios:"


def test_solo_valen_las_convocatorias_con_codigo_bdns():
    assert descargar.es_convocatoria(descargar.texto(XML))
    assert not descargar.es_convocatoria("Anuncio cualquiera")


def test_dias_hacia_atras_sin_domingos():
    assert list(descargar.dias(date(2026, 12, 21), 3)) == ["20261221", "20261219", "20261218"]
