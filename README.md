# boe-extractor

Extraer de convocatorias de ayudas y becas del BOE un JSON con organismo, plazo, cuantía y beneficiarios,
y medir cuánto se equivoca cada método: reglas, modelo local y modelo local con validación.

## Estado
Descarga, etiquetado de los 80 documentos y primer método medido: reglas. Faltan el modelo local
y la validación.

## Cómo se han hecho las etiquetas
Las propone un modelo de lenguaje: me hace preguntas sobre los criterios, respondo y él rellena las
fichas; después yo las corrijo y verifico contra el texto. Los criterios están en
`guia_etiquetado.md`. Además, un segundo asistente (Claude) las revisó y propuso correcciones, que
aprobé antes de aplicarlas. No son, por tanto, etiquetas escritas desde cero a mano.

## Resultados del método de reglas
| Campo | Desarrollo (30) | Evaluación (50) |
|---|---|---|
| tipo | 100 % | 92 % |
| organismo | 100 % | 70 % |
| plazo_numero | 100 % | 92 % |
| plazo_unidad | 100 % | 96 % |
| plazo_fecha_fin | 100 % | 90 % |
| cuantia_total | 100 % | 78 % |
| cuantia_max_beneficiario | 93 % | 76 % |
| beneficiarios | 93 % | 72 % |
| **Total** | **236/240 (98,3 %)** | **333/400 (83,2 %)** |

**La cifra que cuenta es la de evaluación.** La de desarrollo es optimista porque las reglas se
ajustaron mirando esos documentos (antes de afinarlas fue 226/240, un 94,2 %). Las reglas quedaron
fijadas en el commit `3b161c5`, antes de revisar las etiquetas de evaluación, y no se han cambiado
después de medir.

En evaluación hubo 6 valores inventados (todos en `cuantia_total`), 38 olvidados y 23 erróneos.
Dónde fallan:
- **Organismo:** nombres con siglas añadidas (E.P.E., M.P.), organismos que no estaban entre las
  palabras previstas (Comisión, ICEX, Subsecretaría) y cabeceras con otra redacción.
- **Modificaciones:** las que se anuncian como «disponibilidad de crédito» o «periodo adicional» se
  toman por convocatorias.
- **Importes y beneficiarios:** encabezados y frases que no aparecían en los 30 de desarrollo.

Algunos fallos son de forma (por ejemplo, un «1.» delante de la frase); se cuentan como fallos igual.

## Tecnologías
Python (biblioteca estándar) y pytest.

## Cómo ejecutarlo
En PowerShell, desde la carpeta del proyecto:

```powershell
.venv\Scripts\python -m src.descargar --cuantos 10
.venv\Scripts\python -m src.preparar
.venv\Scripts\python -m src.evaluar --fallos
.venv\Scripts\python -m src.evaluar --grupo evaluacion
.venv\Scripts\python -m pytest
```

## Fuente de los datos
Agencia Estatal Boletín Oficial del Estado, https://www.boe.es (reutilización según su aviso legal).
