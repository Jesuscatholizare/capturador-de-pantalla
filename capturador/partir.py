"""Partir un PDF que ya existe en varios PDF más pequeños.

Dos maneras:
  * Tal cual (sin pérdida): copia las páginas originales. Rápido; conserva el
    texto, los enlaces y la calidad. Parte por número de páginas o por peso.
  * Convirtiendo: dibuja cada página como imagen y crea los PDF con las mismas
    opciones que las capturas (comprimido con máximo de MB, blanco y negro,
    solo texto). Parte por número de páginas.

En los dos modos se puede añadir OCR. Tal cual, el texto reconocido se pone,
invisible, encima de la página original (que no cambia), y solo en las
páginas que no traen texto.
"""
import shutil
import tempfile
from io import BytesIO
from pathlib import Path

from . import pdfs

DPI_CONVERSION = 200  # resolución al dibujar cada página como imagen


def _lector(ruta):
    from pypdf import PdfReader
    lector = PdfReader(str(ruta))
    if lector.is_encrypted:
        try:
            lector.decrypt("")
        except Exception:
            pass
        if lector.is_encrypted:
            raise ValueError("El PDF está protegido con contraseña: no se puede partir.")
    return lector


def informacion(ruta):
    """Páginas, peso y si trae texto (mirando las primeras páginas)."""
    ruta = Path(ruta)
    lector = _lector(ruta)
    total = len(lector.pages)
    con_texto = False
    for pagina in list(lector.pages)[:5]:
        try:
            if (pagina.extract_text() or "").strip():
                con_texto = True
                break
        except Exception:
            pass
    return {"paginas": total, "mb": ruta.stat().st_size / 1048576, "tiene_texto": con_texto}


def _indices(total, desde, hasta):
    desde = int(desde or 1)
    hasta = int(hasta or total)
    if not (1 <= desde <= hasta <= total):
        raise ValueError(f"Rango de páginas no válido: {desde}–{hasta} (el PDF tiene {total}).")
    return list(range(desde - 1, hasta))


def _nombre(destino, base, n, primera, ultima):
    return Path(destino) / f"{base}_parte_{n:03d}_paginas_{primera:04d}-{ultima:04d}.pdf"


def _escribir(lector, indices, archivo):
    from pypdf import PdfWriter
    escritor = PdfWriter()
    for i in indices:
        escritor.add_page(lector.pages[i])
    temporal = archivo.with_name(archivo.stem + ".tmp.pdf")
    with open(temporal, "wb") as f:
        escritor.write(f)
    temporal.replace(archivo)
    return archivo.stat().st_size


def _peso_de_pagina(lector, i):
    from pypdf import PdfWriter
    escritor = PdfWriter()
    escritor.add_page(lector.pages[i])
    b = BytesIO()
    escritor.write(b)
    return len(b.getvalue())


def _tiene_texto(lector, i):
    try:
        return bool((lector.pages[i].extract_text() or "").strip())
    except Exception:
        return False


def _pdfium():
    try:
        import pypdfium2 as pdfium
    except ImportError:
        raise ValueError("Para convertir o hacer OCR hace falta la librería pypdfium2. Cierra "
                         "el programa y ábrelo con ejecutar_sin_compilar.bat para que se instale.")
    return pdfium


def _dibujar(documento, i, dpi):
    return documento[i].render(scale=dpi / 72).to_pil().convert("RGB")


def _matriz(pagina):
    """Del espacio de la página tal como se ve (girada) al espacio del PDF.

    Devuelve (ancho, alto) visibles en puntos y la matriz (a, b, c, d, e, f).
    """
    caja = pagina.cropbox
    x0, y0, x1, y1 = float(caja.left), float(caja.bottom), float(caja.right), float(caja.top)
    giro = int(pagina.get("/Rotate", 0) or 0) % 360
    ancho, alto = x1 - x0, y1 - y0
    if giro == 90:
        return (alto, ancho), (0, 1, -1, 0, x1, y0)
    if giro == 180:
        return (ancho, alto), (-1, 0, 0, -1, x1, y1)
    if giro == 270:
        return (alto, ancho), (0, -1, 1, 0, x0, y1)
    return (ancho, alto), (1, 0, 0, 1, x0, y0)


