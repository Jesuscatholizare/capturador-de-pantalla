# Capturador 1.8.1: graba, repite, captura y crea PDF

Este programa graba lo que haces con el ratón y el teclado, lo repite las veces que le indiques, toma una captura de pantalla en cada vuelta y al final junta las imágenes en PDF de 30 páginas.

## Instalación en Windows 10/11

### 1. Instala Python (una sola vez)
1. Entra a https://www.python.org/downloads/ y pulsa el botón amarillo **Download Python 3.12** (o la versión que aparezca).
2. Abre el instalador y, **antes de pulsar «Install Now»**, marca abajo la casilla **«Add python.exe to PATH»**. Si no la marcas, el programa no encontrará Python.
3. Deja todo lo demás como viene y pulsa **Install Now**.

### 2. Descarga el código
1. Entra a https://github.com/Jesuscatholizare/capturador-de-pantalla
2. Pulsa el botón verde **`<> Code`** y luego **Download ZIP**.
3. En tu carpeta **Descargas**, haz clic derecho sobre `capturador-de-pantalla-main.zip` y elige **Extraer todo…**. Elige una carpeta fácil, por ejemplo `C:\Capturador`.

### 3. Crea el programa (una sola vez)
1. Abre la carpeta que extrajiste. Dentro hay otra carpeta, `capturador-de-pantalla-main`.
2. Haz doble clic en **`crear_portable_windows.bat`**.
   - Si Windows dice «Windows protegió su PC», pulsa **Más información** y luego **Ejecutar de todas formas**.
3. Se abre una ventana negra que descarga e instala las librerías. Tarda unos 2 a 5 minutos.
4. Cuando diga **«Listo: dist\Capturador.exe»**, pulsa una tecla para cerrarla.

### 4. Abre el programa
- Entra a la carpeta **`dist`** y haz doble clic en **`Capturador.exe`**.
- Puedes copiar ese archivo al Escritorio o a una memoria USB: funciona solo, sin el resto de la carpeta.
- Si el antivirus lo bloquea, es porque el programa controla el teclado y el ratón y no lleva firma digital. Puedes permitirlo, o abrir el programa con **`ejecutar_sin_compilar.bat`**, que hace lo mismo sin crear el `.exe`.

### Si tu equipo no deja crear o abrir el `.exe` (Device Guard)
En equipos de una empresa o institución puede aparecer: *«…ha sido bloqueado por la directiva de Device Guard de su organización»*. Es una regla de seguridad del área de sistemas que solo deja ejecutar programas aprobados. **No intentes saltarla.**

El programa funciona igual sin `.exe`: haz doble clic en **`ejecutar_sin_compilar.bat`**. La primera vez instala lo necesario (unos minutos); después se abre directamente. Deja abierta la ventana negra mientras usas el Capturador.

Si también se bloquea así, pide al área de sistemas que autorice Python y las librerías de `requirements.txt`.

### 5. Primera prueba
1. En la pestaña **3. Imágenes**, elige la carpeta donde se guardarán las capturas y pulsa **Probar una captura**.
2. En **1. Grabar**, pulsa **● Grabar** y haz un clic en «página siguiente» de cualquier documento. Luego pulsa **F9** para terminar.
3. En **2. Repetir y capturar**, pon **5** repeticiones y pulsa **▶ Iniciar**. No toques el ratón mientras trabaja.

> Si en la ventana negra del paso 3 aparece un error, copia el texto completo: con él se puede encontrar la causa.

## Uso paso a paso

