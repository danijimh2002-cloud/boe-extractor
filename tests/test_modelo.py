import json

import pytest

from src import modelo
from src.preparar import CAMPOS


def respuesta(**valores):
    """Imita lo que devuelve Ollama: el JSON va como texto dentro del mensaje."""
    return {"message": {"content": json.dumps({**dict.fromkeys(CAMPOS), **valores})}}


def test_la_peticion_lleva_el_documento_y_pide_los_ocho_campos():
    p = modelo.peticion("TEXTO DEL BOE")
    assert p["messages"][-1] == {"role": "user", "content": "TEXTO DEL BOE"}
    assert set(p["format"]["properties"]) == set(CAMPOS)
    assert p["format"]["required"] == list(CAMPOS)
    assert p["stream"] is False
    assert p["think"] is False
    assert p["options"]["temperature"] == 0


def test_extraer_devuelve_los_campos_de_la_respuesta():
    enviar = lambda _: respuesta(tipo="convocatoria", plazo_numero=10)
    r = modelo.extraer("texto", enviar=enviar)
    assert list(r) == list(CAMPOS)
    assert r["tipo"] == "convocatoria"
    assert r["plazo_numero"] == 10
    assert r["organismo"] is None


@pytest.mark.parametrize("contenido", ["no es json", "[1, 2]"])
def test_una_respuesta_rota_cuenta_como_todo_vacio(contenido):
    r = modelo.extraer("texto", enviar=lambda _: {"message": {"content": contenido}})
    assert r == dict.fromkeys(CAMPOS)


def test_un_texto_null_se_toma_como_vacio():
    r = modelo.extraer("texto", enviar=lambda _: respuesta(plazo_fecha_fin="null", organismo=""))
    assert r["plazo_fecha_fin"] is None
    assert r["organismo"] is None


def test_predecir_guarda_y_no_repite(tmp_path):
    ruta = tmp_path / "predicciones.json"
    llamadas = []

    def extraer(texto):
        llamadas.append(texto)
        return {**dict.fromkeys(CAMPOS), "organismo": texto}

    modelo.predecir({"a": "uno"}, ruta, extraer=extraer)
    r = modelo.predecir({"a": "uno", "b": "dos"}, ruta, extraer=extraer)
    assert llamadas == ["uno", "dos"]
    assert r["a"]["organismo"] == "uno"
    assert r["b"]["organismo"] == "dos"


def test_predecir_descarta_lo_guardado_si_cambian_las_instrucciones(tmp_path, monkeypatch):
    ruta = tmp_path / "predicciones.json"
    llamadas = []

    def extraer(texto):
        llamadas.append(texto)
        return dict.fromkeys(CAMPOS)

    modelo.predecir({"a": "uno"}, ruta, extraer=extraer)
    monkeypatch.setattr(modelo, "INSTRUCCIONES", "otras")
    modelo.predecir({"a": "uno"}, ruta, extraer=extraer)
    assert llamadas == ["uno", "uno"]
