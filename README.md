# boe-extractor

Extraer de convocatorias de ayudas y becas del BOE un JSON con organismo, plazo, cuantía y beneficiarios,
y medir cuánto se equivoca cada método: reglas, modelo local y modelo local con validación.

## Estado
Paso 1: descarga y etiquetado. Hay 10 documentos etiquetados a mano de los 80 previstos
(criterios en `guia_etiquetado.md`). Todavía no hay extractores ni medidas.

## Tecnologías
Python (biblioteca estándar) y pytest.

## Cómo ejecutarlo
En PowerShell, desde la carpeta del proyecto:

```powershell
.venv\Scripts\python -m src.descargar --cuantos 10
.venv\Scripts\python -m src.preparar
.venv\Scripts\python -m pytest
```

## Fuente de los datos
Agencia Estatal Boletín Oficial del Estado, https://www.boe.es (reutilización según su aviso legal).