### 1. Grabar
- Deja abierto lo que quieres capturar (el visor, el libro, la web…).
- Pulsa **● Grabar**. La ventana se minimiza y, tras 3 segundos y un pitido, aparece arriba a la derecha un recuadro rojo **● GRABANDO** con un contador.
- Haz **una sola vuelta**: por ejemplo, el clic en «página siguiente». **No hace falta grabar la captura**: la toma el programa.
- Para terminar, pulsa **■ Terminar** en el recuadro rojo, o **F9**. En muchas laptops hay que pulsar **Fn + F9**.
- **Marcar captura** (o F8) solo sirve para el modo «en las marcas».
- Lo que hagas dentro del recuadro rojo no se graba.
- El contador **Acciones** debe subir al mover el ratón. Si se queda en 0, el equipo no deja leer el ratón y el teclado (política de seguridad o permisos).
- Guarda la macro con **Guardar macro…** si la quieres reutilizar otro día.

### 2. Repetir y capturar
- **Repeticiones**: cuántas vueltas dará.
- **¿Cuándo capturar?**
  - *Capturar y luego hacer las acciones* (**por defecto**): captura la página que está en pantalla y después pasa a la siguiente. La primera imagen es la página que tenías al pulsar Iniciar. En la última vuelta ya no pasa de página.
  - *Hacer las acciones y luego capturar*: primero pasa de página y después captura. Así la página inicial **no** se captura.
  - *En las marcas (F8)*: una imagen en cada marca que pusiste al grabar.
  - *Ambos*: en las marcas y además al final de la vuelta.
- **Espera antes de capturar**: margen para que la página cargue (800 ms por defecto). Si las páginas tardan, súbela.
- **Velocidad**: 1 reproduce al mismo ritmo en que grabaste; 2, al doble.

### 3. Imágenes
- Elige la **carpeta**. Las imágenes se llaman `captura_00001.png`, `captura_00002.png`…
- **Monitor**: `1` es la pantalla principal, `2` la segunda y `0` las dos juntas. Solo cuenta cuando no hay áreas marcadas.
- **Áreas a capturar**: pulsa **➕ Añadir área…**. Se oscurecen **las dos pantallas** y arrastras sobre la zona que quieres. Repítelo para el **área 2**: las que ya marcaste se ven en amarillo. Puedes marcar las que necesites y en cualquier pantalla.
  - Cada área se guarda como **imagen separada y en orden**: con dos áreas, `captura_00001` es el área 1, `captura_00002` el área 2, `captura_00003` otra vez el área 1… En el PDF quedan intercaladas igual, como las páginas izquierda y derecha de un libro abierto.
  - Las áreas quedan fijas para todas las vueltas, y el programa las recuerda para la próxima vez.
  - Sin áreas, se captura el monitor completo.
- **Probar una captura** guarda `_prueba\prueba.png` (o `prueba_area1.png`, `prueba_area2.png`…) para comprobar las zonas. Va en la subcarpeta `_prueba`, así que no se mete en los PDF.
- Con dos áreas, cada vuelta produce dos imágenes: **100 repeticiones = 200 imágenes**. La pestaña 2 muestra el total.

### 4. Si algo falla
**Puede haber páginas en blanco** (activada por defecto). Entre capítulos suele haber páginas en blanco: con esta opción el programa **no se detiene**. Cuando ve una página en blanco espera los reintentos, por si la página aún está cargando. Si sigue en blanco, la guarda como una página más y lo anota en `registro.csv` («página en blanco aceptada»).
- Cuenta como página en blanco una imagen **clara y casi uniforme**, aunque lleve el número de página o una cabecera pequeña.
- Dos páginas en blanco seguidas también se aceptan.
- Una imagen **negra** (pantalla bloqueada o apagada) se sigue tratando como error.

Cada captura se comprueba antes de guardarla:
- **Imagen vacía**: toda negra o toda blanca, porque la pantalla estaba bloqueada o la página no había cargado.
- **Igual a la anterior**: la página no cambió, porque el clic no hizo efecto o el visor tardó.

Si la captura falla, el programa **espera y reintenta** (3 veces por defecto). Si sigue fallando, hace lo que hayas elegido:
- **Preguntarme**: suena un aviso, aparece la ventana y eliges:
  - *Reintentar*: vuelve a probar la captura.
  - *Pausar para arreglarlo*: corriges la pantalla a mano, pulsas **Continuar** y el programa vuelve a tomar esa misma captura.
  - *Guardarla así*: la guarda y lo anota en el registro.
  - *Detener*.
