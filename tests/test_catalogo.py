"""Pruebas unitarias para CatalogoService."""

from app.models.producto import CATEGORIAS_CERTIFICADAS


def test_listar_catalogo_completo(catalogo_service):
    """Comprueba que el catálogo inicial contiene kits de las 4 categorías."""
    productos = catalogo_service.listar()
    assert len(productos) >= 4
    categorias = {p.categoria for p in productos}
    assert categorias.issubset(set(CATEGORIAS_CERTIFICADAS))


def test_filtrar_por_categoria(catalogo_service):
    """Comprueba el filtrado exacto por categoría."""
    categoria = "Kit Blackout Energético"
    filtrados = catalogo_service.listar(categoria=categoria)
    assert len(filtrados) == 1
    assert filtrados[0].categoria == categoria