def _ocr_tal_cual(ruta, lector, indices, ocr, dpi, progreso_ocr, aviso, temporal):
    """Pone el texto reconocido, invisible, sobre las páginas que no traen texto.

    Escribe el PDF resultante en `temporal` y devuelve su lector (o el mismo
    lector si no había nada que reconocer).
    """
    from pypdf import PdfReader, PdfWriter, Transformation
    from reportlab.pdfgen import canvas
    pdfium = _pdfium()
    pendientes = [i for i in indices if not _tiene_texto(lector, i)]
    if len(pendientes) < len(indices) and aviso:
        aviso(f"{len(indices) - len(pendientes)} página(s) ya traen texto: se dejan como están, "
              "sin OCR.")
    if not pendientes:
        return lector
    documento = pdfium.PdfDocument(str(ruta))
    capas, matrices, fallos = BytesIO(), [], 0
    c = canvas.Canvas(capas, pageCompression=1)
    try:
        for k, i in enumerate(pendientes, start=1):
            (ancho, alto), matriz = _matriz(lector.pages[i])
            imagen = _dibujar(documento, i, dpi)
            try:
                lineas = ocr(imagen)
            except Exception as e:
                fallos += 1
                lineas = []
                if aviso and fallos <= 3:
                    aviso(f"El OCR falló en la página {i + 1}: {e}")
            c.setPageSize((ancho, alto))
            pdfs._capa_de_texto(c, lineas, ancho / imagen.width, alto)
            c.showPage()
            matrices.append((i, matriz))
            if progreso_ocr:
                progreso_ocr(k, len(pendientes), i + 1)
    finally:
        documento.close()
    c.save()
    capa = PdfReader(BytesIO(capas.getvalue()))
    escritor = PdfWriter(clone_from=lector)
    for k, (i, matriz) in enumerate(matrices):
        escritor.pages[i].merge_transformed_page(capa.pages[k], Transformation(matriz))
    with open(temporal, "wb") as f:
        escritor.write(f)
    if fallos and aviso:
        aviso(f"El OCR falló en {fallos} página(s); esas quedan sin texto.")
    return _lector(temporal)


def partir(ruta, destino=None, desde=1, hasta=None, paginas_por_parte=None, max_mb=None,
           convertir=None, ocr=None, al_reconocer=None, progreso=None, aviso=None,
           progreso_ocr=None):
    """Parte el PDF `ruta`. Devuelve la lista de PDF creados.

    paginas_por_parte: páginas de cada parte (None = sin límite de páginas).
    max_mb: peso máximo de cada parte, solo en el modo tal cual (sin convertir).
    convertir: None (tal cual) o dict con formato, max_mb, gris (ver pdfs.FORMATOS).
    ocr: función de OCR (por ejemplo ocr.Reconocedor). Si tiene `.dpi`, las
        páginas se dibujan a esa resolución para reconocerlas.
    progreso_ocr(hechas, total, pagina): avance del OCR, página por página.
    """
    ruta = Path(ruta)
    lector = _lector(ruta)
    indices = _indices(len(lector.pages), desde, hasta)
    if paginas_por_parte is not None and paginas_por_parte < 1:
        raise ValueError("Las páginas por parte deben ser 1 o más.")
    destino = Path(destino) if destino else ruta.parent / f"{ruta.stem}_partes"
    destino.mkdir(parents=True, exist_ok=True)
    base = ruta.stem
    if convertir:
        if max_mb:
            raise ValueError("Al convertir, se parte por número de páginas; el peso de cada "
                             "PDF se controla con el máximo de la pestaña 5.")
        return _partir_convirtiendo(ruta, lector, indices, destino, base, paginas_por_parte,
                                    convertir, ocr, al_reconocer, progreso, aviso,
                                    progreso_ocr)
    if ocr is None:
        return _partir_tal_cual(lector, indices, destino, base, paginas_por_parte, max_mb,
                                progreso, aviso)
    temporal = destino / f"{base}.ocr.tmp.pdf"
    try:
        lector = _ocr_tal_cual(ruta, lector, indices, ocr, getattr(ocr, "dpi", DPI_CONVERSION),
                               progreso_ocr, aviso, temporal)
        return _partir_tal_cual(lector, indices, destino, base, paginas_por_parte, max_mb,
                                progreso, aviso)
    finally:
        try:
            temporal.unlink(missing_ok=True)
        except OSError:  # en Windows, si el archivo sigue abierto
            pass