- **Guardar igual y anotarlo**: no se detiene nunca; revisas después `registro.csv`.
- **Detener**: se detiene en esa captura.

### Ejemplo: vas en la 154 de 200 y algo sale mal

**Caso A, el programa lo detecta solo.** Reintenta la 154. Si no se arregla, te pregunta. Eliges *Pausar*, pones en pantalla la página 154, pulsas **Continuar**: toma la 154 y sigue con la 155.

**Caso B, lo ves tú.** Por ejemplo, la 152 salió cortada.
1. Pulsa **F9** (pausa). La ventana aparece.
2. Pon en pantalla lo que debía salir en la 152, escribe **152** en «Rehacer la captura nº» y pulsa **Recapturar ahora**. Solo se reemplaza esa imagen.
3. Vuelve a dejar la pantalla donde estaba y pulsa **Continuar** (o F9).

**Caso C, se detuvo, se cerró o se apagó el equipo.** El avance se guarda tras cada imagen en `progreso.json`.
1. Abre el programa y elige la misma carpeta.
2. Pulsa **Continuar donde se quedó**: «Empezar en» queda, por ejemplo, en **154**.
3. Deja en pantalla la página 154 y pulsa **Iniciar**. Las imágenes 1–153 no se tocan.

**F10** detiene todo en cualquier momento y suelta las teclas que hubiera pulsadas.

### 5. PDF
- **Imágenes por PDF**: 30 por defecto.
- Al terminar se crean solos en la subcarpeta `PDF`: `lote_001_paginas_00001-00030.pdf`, `lote_002_paginas_00031-00060.pdf`… El último lleva las que sobren.
- Se crean solos **solo si terminan todas las repeticiones** y está marcada **«Crear los PDF automáticamente al terminar»**. Si la ejecución se detiene antes (F10, Detener o un error), el programa pregunta si quieres crear ya los PDF con las capturas que hay. Si después continúas, al terminar se vuelven a crear con todas y reemplazan a los anteriores.
- **Crear PDF ahora con la carpeta…** sirve para cualquier carpeta de imágenes, aunque no las haya hecho este programa.

### Peso de los PDF
Las capturas sin comprimir pesan mucho: unos 2 MB por página con papel texturizado (60 páginas ≈ 100 MB). En **Peso de los PDF** eliges:

| Opción | 60 páginas (prueba con páginas de libro) | Para qué |
|---|---|---|
| **Comprimido, máximo N MB por PDF** (por defecto: 5 MB) | ≈ 4 MB con máximo 5; ≈ 9 MB con máximo 10 | Lo normal. Ajusta la compresión **página a página** hasta que cada PDF quepa en el máximo. Con «escala de grises» quita el color. |
| **Blanco y negro** | ≈ 5 MB | Libros de solo texto: el texto queda muy nítido; las fotos y los grises se pierden. |
| **Solo texto, sin imágenes** | ≈ 0,1 MB | Usa el OCR y crea un PDF con solo el texto (una página por captura) y además un **.txt**. Ideal para subirlo a Drive y trabajarlo con Claude. |
| **Máxima calidad** | ≈ 100 MB | Sin pérdida, por si necesitas la imagen perfecta. |

- Si un PDF no cabe en el máximo ni con la compresión más fuerte, el registro lo avisa y sugiere qué cambiar: escala de grises, blanco y negro o menos imágenes por PDF.
- El peso de cada PDF aparece en el registro al crearlo.
- El OCR se hace **sobre la captura original, antes de comprimir**, así que comprimir no empeora el texto reconocido.
- **Puedes rehacer los PDF con otro peso cuando quieras**: las imágenes siguen en la carpeta. Elige el formato y pulsa **Crear PDF ahora con la carpeta…**. Los PDF anteriores con el mismo nombre se reemplazan.

