# boe-extractor

Comparativa de tres métodos para extraer datos estructurados de convocatorias de ayudas y becas
publicadas en el BOE: reglas, un modelo de lenguaje local y el modelo local con validación.

De cada documento se obtienen ocho campos en formato JSON: tipo, organismo, número, unidad y fecha
límite del plazo, cuantía total, cuantía máxima por beneficiario y beneficiarios.

## Resumen

Medido sobre 30 documentos nuevos (240 campos):

| Método | Campos acertados |
|---|---|
| Reglas | 79,2 % |
| Modelo local | 80,8 % |
| **Modelo local + validación** | **87,9 %** |

- La validación, sin IA, reduce los valores olvidados del modelo de 15 a 2.
- El principal punto débil es el campo «organismo» (53 % como máximo).

## Estructura

| Ruta | Contenido |
|---|---|
| `src/descargar.py` | Descarga los extractos del BOE |
| `src/preparar.py` | Crea las fichas de etiquetado y reparte los documentos |
| `src/reglas.py` | Método 1: patrones de texto |
| `src/modelo.py` | Método 2: modelo local con Ollama |
| `src/validar.py` | Método 3: correcciones sobre la respuesta del modelo |
| `src/evaluar.py` | Compara cada método con las etiquetas |
| `datos/` | Etiquetas, reparto y predicciones del modelo |
| `tests/` | Pruebas con pytest |

## Cómo se han hecho las etiquetas
Las propone un modelo de lenguaje: me hace preguntas sobre los criterios, respondo y él rellena las
fichas; después yo las corrijo y verifico contra el texto. Los criterios están en
`guia_etiquetado.md`. Además, un segundo asistente (Claude) las revisó y propuso correcciones, que
aprobé antes de aplicarlas. No son, por tanto, etiquetas escritas desde cero a mano.

## Resultado principal: 30 documentos nuevos
Descargados y etiquetados después de fijar el código de los tres métodos (commit `55d9820`).

| Campo | Reglas | Modelo | Modelo + validación |
|---|---|---|---|
| tipo | 93 % | 100 % | 100 % |
| organismo | 53 % | 43 % | 43 % |
| plazo_numero | 100 % | 77 % | 97 % |
| plazo_unidad | 100 % | 70 % | 97 % |
| plazo_fecha_fin | 93 % | 100 % | 100 % |
| cuantia_total | 60 % | 90 % | 90 % |
| cuantia_max_beneficiario | 60 % | 93 % | 97 % |
| beneficiarios | 73 % | 73 % | 80 % |
| **Total** | **79,2 %** (190/240) | **80,8 %** (194/240) | **87,9 %** (211/240) |
| Valores inventados | 3 | 6 | 4 |
| Valores olvidados | 31 | 15 | 2 |
| Valores erróneos | 16 | 25 | 23 |

Las reglas y el modelo fallan en sitios distintos: las reglas en las cuantías y el modelo en los plazos.
Por eso juntarlos, más unas comprobaciones sencillas, mejora a los dos.

El organismo es el punto débil de los tres. Cinco documentos son de la misma fundación y repiten el
mismo fallo, así que pesan mucho en una muestra de 30. La comparación es estricta: una tilde distinta
cuenta como error.

### Qué hace la validación (`src/validar.py`)
Sin IA, sobre la respuesta del modelo: borra las cifras que no están en el texto, descarta las
mensualidades como máximo, quita el máximo cuando repite el total y hay varios beneficiarios, completa
los párrafos de beneficiarios cortados y rellena con las reglas los plazos y cuantías vacíos.

Un defecto visto al medir, sin corregir: al completar un párrafo a veces conserva el «1.» o el «a)»
inicial y cuenta como error.

## Resultados anteriores: desarrollo y evaluación
Los 50 de evaluación no sirven para medir la validación, porque sus fallos ya se habían visto al
escribirla. En desarrollo la validación llega al 95,8 % (230/240).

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

En esta tabla las cifras que cuentan son las de evaluación. Las de desarrollo son optimistas porque cada
método se ajustó mirando esos documentos.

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

## Instalación y uso

En PowerShell, desde la carpeta del proyecto:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
```

Para descargar documentos del BOE:

```powershell
.venv\Scripts\python -m src.descargar --cuantos 10
```

Los textos originales (`datos/crudo/`) no se incluyen en el repositorio. La descarga trae las
convocatorias más recientes, que no son las usadas en las mediciones, así que las tablas no se pueden
reproducir solo con estos comandos.

## Fuente de los datos
Agencia Estatal Boletín Oficial del Estado, https://www.boe.es (reutilización según su aviso legal).
