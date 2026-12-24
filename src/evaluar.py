"""Paso 3: compara lo que saca un método con las etiquetas hechas a mano.

Uso (PowerShell):
    python -m src.evaluar --fallos
    python -m src.evaluar --metodo modelo     (necesita Ollama en marcha; es lento)

Por defecto mide solo el grupo de desarrollo. El de evaluación se reserva para el final.
"""
import argparse
import json
from pathlib import Path

from src import modelo, reglas, validar
from src.preparar import CAMPOS, DATOS

RESULTADOS = ("acierto", "inventado", "olvidado", "erroneo")


def _normal(valor):
    """Los saltos de línea y espacios repetidos no cuentan como diferencia."""
    return " ".join(valor.split()) if isinstance(valor, str) else valor


def juzgar(campo: str, esperado, obtenido) -> str:
    if _normal(esperado) == _normal(obtenido):
        return "acierto"
    if esperado is None:
        return "inventado"
    if obtenido is None:
        return "olvidado"
    return "erroneo"


def evaluar(etiquetas: dict, predicciones: dict, ids: list[str]):
    """Devuelve el recuento por campo y la lista de fallos."""
    pendientes = [i for i in ids if not etiquetas[i]["revisado"]]
    if pendientes:
        raise ValueError(f"Hay {len(pendientes)} documentos sin revisar; no se puede medir.")
    resumen = {c: dict.fromkeys(RESULTADOS, 0) for c in CAMPOS}
    fallos = []
    for i in ids:
        for campo in CAMPOS:
            esperado, obtenido = etiquetas[i][campo], predicciones[i][campo]
            resultado = juzgar(campo, esperado, obtenido)
            resumen[campo][resultado] += 1
            if resultado != "acierto":
                fallos.append((i, campo, resultado, esperado, obtenido))
    return resumen, fallos


def tabla(resumen: dict, documentos: int) -> str:
    lineas = ["| Campo | Aciertos | % | Inventados | Olvidados | Erróneos |", "|---|---|---|---|---|---|"]
    for campo, r in resumen.items():
        lineas.append(f"| {campo} | {r['acierto']}/{documentos} | {100 * r['acierto'] / documentos:.0f} % "
                      f"| {r['inventado']} | {r['olvidado']} | {r['erroneo']} |")
    total = sum(r["acierto"] for r in resumen.values())
    posibles = documentos * len(resumen)
    lineas.append(f"| **Total** | {total}/{posibles} | {100 * total / posibles:.1f} % | | | |")
    return "\n".join(lineas)


def predicciones(metodo: str, grupo: str, textos: dict[str, str]) -> dict:
    """Lo que saca cada método. Las del modelo se guardan porque tarda mucho en calcularlas."""
    if metodo in ("modelo", "validacion"):
        guardadas = modelo.predecir(textos, DATOS / f"predicciones_{grupo}.json")
        if metodo == "modelo":
            return guardadas
        return {i: validar.validar(guardadas[i], texto) for i, texto in textos.items()}
    return {i: reglas.extraer(texto) for i, texto in textos.items()}


def main() -> None:
    ap = argparse.ArgumentParser(prog="src.evaluar")
    ap.add_argument("--grupo", choices=("desarrollo", "evaluacion", "final"), default="desarrollo")
    ap.add_argument("--metodo", choices=("reglas", "modelo", "validacion"), default="reglas")
    ap.add_argument("--fallos", action="store_true", help="enseña cada fallo")
    args = ap.parse_args()

    ids = json.loads((DATOS / "reparto.json").read_text(encoding="utf-8"))[args.grupo]
    etiquetas = {e["id"]: e for e in json.loads((DATOS / "etiquetas.json").read_text(encoding="utf-8"))}
    crudo: Path = DATOS / "crudo"
    textos = {i: (crudo / f"{i}.txt").read_text(encoding="utf-8") for i in ids}

    resumen, fallos = evaluar(etiquetas, predicciones(args.metodo, args.grupo, textos), ids)
    print(f"Método: {args.metodo}. Grupo: {args.grupo}. Documentos: {len(ids)}.\n")
    print(tabla(resumen, len(ids)))
    if args.fallos:
        for i, campo, resultado, esperado, obtenido in fallos:
            print(f"\n{i} · {campo} · {resultado}\n  esperado: {str(esperado)[:120]}\n  obtenido: {str(obtenido)[:120]}")


if __name__ == "__main__":
    main()
