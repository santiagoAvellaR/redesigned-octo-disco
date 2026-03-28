# TD — Esteganografía

Estas notas resumen la lógica del TD y las ideas importantes que pueden aparecer en el examen.

---

# Parte 1 — Máscaras, imágenes y síntesis

## Máscara
### ¿Qué se entiende por máscara?
Una **máscara** es una imagen que sirve para **seleccionar una zona** o **indicar dónde se cumple una condición**.

En este TD, la máscara se usa para definir qué píxeles pertenecen a un disco y cuáles no.

En una máscara binaria:
- `0` → negro → píxel no seleccionado
- `255` → blanco → píxel seleccionado

Ejemplo:
si un píxel está dentro del círculo, se pone en 255; si está fuera, se pone en 0.

---

## Recordatorio sobre imágenes
- `shape` → dimensiones de la imagen  
  En general: `(alto, ancho, canales)`

- Si no hay tercera dimensión de canales, la imagen está en **escala de grises**

- `dtype` → tipo de dato de cada píxel  
  Ejemplo frecuente: `uint8`

- `min` → valor mínimo en toda la imagen

- `max` → valor máximo en toda la imagen

En imágenes `uint8`, los valores normalmente van de:
- `0` → negro
- `255` → blanco o intensidad máxima

---

## Idea importante de la Parte 1
La máscara no “guarda color” por sí sola.  
Lo que hace es decir **dónde activar** un canal o una región.

Por eso en la parte RGB:
- una máscara puede ir al canal rojo,
- otra al verde,
- otra al azul,

y así se forma la imagen color final.

---

# Parte 2 — Esteganografía

## Idea general
La **esteganografía** consiste en **esconder una información dentro de otra**, intentando que el cambio sea lo menos visible posible.

En este TD:
- imagen visible = `chelsea`
- imagen a esconder = `page`

El objetivo no es mezclar “bonito”, sino **ocultar** una imagen dentro de otra.

---

## ¿Por qué la componente con media más alta es en la que se debe esconder el mensaje?
Esta idea vale sobre todo para la **técnica ingenua** del TD, donde se modifica un canal usando una operación tipo `maximum`.

Si una componente tiene una **media más alta**, significa que sus intensidades ya son grandes en promedio.  
Entonces, al modificarla, el cambio relativo puede notarse menos que en un canal más oscuro.

Ejemplo intuitivo:
- si un canal ya tiene muchos valores altos, agregar o imponer valores altos puede disimularse más;
- en cambio, en un canal oscuro, una modificación fuerte resalta enseguida.

Por eso, **a priori**, conviene esconder el mensaje en la componente con intensidades más elevadas.

Importante: esto **no es una regla universal** para toda técnica de esteganografía.  
Es una idea razonable para este ejercicio y esta forma simple de fusión.

---

## ¿Por qué esta técnica es mala?
La técnica ingenua del TD es mala porque **modifica demasiado la imagen visible**.

En vez de esconder la información de manera discreta:
- altera fuertemente uno de los canales,
- deja rastros visibles,
- la imagen secreta puede llegar a notarse directamente.

En otras palabras:
- funciona como “incrustación”,
- pero no como una buena esteganografía.

Una buena técnica debe:
- conservar lo más posible la apariencia de la imagen original,
- y al mismo tiempo permitir recuperar la información escondida.

La técnica ingenua falla sobre todo en el primer punto.

---

# Técnica LSB

## ¿Qué es?
LSB significa **Least Significant Bit**, es decir, **bit menos significativo**.

La idea es esconder la información en los bits de menor peso de la imagen visible, porque esos bits influyen menos en la apariencia final del píxel.

En una codificación de 8 bits:
- los bits de la izquierda tienen más peso visual,
- los bits de la derecha tienen menos peso.

Ejemplo:
- cambiar un bit fuerte cambia mucho el nivel de gris,
- cambiar un bit débil cambia poco.

Por eso LSB es mucho más discreta que una sustitución fuerte del canal.

---

## ¿Qué bits usar?
En el TD se trabaja con 8 bits y se reparten así:

- **imagen visible** → se conservan los **4 bits más significativos**
- **imagen a esconder** → se toman sus **4 bits más significativos**, pero luego se colocan en los **4 bits menos significativos** de la imagen final

O sea:

- visible: bits `7 6 5 4`
- secreta: bits `7 6 5 4`, que después se desplazan para ocupar `3 2 1 0`

### Justificación
La imagen visible debe conservar sus bits más importantes porque son los que determinan la mayor parte del aspecto visual.

La imagen secreta se guarda en los bits bajos porque ahí produce menos perturbación.

---

## ¿Qué significa “truncar” acá?
Aquí **truncar** significa **poner en cero los bits menos significativos**.

Por ejemplo, si se conservan solo los 4 bits altos:
- los 4 bits bajos se eliminan,
- el valor queda redondeado al múltiplo de 16 inferior.

Ejemplo conceptual:
- `173` en binario se aproxima a `160`
- `58` se aproxima a `48`

Entonces truncar no significa “cortar la imagen”, sino **reducir su precisión binaria**.

---

# Desplazar y ensamblar

## Explicación conceptual
Una vez truncada la imagen secreta a sus 4 bits fuertes, esos bits todavía están en la parte alta del byte.

Para poder esconderlos en la imagen visible, hay que:
1. **desplazarlos hacia la derecha** 4 posiciones  
2. así pasan a ocupar los 4 bits bajos  
3. luego se combinan con la imagen visible truncada

La lógica es:
- la imagen visible ocupa la parte alta del byte
- la imagen secreta ocupa la parte baja del byte

Entonces ambas pueden convivir en el mismo píxel sin superponerse.

---

