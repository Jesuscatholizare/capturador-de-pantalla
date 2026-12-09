"""Pruebas de «Partir PDF» con PDF creados aquí mismo."""
import sys
from pathlib import Path

import pytest
from PIL import Image
from pypdf import PdfReader
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from capturador import partir  # noqa: E402


def pdf_de_texto(ruta, paginas=25):
    c = canvas.Canvas(str(ruta))
    for n in range(1, paginas + 1):
        c.drawString(72, 750, f"Página {n}: la niñez «feliz»")
        c.showPage()
    c.save()
    return ruta


def pdf_de_imagenes(ruta, paginas=12, lado=700):
    """Páginas con imagen de ruido: cada una pesa cientos de KB."""
    c = canvas.Canvas(str(ruta))
    for n in range(paginas):
        img = Image.effect_noise((lado, lado), 60).convert("RGB")
        c.setPageSize((lado, lado))
        c.drawImage(ImageReader(img), 0, 0, lado, lado)
        c.drawString(20, 20, f"Página {n + 1}")
        c.showPage()
    c.save()
    return ruta


def paginas(ruta):
    return len(PdfReader(str(ruta)).pages)


def test_informacion(tmp_path):
    info = partir.informacion(pdf_de_texto(tmp_path / "libro.pdf"))
    assert info["paginas"] == 25 and info["tiene_texto"] and info["mb"] > 0


def test_partir_por_paginas(tmp_path):
    origen = pdf_de_texto(tmp_path / "libro.pdf")
    avance = []
    partes = partir.partir(origen, paginas_por_parte=10, progreso=lambda n, t, a: avance.append((n, t)))
    assert [p.name for p in partes] == ["libro_parte_001_paginas_0001-0010.pdf",
                                        "libro_parte_002_paginas_0011-0020.pdf",
                                        "libro_parte_003_paginas_0021-0025.pdf"]
    assert partes[0].parent == tmp_path / "libro_partes"
    assert [paginas(p) for p in partes] == [10, 10, 5]
    assert "Página 11: la niñez «feliz»" in PdfReader(str(partes[1])).pages[0].extract_text()
    assert avance == [(1, 3), (2, 3), (3, 3)]


def test_partir_un_rango(tmp_path):
    origen = pdf_de_texto(tmp_path / "libro.pdf")
    partes = partir.partir(origen, desde=5, hasta=12, paginas_por_parte=3)
    assert [p.name[-13:] for p in partes] == ["_0005-0007.pdf"[-13:], "_0008-0010.pdf"[-13:],
                                              "_0011-0012.pdf"[-13:]]
    assert [paginas(p) for p in partes] == [3, 3, 2]
    with pytest.raises(ValueError):
        partir.partir(origen, desde=20, hasta=30)


def test_sin_partir_solo_extrae_el_rango(tmp_path):
    origen = pdf_de_texto(tmp_path / "libro.pdf")
    partes = partir.partir(origen, desde=3, hasta=9)
    assert len(partes) == 1 and paginas(partes[0]) == 7


def test_partir_por_peso(tmp_path):
    origen = pdf_de_imagenes(tmp_path / "fotos.pdf")
    total_mb = origen.stat().st_size / 1048576
    partes = partir.partir(origen, max_mb=1.5)
    assert total_mb > 4
    assert all(p.stat().st_size <= 1.5 * 1048576 for p in partes)
    assert sum(paginas(p) for p in partes) == 12
    numeros = [p.stem.split("_paginas_")[1] for p in partes]
    assert numeros[0].startswith("0001") and numeros[-1].endswith("0012")


def test_pagina_mas_pesada_que_el_limite_va_sola(tmp_path):
    origen = pdf_de_imagenes(tmp_path / "fotos.pdf", paginas=3)
    avisos = []
    partes = partir.partir(origen, max_mb=0.1, aviso=avisos.append)
    assert [paginas(p) for p in partes] == [1, 1, 1]
    assert len(avisos) == 3 and "más que el máximo" in avisos[0]