### OCR: texto buscable y copiable
- Marca **«Añadir OCR: texto buscable y copiable (OCR de Windows)»**. El PDF se ve igual, pero lleva el texto debajo de cada página: puedes **buscar con Ctrl+F**, **seleccionar y copiar**, y los lectores de pantalla lo pueden leer.
- Usa el **OCR que trae Windows 10/11**: no hay que instalar ningún programa aparte. La primera vez que abres la versión nueva, `ejecutar_sin_compilar.bat` instala unas librerías pequeñas.
- Reconoce los **idiomas instalados en Windows** (Configuración → Hora e idioma → Idioma). Si tu Windows está en español, ya está listo.
- **Antes de un libro entero, pruébalo**: haz *Probar una captura* (pestaña 3) y pulsa **Comprobar OCR**. En el registro aparece el idioma y el texto que reconoció de esa captura.
- Tarda un par de segundos más por página. Si el OCR falla en alguna página, esa página va sin texto y se avisa en el registro; los PDF se crean igual.
- Si el OCR no está disponible (por ejemplo, porque la organización bloquea las librerías), el programa lo avisa y crea los PDF solo con las imágenes.
- Calidad: muy buena en texto impreso normal. Peor en letra muy pequeña, tablas complejas, manuscritos o fotos inclinadas. Para mejorarla, que el área capturada muestre la página **lo más grande posible** (zoom del visor).

### 6. Partir PDF
Parte **cualquier PDF** que ya tengas (no hace falta que lo haya creado el programa), por ejemplo para que cada parte quepa en el conector de Drive.
1. Pulsa **Elegir…** y selecciona el PDF. Debajo aparece cuántas páginas tiene, cuánto pesa y si trae texto.
2. **Páginas desde / hasta:** qué páginas usar. Por defecto, todas.
3. **Cómo partirlo:**
   - **Cada N páginas:** partes de N páginas (la última, con las que sobren).
   - **Por peso: máximo N MB por parte:** junta tantas páginas como quepan en ese peso. Si una sola página pesa más que el máximo, va sola en su parte y el registro lo avisa.
   - **No partir:** un solo PDF con las páginas elegidas (sirve para sacar un capítulo).
4. **Contenido:**
   - **Tal cual:** copia las páginas sin cambiarlas. Es rápido, no pierde calidad y conserva el texto que ya tuviera el PDF.
   - **Convertir con el peso de la pestaña 5:** convierte cada página en imagen y aplica el peso elegido allí (comprimido con máximo de MB, gris, blanco y negro, solo texto). Sirve para **aligerar un PDF que pesa demasiado**. Con «Solo texto» usa primero el texto que ya traiga el PDF y, si una página no lo tiene, el OCR. Al convertir, se parte por número de páginas, no por peso: el peso lo controla el máximo de la pestaña 5. Si el PDF trae texto y lo conviertes en imágenes sin OCR, el programa te avisa de que ese texto se perderá.
5. **OCR** (opcional): marca **«Añadir OCR a las páginas que no traen texto»** y elige la calidad. Esta casilla es la de esta pestaña; la de la pestaña 5 es para los PDF de capturas.
   - Con **Tal cual**, la página **no cambia**: el texto reconocido va invisible encima, para buscar con Ctrl+F y copiar. Las páginas que ya traen texto se dejan como están.
   - Con **Convertir**, el texto va sobre cada página convertida.
   - **Calidad:** el OCR de Windows no tiene un ajuste de calidad propio. Lo que cambia es la resolución con que se lee cada página y cómo se prepara antes de leerla:

     | Calidad | Qué hace | Para qué |
     |---|---|---|
     | Rápida | Lee la página a 150 ppp | Texto normal, nítido (libros digitales, buenos escaneos) |
     | Media (recomendada) | 220 ppp; amplía las páginas pequeñas | Casi todo |
     | Máxima | 300 ppp, grises, más contraste y enfoque suave | Letra pequeña, notas al pie, escaneos pálidos o borrosos. Es la más lenta |

   - **Pruébalo antes con pocas páginas:** pon, por ejemplo, desde 1 hasta 5, parte con «Media» y con «Máxima», y busca con Ctrl+F una palabra difícil en cada resultado. Si las dos encuentran lo mismo, usa la media: es más rápida.
   - El registro muestra el avance cada 10 páginas y cuánto falta, más o menos. Si el OCR de Windows no está disponible, el programa lo dice y no parte el PDF: quita «Añadir OCR» para partirlo sin texto.
