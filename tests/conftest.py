"""Fixtures reutilizables para la suite de pruebas con pytest."""

import pytest

from app import create_app
from app.services.alerta_service import AlertaRojaService
from app.services.catalogo_service import CatalogoService
from app.services.checkout_service import CheckoutService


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