def test_convertir_a_solo_texto_usa_el_texto_del_pdf(tmp_path):
    pytest.importorskip("pypdfium2")
    origen = pdf_de_texto(tmp_path / "libro.pdf", paginas=6)
    partes = partir.partir(origen, paginas_por_parte=4, convertir={"formato": "texto"})
    assert [p.name for p in partes] == ["libro_parte_001_paginas_0001-0004.pdf",
                                        "libro_parte_002_paginas_0005-0006.pdf"]
    txt = partes[1].with_suffix(".txt").read_text(encoding="utf-8")
    assert "===== Página 5" in txt and "Página 6: la niñez «feliz»" in txt


def test_convertir_comprimido_respeta_el_maximo(tmp_path):
    pytest.importorskip("pypdfium2")
    origen = pdf_de_imagenes(tmp_path / "fotos.pdf", paginas=6)
    partes = partir.partir(origen, paginas_por_parte=3,
                           convertir={"formato": "comprimido", "max_mb": 0.4})
    assert len(partes) == 2
    assert all(p.stat().st_size <= 0.4 * 1048576 for p in partes)
    assert [paginas(p) for p in partes] == [3, 3]
    assert not list(Path(tmp_path).rglob("*.tmp.pdf"))


def test_convertir_no_admite_partir_por_peso(tmp_path):
    origen = pdf_de_texto(tmp_path / "libro.pdf", paginas=3)
    with pytest.raises(ValueError, match="número de páginas"):
        partir.partir(origen, max_mb=1, convertir={"formato": "comprimido"})


# ---------------------------------------------------------------------------
# OCR en «Partir PDF» (con un OCR falso: el de Windows no existe aquí)
# ---------------------------------------------------------------------------
RECT = (100, 500, 300, 540)  # rectángulo negro, en el espacio del PDF


class OCRFalso:
    """«Reconoce» la palabra HOLA donde está el rectángulo negro."""

    def __init__(self, dpi=150):
        self.dpi = dpi
        self.tamanos = []

    def __call__(self, img):
        self.tamanos.append(img.size)
        caja = img.convert("L").point(lambda v: 255 if v < 60 else 0).getbbox()
        if not caja:
            return []
        x0, y0, x1, y1 = caja
        return [[("HOLA", x0, y0, x1 - x0, y1 - y0)]]


def pdf_escaneado_girado(ruta):
    """Cuatro páginas sin texto, giradas 0, 90, 180 y 270 grados y recortadas."""
    from pypdf import PdfWriter
    from pypdf.generic import RectangleObject
    base = ruta.with_name("base.pdf")
    c = canvas.Canvas(str(base), pagesize=(612, 792))
    for _ in range(4):
        c.rect(RECT[0], RECT[1], RECT[2] - RECT[0], RECT[3] - RECT[1], fill=1)
        c.showPage()
    c.save()
    escritor = PdfWriter(clone_from=str(base))
    for k, pagina in enumerate(escritor.pages):
        pagina.rotate(90 * k)
        pagina.mediabox = RectangleObject([30, 40, 600, 780])
        pagina.cropbox = RectangleObject([50, 60, 580, 760])
    escritor.write(str(ruta))
    return ruta


def caja_del_texto(pagina):
    texto = pagina.get_textpage()
    cajas = [texto.get_charbox(i) for i in range(texto.count_chars())
             if texto.get_text_range(i, 1).strip()]
    return (min(c[0] for c in cajas), min(c[1] for c in cajas),
            max(c[2] for c in cajas), max(c[3] for c in cajas))


