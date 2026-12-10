"""Fixtures reutilizables para la suite de pruebas con pytest."""

import pytest

import app.routes as routes_module
from app import create_app
from app.services.alerta_service import AlertaRojaService
from app.services.catalogo_service import CatalogoService
from app.services.checkout_service import CheckoutService


@pytest.fixture(scope="session", autouse=True)
def restaurar_bd_al_finalizar():
    """Restaura el stock inicial de la BD local al terminar toda la suite de tests."""
    yield
    routes_module._db.restaurar_stock_inicial()


@pytest.fixture
def app():
    """Crea una instancia de la aplicación Flask en modo testing."""
    flask_app = create_app()
    flask_app.config.update({"TESTING": True})
    return flask_app


@pytest.fixture
def client(app):
    """Devuelve un cliente HTTP de pruebas para Flask."""
    return app.test_client()


@pytest.fixture
def catalogo_service():
    """Devuelve un CatalogoService limpio para cada test."""
    return CatalogoService()


@pytest.fixture
def alerta_service():
    """Devuelve un AlertaRojaService desactivado por defecto."""
    return AlertaRojaService(activa=False)


@pytest.fixture
def checkout_service(catalogo_service, alerta_service):
    """Devuelve un CheckoutService con catálogo y alerta limpios."""
    return CheckoutService(catalogo_service, alerta_service)