6. Pulsa **Partir PDF**. Las partes quedan **junto al PDF, en la carpeta `<nombre>_partes`**, con nombres como `libro_parte_001_paginas_0001-0030.pdf`: los números son las páginas del PDF original. El PDF original no se toca.

## Dejarlo trabajando de noche
- Mientras trabaja (y mientras crea los PDF), el programa pide a Windows que **no se suspenda ni apague la pantalla**. Al terminar, o si se detiene, **el equipo vuelve a su configuración normal** y se suspenderá cuando le toque.
- Lo que el programa **no** puede evitar:
  - **Cerrar la tapa de la laptop.** Déjala abierta y **enchufada**.
  - **El bloqueo de pantalla** que impone una organización (en equipos con Device Guard es habitual). Si se bloquea, las capturas fallan y el programa se detiene o pregunta, según lo que hayas elegido; luego se reanuda con «Continuar donde se quedó». Para una noche entera, elige en la pestaña 4 **«Guardarla igual y anotarlo»** o **«Detener»**, para que no se quede esperando tu respuesta.
  - **Reinicios por actualizaciones de Windows.** Pospónlos antes de irte.
- Haz antes una prueba corta para confirmar que todo va bien.

## Archivos en la carpeta de destino
| Archivo | Para qué |
|---|---|
| `captura_00001.png`… | Las imágenes |
| `progreso.json` | Dónde va: permite reanudar |
| `registro.csv` | Cada fallo, reintento y decisión, con fecha (se abre en Excel) |
| `PDF\` | Los PDF por lotes |
| `_prueba\` | Las capturas de prueba (no entran en los PDF) |

## Límites conocidos
- La macro repite **posiciones de pantalla**. Si mueves la ventana, cambias la resolución o la escala de Windows entre la grabación y la reproducción, los clics caen en otro sitio. Graba con la ventana maximizada.
- Mientras se ejecuta, no uses el ratón ni el teclado. Para intervenir, pulsa **F9** antes.
- Al reanudar, el programa no sabe qué hay en pantalla: tú dejas a la vista la página que corresponde.
- Con *marcas* o con varias áreas (varias capturas por vuelta), al reanudar a mitad de una vuelta se rehace la vuelta completa desde su primera captura. El programa avisa.
- Al reanudar, usa las mismas áreas que la primera vez; si no, la numeración (área 1, área 2…) no cuadra. El programa avisa si cambiaron.
- Al pausar con una tecla o un botón del ratón pulsados (un arrastre, por ejemplo), la pausa espera a que se suelten.
- Las combinaciones que Windows reserva para sí (Ctrl+Alt+Supr, Win+L) no se pueden reproducir.

## Para desarrolladores
- Código en `capturador/`: `grabador.py` (pynput), `reproductor.py`, `motor.py` (repeticiones, reintentos y progreso), `capturas.py` (mss y validación), `pdfs.py` (ReportLab, capa de texto invisible), `partir.py` (pypdf y pypdfium2), `ocr.py` (Windows.Media.Ocr vía pywinrt), `energia.py` (evita la suspensión), `app.py` (tkinter).
- `requirements-ocr.txt` es opcional: si no se instala, todo funciona salvo el OCR.
- Pruebas: `python -m pytest pruebas`.
