"""Servicio de gestión de Alerta Roja de Protección Civil."""

from app.logger import get_logger

_logger = get_logger("resceu_kit.alerta")


class AlertaRojaService:
    """Controla el estado de congelación de stock por Alerta Roja."""

    def __init__(self, activa: bool = False) -> None:
        """Inicializa el servicio con el estado de alerta."""
        self._activa = activa

    def esta_activa(self) -> bool:
        """Indica si la Alerta Roja está activada."""
        return self._activa

    def activar(self) -> None:
        """Activa la Alerta Roja congelando compras individuales."""
        self._activa = True
        _logger.warning("Alerta Roja ACTIVADA por Protección Civil: stock congelado.")

    def desactivar(self) -> None:
        """Desactiva la Alerta Roja restableciendo el flujo normal."""
        self._activa = False
        _logger.info("Alerta Roja DESACTIVADA: flujo normal restablecido.")
