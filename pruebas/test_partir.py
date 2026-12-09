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