## Ensamblado
Después del desplazamiento, la combinación se hace con una operación lógica tipo OR.

Resultado:
- arriba quedan los bits importantes de la imagen visible
- abajo quedan los bits importantes de la imagen secreta, comprimidos

Esto produce una imagen final muy parecida a la original, pero que contiene el mensaje escondido.

---

# Recomponer la imagen color y comentar

## Caso de la técnica ingenua
Cuando se recompone la imagen del gato reemplazando el canal rojo por el canal modificado de la técnica ingenua:
- la alteración suele verse bastante,
- la imagen deja de parecer natural,
- la información escondida no está bien disimulada.

### Comentario
La técnica es demasiado agresiva.  
Sirve para entender el principio de esconder información, pero no es una buena solución de esteganografía.

### ¿Cómo mejorar el procedimiento?
La mejora clara es usar **LSB**, porque:
- modifica mucho menos la imagen visible,
- conserva mejor la estructura del canal original,
- y permite recuperar la imagen escondida.

También se puede experimentar:
- escondiendo en distintos canales,
- comparando qué canal deja menos artefactos visuales,
- usando menos bits para ocultar información, aunque eso reduce la calidad de recuperación.

---

## Caso LSB
Cuando se recompone la imagen color usando LSB:
- la imagen resultante se parece mucho más a la original,
- la modificación es más difícil de notar,
- la técnica es claramente mejor que la anterior.

### Comentario
La razón es que solo se alteran los bits menos significativos, que tienen poco peso visual.

Por eso:
- visualmente la imagen cambia poco,
- pero la información escondida sigue presente.

---

# Comparación entre usar R, G y B

## ¿Qué pasa si se esconde en R, G o B?
El resultado visual puede cambiar según el canal elegido.

### Idea general
- si el canal elegido ya tiene intensidades altas o mucha textura, la modificación puede disimularse mejor;
- si el canal elegido es más uniforme o más sensible visualmente, el cambio puede notarse más.

### En este TD
Como `chelsea` tiene muchos tonos cálidos, esconder en **R** puede integrarse bastante bien.

### Comentario para examen
No existe una respuesta absoluta válida para toda imagen:
- depende del contenido de la imagen,
- de la técnica usada,
- y de la sensibilidad visual al canal modificado.

En este TD, la comparación entre R, G y B sirve justamente para ver que **el mejor canal depende del contexto**.

---

# Histograma para la detección de manipulación

## Explicación
El histograma muestra cuántos píxeles tienen cada nivel de intensidad.

Cuando una imagen es modificada para esconder información, su distribución estadística puede cambiar.

Por eso el histograma sirve como herramienta de detección:
- puede mostrar irregularidades,
- valores anormalmente frecuentes,
- huecos o patrones poco naturales.

La esteganografía no siempre es visible a simple vista, pero muchas veces deja rastros estadísticos.

---

## ¿Por qué los saltos, picos y espacios que se ven entre barras en el histograma?
Esto ocurre porque la manipulación binaria altera la distribución de los niveles.

### En particular:
- al **truncar**, muchos valores se convierten en múltiplos de 16;
- entonces ciertos niveles aparecen mucho,
- y otros dejan de aparecer.

Eso genera:
- **picos** → niveles con mucha frecuencia
- **espacios** → niveles que desaparecen o aparecen muy poco
- **saltos** → cambios bruscos entre barras vecinas

### En LSB
Aunque el efecto puede ser más sutil que en la técnica ingenua, la modificación de los bits bajos también puede dejar una estructura artificial en el histograma.

---

# Recuperación de la imagen

## ¿Cómo se recupera?
Para recuperar la imagen escondida:
1. se extraen los bits bajos de la imagen fusionada,
2. luego se los vuelve a desplazar hacia la izquierda,
3. así se reconstruye una versión visible de la imagen secreta.

---

## ¿Por qué la imagen recuperada no es igual?
Porque **no se guardó toda la información original**.

Solo se conservaron **4 bits** de la imagen secreta, no los 8.

Eso implica:
- pérdida de precisión,
- cuantización,
- menos niveles de gris disponibles.

En consecuencia:
- la imagen recuperada sigue siendo reconocible,
- pero no es idéntica a la original.

Dicho de otra forma:
la técnica sacrifica calidad de la imagen escondida para poder ocultarla con poco impacto visual.

---

# Respuestas rápidas para memorizar

## 1. ¿Qué es una máscara?
Una imagen binaria que selecciona una región de interés.

## 2. ¿Por qué esconder en la componente con media más alta?
Porque, con la técnica ingenua, el cambio relativo puede notarse menos en un canal ya intenso.

## 3. ¿Por qué la técnica ingenua es mala?
Porque altera demasiado la imagen visible y la información escondida se vuelve perceptible.

## 4. ¿Qué es LSB?
Ocultar información en los bits menos significativos del píxel.

## 5. ¿Qué bits se usan?
Bits fuertes para la imagen visible; bits fuertes de la imagen secreta desplazados a bits débiles.

## 6. ¿Qué significa truncar?
Poner en cero los bits menos significativos.

## 7. ¿Por qué LSB es mejor?
Porque altera poco la apariencia visual de la imagen portadora.

## 8. ¿Por qué el histograma puede delatar manipulación?
Porque la distribución de intensidades deja de ser natural.

## 9. ¿Por qué la imagen recuperada no es igual?
Porque solo se guardó una parte de la información binaria original.

---

# Idea final para examen
La lógica del TD es comparar dos maneras de esconder información:

1. **método simple**
   - fácil de implementar
   - muy visible
   - mala esteganografía

2. **método LSB**
   - más inteligente
   - menos visible
   - recuperable
   - mejor compromiso entre ocultación y conservación visual