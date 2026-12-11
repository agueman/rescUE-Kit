"""Jerarquía de excepciones de dominio para rescEU-Kit."""


class RescEUError(Exception):
    """Excepción base del dominio rescEU-Kit."""


class StockInsuficienteError(RescEUError):
    """Se lanza cuando no hay stock suficiente para completar un pedido."""


class AlertaRojaActivaError(RescEUError):
    """Se lanza cuando la Alerta Roja bloquea compras individuales."""
