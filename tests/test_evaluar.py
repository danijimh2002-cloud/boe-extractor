import pytest

from src import evaluar as modulo
from src.evaluar import CAMPOS, evaluar, juzgar


def entrada(**valores):
    return {**dict.fromkeys(CAMPOS), "revisado": True, **valores}


@pytest.mark.parametrize("campo, esperado, obtenido, resultado", [
    ("cuantia_total", 21000, 21000.0, "acierto"),
    ("cuantia_total", None, None, "acierto"),
    ("cuantia_total", None, 500, "inventado"),
    ("cuantia_total", 500, None, "olvidado"),
    ("cuantia_total", 500, 600, "erroneo"),
    ("beneficiarios", "Pueden pedirla: a) x. b) y.", "Pueden pedirla:\na) x.\nb) y.", "acierto"),
    ("organismo", "Ministerio del Interior", "Ministerio de Cultura", "erroneo"),
])
def test_juzgar(campo, esperado, obtenido, resultado):
    assert juzgar(campo, esperado, obtenido) == resultado


def test_evaluar_cuenta_por_campo_y_lista_los_fallos():
    etiquetas = {"a": entrada(tipo="convocatoria"), "b": entrada(tipo="modificacion")}
    predicciones = {"a": entrada(tipo="convocatoria"), "b": entrada(tipo="convocatoria")}
    resumen, fallos = evaluar(etiquetas, predicciones, ["a", "b"])
    assert resumen["tipo"] == {"acierto": 1, "inventado": 0, "olvidado": 0, "erroneo": 1}
    assert fallos == [("b", "tipo", "erroneo", "modificacion", "convocatoria")]


def test_evaluar_se_niega_a_medir_sin_revisar():
    etiquetas = {"a": {**entrada(), "revisado": False}}
    with pytest.raises(ValueError, match="sin revisar"):
        evaluar(etiquetas, {"a": entrada()}, ["a"])


def test_predicciones_del_modelo_van_a_un_archivo_por_grupo(monkeypatch, tmp_path):
    pedido = {}

    def predecir(textos, ruta):
        pedido.update(textos=textos, ruta=ruta)
        return {"a": entrada()}

    monkeypatch.setattr(modulo.modelo, "predecir", predecir)
    monkeypatch.setattr(modulo, "DATOS", tmp_path)
    assert modulo.predicciones("modelo", "desarrollo", {"a": "texto"}) == {"a": entrada()}
    assert pedido == {"textos": {"a": "texto"}, "ruta": tmp_path / "predicciones_desarrollo.json"}


def test_predicciones_de_reglas(monkeypatch):
    monkeypatch.setattr(modulo.reglas, "extraer", lambda texto: entrada(organismo=texto))
    assert modulo.predicciones("reglas", "desarrollo", {"a": "x"})["a"]["organismo"] == "x"


def test_predicciones_con_validacion_usan_las_del_modelo_ya_guardadas(monkeypatch, tmp_path):
    monkeypatch.setattr(modulo.modelo, "predecir", lambda textos, ruta: {"a": entrada(organismo="m")})
    monkeypatch.setattr(modulo.validar, "validar", lambda p, texto: {**p, "tipo": texto})
    monkeypatch.setattr(modulo, "DATOS", tmp_path)
    r = modulo.predicciones("validacion", "desarrollo", {"a": "x"})
    assert (r["a"]["organismo"], r["a"]["tipo"]) == ("m", "x")
