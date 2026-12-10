"""Pruebas unitarias y de integración para la Ficha de Resiliencia PDF (RF-05)."""

from app.services.pdf_service import PdfResilienciaService


def test_generar_ficha_pdf_bytes_validos():
    """Verifica que PdfResilienciaService genera un documento PDF válido."""
    pdf_bytes = PdfResilienciaService.generar_ficha({"total": 84.60, "items": []})
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 500


def test_descarga_pdf_tras_checkout(client_logueado):
    """Verifica que /checkout/pdf devuelve un archivo PDF descargable."""
    response = client_logueado.get("/checkout/pdf")
    assert response.status_code == 200
    assert response.mimetype == "application/pdf"
    assert response.data.startswith(b"%PDF-")
