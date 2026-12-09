"""Pruebas de integración para las rutas principales de Flask."""


def test_ruta_index_ok(client):
    """Verifica que la página principal carga con estado 200."""
    response = client.get("/")
    assert response.status_code == 200
    assert b"Calculadora de Necesidades 72h" in response.data


def test_api_calculadora_ok(client):
    """Verifica el endpoint JSON de la calculadora 72h."""
    response = client.post(
        "/api/calculadora",
        json={"adultos": 2, "ninos": 0, "ancianos": 0, "dias": 3},
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["litros_agua"] == 18.0
    assert data["total_kcal"] == 12000
