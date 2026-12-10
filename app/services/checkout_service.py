"""Servicio de negocio para validación de carrito y checkout."""

from typing import Dict, List

from app.exceptions import AlertaRojaActivaError, StockInsuficienteError
from app.logger import get_logger
from app.services.alerta_service import AlertaRojaService
from app.services.catalogo_service import CatalogoService

_logger = get_logger("resceu_kit.checkout")


class CheckoutService:
    """Gestiona la validación de stock y confirmación de pedidos."""

    def __init__(
        self,
        catalogo: CatalogoService,
        alerta_service: AlertaRojaService,
    ) -> None:
        """Inicializa el servicio de checkout con sus dependencias."""
        self._catalogo = catalogo
        self._alerta = alerta_service

    def procesar_pedido(self, items: List[Dict[str, int]]) -> float:
        """Valida Alerta Roja, comprueba stock y descuenta inventario.

        Args:
            items: Lista de diccionarios con 'producto_id' y 'cantidad'.

        Returns:
            Importe total del pedido confirmado.
        """
        if self._alerta.esta_activa():
            _logger.warning("Checkout bloqueado: Alerta Roja activa.")
            raise AlertaRojaActivaError(
                "Compra bloqueada: Alerta Roja de Protección Civil activa."
            )

        productos_por_id = {p.id: p for p in self._catalogo.listar()}
        total = 0.0

        for item in items:
            producto = productos_por_id.get(item["producto_id"])
            cantidad = item["cantidad"]
            if producto is None or not producto.hay_stock(cantidad):
                _logger.warning(
                    "Stock insuficiente para producto_id=%s (solicitado=%s).",
                    item["producto_id"],
                    cantidad,
                )
                raise StockInsuficienteError(
                    f"Stock insuficiente para el producto {item['producto_id']}."
                )
            total += producto.precio * cantidad

        for item in items:
            producto = productos_por_id[item["producto_id"]]
            producto.stock -= item["cantidad"]

        total_redondeado = round(total, 2)
        _logger.info("Pedido confirmado correctamente. Total=%.2f EUR.", total_redondeado)
        return total_redondeado
