import pytest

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
