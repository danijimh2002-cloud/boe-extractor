from src.preparar import CAMPOS, completar, repartir

IDS = [f"BOE-B-2026-{n}" for n in range(80)]
ETIQUETADA = {"id": IDS[3], "revisado": True, "tipo": "convocatoria"}


def test_completar_anade_entradas_vacias_sin_tocar_las_que_hay():
    todas = completar([ETIQUETADA], IDS)
    assert len(todas) == 80
    assert todas[0] == ETIQUETADA
    nueva = todas[1]
    assert nueva["revisado"] is False
    assert all(nueva[campo] is None for campo in CAMPOS)


def test_completar_dos_veces_no_duplica():
    una = completar([ETIQUETADA], IDS)
    assert completar(una, IDS) == una


def test_reparto_30_y_50_con_las_ya_revisadas_en_desarrollo():
    revisadas = IDS[:10]
    reparto = repartir(IDS, revisadas)
    assert len(reparto["desarrollo"]) == 30
    assert len(reparto["evaluacion"]) == 50
    assert set(revisadas) <= set(reparto["desarrollo"])
    assert sorted(reparto["desarrollo"] + reparto["evaluacion"]) == sorted(IDS)


def test_reparto_no_depende_del_orden_de_entrada():
    assert repartir(IDS, IDS[:10]) == repartir(IDS[::-1], IDS[:10])
