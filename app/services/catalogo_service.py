"""Servicio de negocio para la consulta y filtrado del catálogo."""

from typing import List, Optional

from app.models.producto import CATEGORIAS_CERTIFICADAS, Producto


class CatalogoService:
    """Gestiona el catálogo segmentado en las 4 categorías certificadas."""

    def __init__(self, productos: Optional[List[Producto]] = None) -> None:
        """Inicializa el catálogo con una lista opcional de productos."""
        self._productos: List[Producto] = productos or self._productos_por_defecto()

    @staticmethod
    def _productos_por_defecto() -> List[Producto]:
        """Devuelve un conjunto inicial de kits para las 4 categorías."""
        return [
            Producto(
                id=1,
                nombre="Kit 72h Configurable (según personas y días)",
                categoria=CATEGORIAS_CERTIFICADAS[0],
                precio=15.00,
                stock=50,
                descripcion="Kit dinámico calculado según número de personas y días.",
            ),
            Producto(
                id=2,
                nombre="Botiquín Trauma Avanzado",
                categoria=CATEGORIAS_CERTIFICADAS[1],
                precio=64.50,
                stock=10,
                descripcion="Torniquete, vendajes hemostáticos y gasas.",
            ),
            Producto(
                id=3,
                nombre="Kit Blackout Solar + Radio",
                categoria=CATEGORIAS_CERTIFICADAS[2],
                precio=119.00,
                stock=8,
                descripcion="Powerbank solar, linterna dinamo y radio FM/AM.",
            ),
            Producto(
                id=4,
                nombre="Mochila Go Bag Evacuación 30L",
                categoria=CATEGORIAS_CERTIFICADAS[3],
                precio=95.00,
                stock=12,
                descripcion="Mochila impermeable equipada para salida rápida.",
            ),
        ]

    def listar(self, categoria: Optional[str] = None) -> List[Producto]:
        """Lista todos los productos o filtra por categoría exacta."""
        if not categoria:
            return list(self._productos)
        return [p for p in self._productos if p.categoria == categoria]
