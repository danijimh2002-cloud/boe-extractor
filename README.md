# boe-extractor

Extraer de convocatorias de ayudas y becas del BOE un JSON con organismo, plazo, cuantía y beneficiarios,
y medir cuánto se equivoca cada método: reglas, modelo local y modelo local con validación.

## Estado
Descarga, etiquetado de los 80 documentos y primer método: reglas. Faltan el modelo local,
la validación y la medida final.

## Cómo se han hecho las etiquetas
Las propone un modelo de lenguaje: me hace preguntas sobre los criterios, respondo y él rellena las
fichas; después yo las corrijo y verifico contra el texto. Los criterios están en
`guia_etiquetado.md`. Además, un segundo asistente (Claude) las revisó y propuso correcciones, que
aprobé antes de aplicarlas. No son, por tanto, etiquetas escritas desde cero a mano.

## Resultados (provisionales)
Método de reglas sobre los **30 documentos de desarrollo**:

| Campo | Aciertos | Inventados | Olvidados | Erróneos |
|---|---|---|---|---|
| tipo | 30/30 | 0 | 0 | 0 |
| organismo | 30/30 | 0 | 0 | 0 |
| plazo_numero | 30/30 | 0 | 0 | 0 |
| plazo_unidad | 30/30 | 0 | 0 | 0 |
| plazo_fecha_fin | 30/30 | 0 | 0 | 0 |
| cuantia_total | 30/30 | 0 | 0 | 0 |
| cuantia_max_beneficiario | 28/30 | 0 | 2 | 0 |
| beneficiarios | 28/30 | 0 | 0 | 2 |
| **Total** | **236/240 (98,3 %)** | | | |

**Esta cifra es optimista:** las reglas se ajustaron mirando estos mismos documentos (la primera
medida, antes de afinarlas, fue 226/240, un 94,2 %). El resultado que cuenta será el de los 50 de
evaluación, que todavía no se han medido. No se han usado para escribir reglas: el código quedó
fijado antes de revisar sus etiquetas.

Fallos que quedan: dos concesiones directas a una sola entidad, donde el máximo por beneficiario es
el total, y dos textos con un apartado de beneficiarios fuera de lo habitual.

## Tecnologías
Python (biblioteca estándar) y pytest.

## Cómo ejecutarlo
En PowerShell, desde la carpeta del proyecto:

```powershell
.venv\Scripts\python -m src.descargar --cuantos 10
.venv\Scripts\python -m src.preparar
.venv\Scripts\python -m src.evaluar --fallos
.venv\Scripts\python -m pytest
```

## Fuente de los datos
Agencia Estatal Boletín Oficial del Estado, https://www.boe.es (reutilización según su aviso legal).
