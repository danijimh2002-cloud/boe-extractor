"""Paso 2: entradas vacías para etiquetar y reparto entre desarrollo y evaluación.

Uso (PowerShell):
    python -m src.preparar

No borra ni cambia etiquetas ya escritas, y el reparto solo se crea una vez.
"""
import json
import random
from pathlib import Path

DATOS = Path(__file__).resolve().parent.parent / "datos"
CAMPOS = ("tipo", "organismo", "plazo_numero", "plazo_unidad", "plazo_fecha_fin",
          "cuantia_total", "cuantia_max_beneficiario", "beneficiarios")
DESARROLLO = 30
SEMILLA = 2026   # fija el sorteo: siempre sale el mismo reparto


def completar(etiquetas: list[dict], ids: list[str]) -> list[dict]:
    """Las etiquetas que ya hay, seguidas de una entrada vacía por cada documento nuevo."""
    hechas = {e["id"] for e in etiquetas}
    vacias = [{"id": i, "revisado": False, **dict.fromkeys(CAMPOS)}
              for i in sorted(ids) if i not in hechas]
    return etiquetas + vacias


def repartir(ids: list[str], revisadas: list[str]) -> dict[str, list[str]]:
    """Las ya revisadas van a desarrollo (la guía salió de ellas); el resto se sortea."""
    resto = sorted(set(ids) - set(revisadas))
    random.Random(SEMILLA).shuffle(resto)
    faltan = DESARROLLO - len(revisadas)
    return {"desarrollo": sorted(revisadas + resto[:faltan]),
            "evaluacion": sorted(resto[faltan:])}


def _guardar(ruta: Path, contenido) -> None:
    ruta.write_text(json.dumps(contenido, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    ids = [p.stem for p in (DATOS / "crudo").glob("*.txt")]
    ruta = DATOS / "etiquetas.json"
    etiquetas = completar(json.loads(ruta.read_text(encoding="utf-8")), ids)
    _guardar(ruta, etiquetas)

    ruta_reparto = DATOS / "reparto.json"
    if not ruta_reparto.exists():
        revisadas = [e["id"] for e in etiquetas if e["revisado"]]
        _guardar(ruta_reparto, repartir(ids, revisadas))
    reparto = json.loads(ruta_reparto.read_text(encoding="utf-8"))
    print(f"Entradas: {len(etiquetas)}. Desarrollo: {len(reparto['desarrollo'])}. "
          f"Evaluación: {len(reparto['evaluacion'])}.")


if __name__ == "__main__":
    main()