def test_ocr_tal_cual_pone_el_texto_en_su_sitio_aunque_la_pagina_este_girada(tmp_path):
    pdfium = pytest.importorskip("pypdfium2")
    from PIL import ImageChops
    origen = pdf_escaneado_girado(tmp_path / "escaneo.pdf")
    avance = []
    partes = partir.partir(origen, ocr=OCRFalso(),
                           progreso_ocr=lambda k, t, p: avance.append((k, t, p)))
    assert avance == [(1, 4, 1), (2, 4, 2), (3, 4, 3), (4, 4, 4)]
    assert not list(tmp_path.rglob("*.tmp.pdf"))
    antes, despues = pdfium.PdfDocument(str(origen)), pdfium.PdfDocument(str(partes[0]))
    for k in range(4):
        # la página se ve exactamente igual: el texto es invisible
        a = antes[k].render(scale=1).to_pil().convert("RGB")
        b = despues[k].render(scale=1).to_pil().convert("RGB")
        assert ImageChops.difference(a, b).getbbox() is None
        assert despues[k].get_textpage().get_text_range().strip() == "HOLA"
        x0, y0, x1, y1 = caja_del_texto(despues[k])
        margen = 3
        assert RECT[0] - margen <= x0 and x1 <= RECT[2] + margen, (k, x0, x1)
        assert RECT[1] - margen <= y0 and y1 <= RECT[3] + margen, (k, y0, y1)
        assert x1 - x0 > 100  # cubre la palabra, no un punto


def test_ocr_tal_cual_respeta_las_paginas_que_ya_traen_texto(tmp_path):
    pytest.importorskip("pypdfium2")
    origen = pdf_de_texto(tmp_path / "libro.pdf", paginas=3)
    ocr, avisos = OCRFalso(), []
    partes = partir.partir(origen, ocr=ocr, aviso=avisos.append)
    assert ocr.tamanos == [] and "ya traen texto" in avisos[0]
    assert "Página 2" in PdfReader(str(partes[0])).pages[1].extract_text()


def test_ocr_tal_cual_por_peso(tmp_path):
    pytest.importorskip("pypdfium2")
    origen = pdf_escaneado_girado(tmp_path / "escaneo.pdf")
    partes = partir.partir(origen, max_mb=5, ocr=OCRFalso())
    assert len(partes) == 1 and "HOLA" in PdfReader(str(partes[0])).pages[2].extract_text()


def test_la_calidad_cambia_la_resolucion_del_ocr(tmp_path):
    pytest.importorskip("pypdfium2")
    origen = pdf_escaneado_girado(tmp_path / "escaneo.pdf")
    rapido, maximo = OCRFalso(dpi=150), OCRFalso(dpi=300)
    partir.partir(origen, desde=1, hasta=1, ocr=rapido, destino=tmp_path / "a")
    partir.partir(origen, desde=1, hasta=1, ocr=maximo, destino=tmp_path / "b")
    # recorte de 530 × 700 pt
    for ocr, dpi in ((rapido, 150), (maximo, 300)):
        ancho, alto = ocr.tamanos[0]
        assert abs(ancho - 530 * dpi / 72) <= 2 and abs(alto - 700 * dpi / 72) <= 2


def test_ocr_al_convertir(tmp_path):
    pdfium = pytest.importorskip("pypdfium2")
    origen = pdf_escaneado_girado(tmp_path / "escaneo.pdf")
    ocr = OCRFalso(dpi=300)
    partes = partir.partir(origen, paginas_por_parte=2, ocr=ocr,
                           convertir={"formato": "comprimido", "max_mb": 1})
    assert len(partes) == 2 and len(ocr.tamanos) == 4
    pagina = pdfium.PdfDocument(str(partes[1]))[1]  # la girada 270°
    assert pagina.get_textpage().get_text_range().strip() == "HOLA"
    # el texto sigue sobre el rectángulo, ya en la imagen (sin giro, recortada)
    img = pagina.render(scale=1).to_pil().convert("L")
    alto = img.height
    negro = img.point(lambda v: 255 if v < 60 else 0).getbbox()
    x0, y0, x1, y1 = caja_del_texto(pagina)
    assert abs(x0 - negro[0]) < 6 and abs(x1 - negro[2]) < 6
    # en vertical, las mayúsculas ocupan algo menos que la caja: basta con que estén dentro
    assert negro[1] - 3 <= alto - y1 and alto - y0 <= negro[3] + 3
