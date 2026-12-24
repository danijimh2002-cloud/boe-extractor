# boe-extractor

Extraer de convocatorias de ayudas y becas del BOE un JSON con organismo, plazo, cuantía y beneficiarios,
y medir cuánto se equivoca cada método: reglas, modelo local y modelo local con validación.

## Estado
Descarga, etiquetado de los 80 documentos y dos métodos medidos: reglas y modelo local. Falta el
modelo local con validación.

## Cómo se han hecho las etiquetas
Las propone un modelo de lenguaje: me hace preguntas sobre los criterios, respondo y él rellena las
fichas; después yo las corrijo y verifico contra el texto. Los criterios están en
`guia_etiquetado.md`. Además, un segundo asistente (Claude) las revisó y propuso correcciones, que
aprobé antes de aplicarlas. No son, por tanto, etiquetas escritas desde cero a mano.

## Resultados
| Campo | Reglas, desarrollo (30) | Reglas, evaluación (50) | Modelo, desarrollo (30) | Modelo, evaluación (50) |
|---|---|---|---|---|
| tipo | 100 % | 92 % | 100 % | 100 % |
| organismo | 100 % | 70 % | 83 % | 66 % |
| plazo_numero | 100 % | 92 % | 93 % | 92 % |
| plazo_unidad | 100 % | 96 % | 87 % | 86 % |
| plazo_fecha_fin | 100 % | 90 % | 100 % | 100 % |
| cuantia_total | 100 % | 78 % | 87 % | 86 % |
| cuantia_max_beneficiario | 93 % | 76 % | 83 % | 86 % |
| beneficiarios | 93 % | 72 % | 90 % | 78 % |
| **Total** | **98,3 %** (236/240) | **83,2 %** (333/400) | **90,4 %** (217/240) | **86,8 %** (347/400) |

**Las cifras que cuentan son las de evaluación.** Las de desarrollo son optimistas porque cada método
se ajustó mirando esos documentos.

| En los 50 de evaluación | Reglas | Modelo |
|---|---|---|
| Valores inventados | 6 | 12 |
| Valores olvidados | 38 | 14 |
| Valores erróneos | 23 | 27 |

El modelo acierta 14 campos más y pierde menos al pasar a documentos nuevos (3,6 puntos frente a 15,1),
pero inventa el doble. Con 50 documentos la diferencia total es pequeña y no conviene darle mucho peso.

### Reglas
Quedaron fijadas en el commit `3b161c5`, antes de revisar las etiquetas de evaluación, y no se han
cambiado después de medir. Antes de afinarlas sacaban 226/240 en desarrollo (94,2 %). Fallan sobre
todo con siglas añadidas al organismo (E.P.E., M.P.), organismos no previstos (Comisión, ICEX,
Subsecretaría), modificaciones anunciadas como «disponibilidad de crédito» y encabezados que no
aparecían en desarrollo.

### Modelo local
`qwen3.5:4b` con Ollama, sin razonamiento previo y con temperatura 0, en un portátil Ryzen 5 5500U
con 15 GB de memoria y sin gráfica dedicada. Mediana de 40 segundos por documento; los 50 de
evaluación tardaron 37 minutos. Con la memoria llena (0,1 GB libres) llegó a tardar más de 15 minutos
por documento.

Las instrucciones partieron de la guía de etiquetado tal como estaba al fijar las reglas y se
ajustaron dos veces con desarrollo (78,3 % → 86,2 % → 90,4 %). Se fijaron en el commit `f02e327`,
antes de medir la evaluación.

Dónde falla:
- **Organismo:** añade un cargo que no toca («Dirección General del…») o deja las siglas.
- **Plazos en meses:** a veces los deja vacíos.
- **Cuantías:** toma otras cifras del texto como total o como máximo.
- **Beneficiarios:** corta el párrafo antes de tiempo.
- **Copia de las instrucciones:** en un documento devolvió como organismo «Dirección del Instituto X»,
  que era un ejemplo escrito en las instrucciones.

## Tecnologías
Python (biblioteca estándar), pytest y [Ollama](https://ollama.com) para el modelo local.

## Cómo ejecutarlo
En PowerShell, desde la carpeta del proyecto:

```powershell
.venv\Scripts\python -m src.descargar --cuantos 10
.venv\Scripts\python -m src.preparar
.venv\Scripts\python -m src.evaluar --fallos
.venv\Scripts\python -m src.evaluar --grupo evaluacion
ollama pull qwen3.5:4b
.venv\Scripts\python -m src.evaluar --metodo modelo --grupo evaluacion
.venv\Scripts\python -m pytest
```

## Fuente de los datos
Agencia Estatal Boletín Oficial del Estado, https://www.boe.es (reutilización según su aviso legal).
