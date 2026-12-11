"""Entidad de dominio Producto y categorías certificadas de resiliencia."""

from dataclasses import dataclass

CATEGORIAS_CERTIFICADAS = (
    "Kit 72h Familiar",
    "Kit Médico/Trauma",
    "Kit Blackout Energético",
    "Mochila de Evacuación Rápida Go Bag",
)


@dataclass
class Producto:
    """Representa un kit de emergencia dentro del catálogo."""

    id: int
    nombre: str
    categoria: str
    precio: float
    stock: int
    descripcion: str = ""

    def hay_stock(self, cantidad: int) -> bool:
        """Indica si existe stock suficiente para la cantidad solicitada."""
        return cantidad > 0 and self.stock >= cantidad
