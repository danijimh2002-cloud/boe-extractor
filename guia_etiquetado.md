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

## Casos dudosos (decididos con el conjunto de desarrollo)

1. Un solo premio, beca o entidad beneficiaria: `cuantia_max_beneficiario` es igual a `cuantia_total`.
2. No se calcula: si el total solo sale de sumar o multiplicar cifras, `cuantia_total` es `null`.
3. Solo dan una mensualidad: `cuantia_max_beneficiario` es `null`.
4. Varios máximos según el tipo de proyecto: se anota el más alto.
5. Días sin decir si son hábiles o naturales: se anota el número y `plazo_unidad` es `null`.
6. "Finalizará el tercer día hábil": `3` y `"dias_habiles"`.
7. Si el primer párrafo de beneficiarios es un título, se toma el que dice quién puede pedirla; si solo presenta una lista, se incluye la lista.

## Casos especiales

- Si el primer párrafo de "Beneficiarios" solo presenta una lista de quién puede pedir la ayuda, se incluyen los puntos de la lista separados por un espacio. Al comparar se ignoran los saltos de línea.
- Si hay cuantías parciales y el texto no da el total, `cuantia_total` es `null`: no se suman.
- Si el plazo no dice si los días son hábiles o naturales, se anota el número y `plazo_unidad` queda `null`.

## Casos aparecidos al etiquetar la evaluación

Se apuntan para que las etiquetas sean coherentes. No se usan para ajustar los métodos.

1. Plazos distintos para la entidad y para la persona: el de la entidad.
2. Plazos para un anticipo y para la ayuda: el de la ayuda.
3. Varios periodos con la misma duración: esa duración.
4. Importe "máximo anual" de una sola beca: se anota como total y como máximo.
5. Modificación que solo dice lo que se añade: `cuantia_total` es `null`.
6. Máximos distintos en cada fase de una beca: el más alto.
7. Si el primer párrafo de beneficiarios ya dice quién puede y luego lista requisitos, solo ese párrafo.
8. Si "Beneficiarios" solo pone una condición, se anota ese párrafo tal cual.

## Casos aparecidos al etiquetar el conjunto final

1. Muchos plazos distintos, uno por tipo de ayuda: el plazo es `null`.
2. Si el título solo dice "Orden" y el texto menciona dos ministerios: el que firma.
3. Máximos distintos según la actuación: el más alto.
4. Modificación que no dice cuántos beneficiarios hay: `cuantia_max_beneficiario` es `null`.

## Cómo rellenar

1. Abre el documento y su entrada en `datos/etiquetas.json` (mismo `id`).
2. Cambia los `null` por lo que diga el texto. Los textos van entre comillas y los números sin ellas.
3. Si el texto contiene comillas dobles, escríbelas como `\"`.
4. Cuando termines el documento, pon `"revisado": true`.
