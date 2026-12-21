# Guía de etiquetado

Por cada documento de `datos/crudo/` se rellena una entrada en `datos/etiquetas.json`.
La regla de oro: solo lo que dice el texto; si no aparece, `null`.

## Campos y decisiones

| Campo | Qué se anota |
|---|---|
| tipo | `"convocatoria"` o `"modificacion"` (cambia una cuantía o un plazo de una convocatoria anterior). |
| organismo | El órgano que aparece en el título. Si el título solo dice "Orden", el ministerio que se mencione en el texto. |
| plazo_numero | El número: "Diez días" se anota `10`. |
| plazo_unidad | `"dias_habiles"`, `"dias_naturales"` o `"meses"`. |
| plazo_fecha_fin | Solo si el texto da una fecha límite, en formato `"AAAA-MM-DD"`. |
| cuantia_total | Total vigente de la convocatoria, en euros y sin separador de miles (decimales con punto). En una modificación, el total actualizado, no lo que se añade. |
| cuantia_max_beneficiario | Máximo por beneficiario, proyecto o premio, aunque esté fuera del apartado "Cuantía". |
| beneficiarios | Frase literal: solo el primer párrafo del apartado "Beneficiarios". |

Las modificaciones se quedan en el conjunto: sirven para comprobar que un método no se inventa lo que no está.

## Cómo rellenar

1. Abre el documento y su entrada en `datos/etiquetas.json` (mismo `id`).
2. Cambia los `null` por lo que diga el texto. Los textos van entre comillas y los números sin ellas.
3. Si el texto contiene comillas dobles, escríbelas como `\"`.
4. Cuando termines el documento, pon `"revisado": true`.
