"""Pruebas unitarias para el sistema de logging estructurado."""

from pathlib import Path

from app.services.alerta_service import AlertaRojaService


def test_logging_escribe_en_app_log():
    """Verifica que AlertaRojaService registra eventos en logs/app.log."""
    alerta = AlertaRojaService()
    alerta.activar()

    log_file = Path("logs/app.log")
    assert log_file.exists()

    contenido = log_file.read_text(encoding="utf-8")
    assert "WARNING" in contenido
    assert "Alerta Roja ACTIVADA" in contenido
