"""Servicio de gestión de Alerta Roja de Protección Civil."""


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

    def desactivar(self) -> None:
        """Desactiva la Alerta Roja restableciendo el flujo normal."""
        self._activa = False