def _partir_tal_cual(lector, indices, destino, base, paginas_por_parte, max_mb, progreso, aviso):
    limite = int(max_mb * 1024 * 1024) if max_mb else None
    pesos = {i: _peso_de_pagina(lector, i) for i in indices} if limite else {}
    creados, pendientes, n = [], list(indices), 0
    # el total de partes solo se sabe de antemano cuando se parte por páginas
    total = (-(-len(indices) // paginas_por_parte) if paginas_por_parte and not limite
             else None)
    while pendientes:
        # 1. proponer un grupo: por páginas y/o por el peso estimado de cada página
        grupo, acumulado = [], 0
        for i in pendientes:
            if paginas_por_parte and len(grupo) >= paginas_por_parte:
                break
            if limite and grupo and acumulado + pesos[i] > limite * 0.9:
                break
            grupo.append(i)
            acumulado += pesos.get(i, 0)
        n += 1
        # 2. escribirlo; si aun así pesa de más, quitar páginas del final
        while True:
            archivo = _nombre(destino, base, n, grupo[0] + 1, grupo[-1] + 1)
            peso = _escribir(lector, grupo, archivo)
            if not limite or peso <= limite or len(grupo) == 1:
                break
            archivo.unlink()
            grupo = grupo[:max(1, min(len(grupo) - 1, int(len(grupo) * limite / peso * 0.95)))]
        if limite and peso > limite and aviso:
            aviso(f"La página {grupo[0] + 1} sola ya pesa {peso / 1048576:.1f} MB, más que el "
                  f"máximo de {max_mb:g} MB: va sola en {archivo.name}. Para que pese menos, "
                  "usa «Convertir con las opciones de la pestaña 5».")
        creados.append(archivo)
        pendientes = pendientes[len(grupo):]
        if progreso:
            progreso(n, total, archivo)
    return creados


def _texto_de_pagina(lector, i):
    try:
        texto = lector.pages[i].extract_text() or ""
    except Exception:
        return []
    return [[(linea.strip(), 0, 0, 0, 0)] for linea in texto.splitlines() if linea.strip()]


def _partir_convirtiendo(ruta, lector, indices, destino, base, paginas_por_parte, convertir,
                         ocr, al_reconocer, progreso, aviso, progreso_ocr=None):
    pdfium = _pdfium()
    from PIL import Image
    dpi_ocr = getattr(ocr, "dpi", DPI_CONVERSION) if ocr is not None else DPI_CONVERSION
    dpi_dibujo = max(DPI_CONVERSION, dpi_ocr)
    hechas, fallos = 0, 0
    formato = convertir.get("formato", "comprimido")
    documento = pdfium.PdfDocument(str(ruta))
    tam = paginas_por_parte or len(indices)
    grupos = [indices[k:k + tam] for k in range(0, len(indices), tam)]
    creados, sin_texto = [], 0
    temporal = Path(tempfile.mkdtemp(prefix="capturador_partir_"))
    try:
        for n, grupo in enumerate(grupos, start=1):
            imagenes, lineas = [], {}
            for i in grupo:
                dibujo = _dibujar(documento, i, dpi_dibujo)
                imagen = dibujo
                if dpi_dibujo != DPI_CONVERSION:
                    f = DPI_CONVERSION / dpi_dibujo
                    imagen = dibujo.resize((max(1, round(dibujo.width * f)),
                                            max(1, round(dibujo.height * f))), Image.LANCZOS)
                ruta_img = temporal / f"pagina_{i + 1:04d}.png"
                imagen.save(ruta_img, compress_level=1)
                imagenes.append(ruta_img)
                propio = _texto_de_pagina(lector, i) if formato == "texto" else []
                if propio:  # «solo texto»: primero el texto que ya trae el PDF
                    lineas[ruta_img] = propio
                    if al_reconocer:
                        al_reconocer(ruta_img, sum(len(l) for l in propio))
                elif ocr is not None:
                    para_ocr = dibujo
                    if dpi_dibujo != dpi_ocr:
                        f = dpi_ocr / dpi_dibujo
                        para_ocr = dibujo.resize((max(1, round(dibujo.width * f)),
                                                  max(1, round(dibujo.height * f))), Image.LANCZOS)
                    try:
                        reconocidas = ocr(para_ocr)
                    except Exception as e:
                        fallos += 1
                        reconocidas = []
                        if aviso and fallos <= 3:
                            aviso(f"El OCR falló en la página {i + 1}: {e}")
                    # las cajas, en píxeles de la imagen que va al PDF
                    f = imagen.width / para_ocr.width
                    lineas[ruta_img] = [[(t, x * f, y * f, w * f, h * f) for t, x, y, w, h in l]
                                        for l in reconocidas]
                    hechas += 1
                    if progreso_ocr:
                        progreso_ocr(hechas, len(indices), i + 1)
            if formato == "texto" and ocr is None:
                sin_texto += sum(1 for r in imagenes if r not in lineas)
            archivo = _nombre(destino, base, n, grupo[0] + 1, grupo[-1] + 1)
            pdfs.crear_pdf(imagenes, archivo, dpi=DPI_CONVERSION, formato=formato,
                           max_mb=convertir.get("max_mb"), gris=convertir.get("gris", False),
                           aviso=aviso, numero_inicial=grupo[0] + 1,
                           lineas=lineas if (formato == "texto" or ocr is not None) else None)
            creados.append(archivo)
            for r in imagenes:
                r.unlink(missing_ok=True)
            if progreso:
                progreso(n, len(grupos), archivo)
    finally:
        documento.close()
        shutil.rmtree(temporal, ignore_errors=True)
    if fallos and aviso:
        aviso(f"El OCR falló en {fallos} página(s); esas quedan sin texto.")
    if sin_texto and aviso:
        aviso(f"{sin_texto} página(s) no traían texto y quedaron vacías en el PDF de solo "
              "texto. Activa el OCR para reconocerlas.")
    return creados
