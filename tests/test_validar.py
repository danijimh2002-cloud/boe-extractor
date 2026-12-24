from src.preparar import CAMPOS
from src.validar import validar


def pred(**valores):
    return {**dict.fromkeys(CAMPOS), **valores}


def doc(*lineas, titulo="Extracto por el que se convocan ayudas."):
    return "\n".join([titulo, *lineas])


def test_borra_una_cifra_que_no_esta_en_el_texto():
    d = doc("Primero. Cuantía.", "El total es de 344.358 euros para 31 becas.")
    r = validar(pred(cuantia_total=344358, cuantia_max_beneficiario=11108.32), d)
    assert r["cuantia_total"] == 344358
    assert r["cuantia_max_beneficiario"] is None


def test_reconoce_las_cifras_escritas_con_millones():
    d = doc("La dotación es de 15 millones de euros.")
    assert validar(pred(cuantia_total=15000000), d)["cuantia_total"] == 15000000


def test_una_mensualidad_no_es_el_maximo():
    d = doc("Primero. Cuantía.", "Importe individual: 750 euros mensuales.")
    assert validar(pred(cuantia_max_beneficiario=750), d)["cuantia_max_beneficiario"] is None


def test_maximo_igual_al_total_con_varios_beneficiarios_se_borra():
    d = doc("Primero. Créditos.", "Hasta un máximo de 25.000.000,00 euros.",
            titulo="Extracto de la convocatoria de subvenciones destinadas a entidades.")
    r = validar(pred(cuantia_total=25000000, cuantia_max_beneficiario=25000000), d)
    assert r["cuantia_max_beneficiario"] is None


def test_maximo_igual_al_total_se_mantiene_si_solo_hay_un_premio():
    d = doc("Primero. Cuantía.", "El premio es de 2.000 euros.",
            titulo="Extracto por la que se convoca el premio de ensayo.")
    r = validar(pred(cuantia_total=2000, cuantia_max_beneficiario=2000), d)
    assert r["cuantia_max_beneficiario"] == 2000


def test_completa_un_parrafo_de_beneficiarios_cortado():
    d = doc("Primero. Beneficiarios", "Empresas productoras. Si son varias, se agrupan.",
            "Segundo. Objeto", "Otra cosa.")
    r = validar(pred(beneficiarios="Empresas productoras."), d)
    assert r["beneficiarios"] == "Empresas productoras. Si son varias, se agrupan."


def test_se_queda_solo_con_el_primer_parrafo_y_sin_el_encabezado():
    d = doc("Primero. Beneficiarios: Las universidades.", "También los centros.")
    r = validar(pred(beneficiarios="Las universidades. También los centros."), d)
    assert r["beneficiarios"] == "Las universidades."


def test_un_parrafo_que_presenta_una_lista_incluye_la_lista():
    d = doc("Primero. Beneficiarios.", "Podrán pedirla:", "a) Entidades.", "b) Personas.",
            "Segundo. Objeto.")
    r = validar(pred(beneficiarios="Podrán pedirla:"), d)
    assert r["beneficiarios"] == "Podrán pedirla: a) Entidades. b) Personas."


def test_beneficiarios_que_no_estan_en_el_texto_se_dejan_igual():
    r = validar(pred(beneficiarios="Un resumen propio del modelo."), doc("Nada que ver."))
    assert r["beneficiarios"] == "Un resumen propio del modelo."


def test_rellena_con_las_reglas_lo_que_el_modelo_deja_vacio():
    d = doc("Primero. Cuantía.", "La cuantía total es de 3.000 euros.",
            "Segundo. Plazo de presentación.", "El plazo será de dos meses.")
    r = validar(pred(), d)
    assert (r["plazo_numero"], r["plazo_unidad"], r["cuantia_total"]) == (2, "meses", 3000)


def test_no_mezcla_la_unidad_de_las_reglas_con_otro_numero():
    d = doc("Primero. Plazo de presentación.", "El plazo será de dos meses.")
    r = validar(pred(plazo_numero=15), d)
    assert (r["plazo_numero"], r["plazo_unidad"]) == (15, None)


def test_no_cambia_el_diccionario_recibido():
    original = pred(cuantia_total=999)
    validar(original, doc("Sin cifras."))
    assert original["cuantia_total"] == 999


def test_una_lista_de_anos_sin_espacios_no_rompe():
    d = doc("Cursos 2022,2023 y 2024: 500 euros.")
    assert validar(pred(cuantia_total=500), d)["cuantia_total"] == 500
