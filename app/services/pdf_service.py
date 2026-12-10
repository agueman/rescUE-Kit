"""Servicio de generación de la Ficha de Resiliencia Familiar en PDF (RF-05)."""

from io import BytesIO
from typing import Dict

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


class PdfResilienciaService:
    """Genera la guía de supervivencia familiar 72h en formato PDF."""

    @staticmethod
    def generar_ficha(pedido: Dict[str, object]) -> bytes:
        """Genera el documento PDF en memoria y devuelve sus bytes."""
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4

        y = height - 50
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(50, y, "rescEU-Kit — Ficha de Resiliencia Familiar 72h")

        y -= 25
        pdf.setFont("Helvetica", 10)
        pdf.drawString(50, y, f"Total del pedido confirmado: {pedido.get('total', 0):.2f} EUR")

        y -= 30
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, "1. Plan de Reunión Familiar")
        y -= 16
        pdf.setFont("Helvetica", 10)
        pdf.drawString(60, y, "- Punto de encuentro 1 (Domicilio): Salida principal del edificio.")
        y -= 14
        pdf.drawString(60, y, "- Punto de encuentro 2 (Exterior): Plaza o parque seguro más cercano.")

        y -= 25
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, "2. Frecuencias de Radio de Emergencia")
        y -= 16
        pdf.setFont("Helvetica", 10)
        pdf.drawString(60, y, "- RNE Radio Nacional / Emisoras autonómicas de Protección Civil (FM/AM).")

        y -= 25
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, "3. Rotación Semestral de Suministros")
        y -= 16
        pdf.setFont("Helvetica", 10)
        pdf.drawString(60, y, "- Revisar caducidad de agua potable y raciones cada 6 meses.")

        y -= 25
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, "4. Guía Rápida de Actuación")
        y -= 16
        pdf.setFont("Helvetica", 10)
        pdf.drawString(60, y, "- Corte de luz: usar linterna dinamo y desconectar electrodomésticos.")
        y -= 14
        pdf.drawString(60, y, "- Corte de agua: racionar a 3 L/persona/día y usar pastillas potabilizadoras.")
        y -= 14
        pdf.drawString(60, y, "- Confinamiento: cerrar ventanas, sellar rejillas y escuchar radio oficial.")

        pdf.showPage()
        pdf.save()
        return buffer.getvalue()
