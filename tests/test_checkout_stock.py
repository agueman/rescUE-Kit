"""Pruebas unitarias para CheckoutService, stock y Alerta Roja."""

import pytest

from app.exceptions import AlertaRojaActivaError, StockInsuficienteError


def test_checkout_valido_descuenta_stock(catalogo_service, checkout_service):
    """Confirma un pedido válido y verifica el descuento de stock."""
    stock_inicial = catalogo_service.listar()[0].stock
    total = checkout_service.procesar_pedido([{"producto_id": 1, "cantidad": 2}])
    assert total == 30.0
    assert catalogo_service.listar()[0].stock == stock_inicial - 2


def test_checkout_stock_insuficiente_lanza_error(catalogo_service, checkout_service):
    """Lanza StockInsuficienteError si se pide más stock del disponible."""
    stock_inicial = catalogo_service.listar()[0].stock
    with pytest.raises(StockInsuficienteError):
        checkout_service.procesar_pedido([{"producto_id": 1, "cantidad": stock_inicial + 10}])
    assert catalogo_service.listar()[0].stock == stock_inicial


def test_checkout_alerta_roja_lanza_error(alerta_service, checkout_service):
    """Bloquea el checkout cuando la Alerta Roja está activada."""
    alerta_service.activar()
    with pytest.raises(AlertaRojaActivaError):
        checkout_service.procesar_pedido([{"producto_id": 1, "cantidad": 1}])
