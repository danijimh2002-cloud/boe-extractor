import pytest

from src.preparar import CAMPOS
from src.reglas import extraer


def doc(*lineas, titulo="Extracto de la Resolución de la Secretaría de Estado de Educación de 1 de mayo de 2026, "
                       "por la que se convocan ayudas"):
    return "\n".join([titulo, *lineas])


def test_devuelve_todos_los_campos():
    assert set(extraer(doc())) == set(CAMPOS)


@pytest.mark.parametrize("titulo, organismo", [
    ("Extracto de la Resolución de 30 de noviembre de 2026, de la Dirección del Instituto de Salud Carlos III, "
     "O.A., M.P., por la que se modifica", "Dirección del Instituto de Salud Carlos III"),
    ("Extracto de la Resolución de 10 de septiembre de 2026 del Museo Nacional Centro de Arte Reina Sofía, "
     "por la que se convoca", "Museo Nacional Centro de Arte Reina Sofía"),
    ("Extracto del Acuerdo de 14 de octubre de 2026 de la Presidencia del Consejo Superior de Deportes, "
     "por el que se inicia", "Presidencia del Consejo Superior de Deportes"),
    ("Extracto de la Resolución de la Secretaría General de Formación Profesional de fecha 25 de Septiembre "
     "de 2026 por la que", "Secretaría General de Formación Profesional"),
])
def test_organismo_en_el_titulo(titulo, organismo):
    assert extraer(doc(titulo=titulo))["organismo"] == organismo


def test_organismo_en_la_firma_si_el_titulo_solo_dice_orden():
    texto = doc("Madrid, 1 de mayo de 2026.- El Ministro de Asuntos Exteriores, Unión Europea y Cooperación. "
                "Por delegación", titulo="Extracto de la Orden de 1 de mayo de 2026, por la que se convoca")
    assert extraer(texto)["organismo"] == "Ministerio de Asuntos Exteriores, Unión Europea y Cooperación"


@pytest.mark.parametrize("titulo, tipo", [
    ("Extracto de la Resolución por la que se convocan ayudas", "convocatoria"),
    ("Extracto de la Resolución por la que se modifica el extracto", "modificacion"),
    ("Extracto de la Resolución por la que se declara la disponibilidad de una nueva cuantía", "modificacion"),
])
def test_tipo(titulo, tipo):
    assert extraer(doc(titulo=titulo))["tipo"] == tipo


@pytest.mark.parametrize("frase, numero, unidad", [
    ("Diez días hábiles contados a partir del siguiente.", 10, "dias_habiles"),
    ("Diez días (10) naturales a contar.", 10, "dias_naturales"),
    ("El plazo será de veinticinco (25) días hábiles.", 25, "dias_habiles"),
    ("El plazo será de dos meses, contado desde el día siguiente.", 2, "meses"),
    ("Quince días (15) contados desde el día siguiente.", 15, None),
    ("Comenzará al día siguiente y finalizará el tercer día hábil a las 13:00 horas.", 3, "dias_habiles"),
])
def test_plazo_en_numero(frase, numero, unidad):
    r = extraer(doc("Quinto. Plazo de presentación de solicitudes:", frase))
    assert (r["plazo_numero"], r["plazo_unidad"], r["plazo_fecha_fin"]) == (numero, unidad, None)


@pytest.mark.parametrize("frase, fecha", [
    ("Se iniciará el día 8 de octubre y finalizará el día 29 de octubre de 2026 a las 14:00.", "2026-10-29"),
    ("Desde el día siguiente hasta el 31 de diciembre de 2026, ambos inclusive.", "2026-12-31"),
    ("Comenzará el 1 de febrero de 2027 y finalizará el jueves 18 de marzo del mismo año.", "2027-03-18"),
])
def test_plazo_con_fecha_limite(frase, fecha):
    r = extraer(doc("Quinto. Plazo de presentación de solicitudes.", frase))
    assert (r["plazo_fecha_fin"], r["plazo_numero"]) == (fecha, None)


def test_el_plazo_de_ejecucion_no_cuenta():
    r = extraer(doc("Sexto. Plazo de ejecución:", "Un plazo máximo de veinticuatro meses."))
    assert r["plazo_numero"] is None


@pytest.mark.parametrize("frase, total", [
    ("El importe máximo de la convocatoria es de 2.104.781,00 euros.", 2104781),
    ("La cuantía máxima asciende a 186.592.446,25 euros.", 186592446.25),
    ("Dotación de 15.000.000.00 euros.", 15000000),
    ("El importe global de la beca asciende a veintiún mil euros (21.000€).", 21000),
])
def test_cuantia_total(frase, total):
    assert extraer(doc("Cuarto. Cuantía:", frase))["cuantia_total"] == total


def test_cuantia_total_vigente_en_una_ampliacion():
    texto = doc("Se fijó en 2.000.000.000 de euros la cuantía inicial.",
                "En consecuencia, la cuantía total máxima queda fijada en 2.063.338.298,51 euros.")
    assert extraer(texto)["cuantia_total"] == 2063338298.51


def test_dos_cuantias_parciales_sin_total():
    r = extraer(doc("Cuarto: Cuantía.", "Las cuantías totales máximas serán de 480.000,00.-euros para las "
                    "públicas y de 70.000,00.-euros para las privadas."))
    assert r["cuantia_total"] is None


@pytest.mark.parametrize("frase, maximo", [
    ("La cuantía máxima que se concederá a cada beneficiario será de 60.000 euros.", 60000),
    ("Con un importe máximo de 6.000 euros por proyecto.", 6000),
    ("El importe individual de cada premio será de un máximo de 4.974 euros.", 4974),
])
def test_cuantia_maxima_por_beneficiario(frase, maximo):
    assert extraer(doc("Sexto. Otros datos:", frase))["cuantia_max_beneficiario"] == maximo


@pytest.mark.parametrize("lineas, esperado", [
    (["Primero. Beneficiarios:", "Las universidades.", "Deberán estar al corriente."], "Las universidades."),
    (["Primero. Beneficiarios: centros docentes.", "Segundo. Finalidad: educar."], "centros docentes."),
    (["Primero.Entidades beneficiarias.", "Las empresas."], "Las empresas."),
    (["Primero. Entidades solicitantes: requisitos.", "Podrán solicitar:", "a) Las empresas.",
      "b) Las agrupaciones.", "Segundo. Objeto."], "Podrán solicitar: a) Las empresas. b) Las agrupaciones."),
])
def test_beneficiarios(lineas, esperado):
    assert extraer(doc(*lineas))["beneficiarios"] == esperado


def test_sin_datos_no_inventa():
    r = extraer(doc("Se modifica un detalle."))
    assert all(r[c] is None for c in CAMPOS if c not in ("tipo", "organismo"))


def test_ministerio_mencionado_en_el_texto():
    texto = doc("El titular del Ministerio de Agricultura, Pesca y Alimentación convocará los premios.",
                titulo="Extracto de la Orden de 1 de mayo de 2026, por la que se convoca")
    assert extraer(texto)["organismo"] == "Ministerio de Agricultura, Pesca y Alimentación"


@pytest.mark.parametrize("lineas", [
    ["Segundo. Beneficiarios", "Las administraciones."],
    ["Segundo. Participantes y aceites admitidos.", "Las administraciones."],
])
def test_beneficiarios_con_otros_encabezados(lineas):
    assert extraer(doc(*lineas))["beneficiarios"] == "Las administraciones."


@pytest.mark.parametrize("frase, maximo", [
    ("La dotación es de 18.400 euros, con una ayuda máxima por alumno de 4.600 euros.", 4600),
    ("Asciende a 24.000 euros, a repartir, con un importe máximo de 6.000 euros por proyecto.", 6000),
    ("Importe individual: 750 euros mensuales.", None),
])
def test_cuantia_maxima_no_coge_el_total_ni_la_mensualidad(frase, maximo):
    assert extraer(doc("Cuarto. Cuantía.", frase))["cuantia_max_beneficiario"] == maximo
