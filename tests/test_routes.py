"""Pruebas de integración para las rutas principales de Flask."""

import uuid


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


def test_ruta_catalogo_ok(client):
    """Verifica que la ruta /catalogo responde 200 y muestra los kits."""
    response = client.get("/catalogo")
    assert response.status_code == 200
    assert b"Cat\xc3\xa1logo Segmentado de Kits" in response.data


def test_agregar_al_carrito_con_stock_redirige(client_logueado):
    """Verifica que añadir al carrito con stock suficiente redirige a /carrito."""
    response = client_logueado.post(
        "/carrito/agregar",
        data={"adultos": "2", "ninos": "1", "ancianos": "0", "dias": "3"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Carrito de Compra" in response.data
    assert b"Kit Adulto" in response.data


def test_agregar_al_carrito_sin_stock_muestra_error(client_logueado):
    """Verifica que si falta stock muestra el mensaje de error con el kit."""
    response = client_logueado.post(
        "/carrito/agregar",
        data={"adultos": "50", "ninos": "0", "ancianos": "0", "dias": "3"},
    )
    assert response.status_code == 400
    assert b"No hay stock disponible para" in response.data
    assert b"Kit Adulto" in response.data


def test_admin_requiere_login(client):
    """Verifica que /admin/alerta-roja redirige a login si no hay sesión."""
    response = client.get("/admin/alerta-roja")
    assert response.status_code == 302
    assert "/admin/login" in response.headers["Location"]


def test_alerta_roja_por_codigo_postal(client_logueado):
    """Verifica que la Alerta Roja bloquea el CP afectado y permite otros."""
    codigo_postal_prueba = f"TEST-{uuid.uuid4().hex}"
    client_logueado.post("/admin/login", data={"password": "ERCC-2026"})
    client_logueado.post(
        "/admin/alerta-roja",
        data={"accion": "activar", "codigo_postal": codigo_postal_prueba},
    )
    res_bloqueado = client_logueado.post(
        "/carrito/agregar",
        data={"adultos": "1", "dias": "3", "codigo_postal": codigo_postal_prueba},
    )
    assert res_bloqueado.status_code == 423

    res_libre = client_logueado.post(
        "/carrito/agregar",
        data={"adultos": "1", "dias": "3", "codigo_postal": "08001"},
        follow_redirects=True,
    )
    assert res_libre.status_code == 200

    client_logueado.post(
        "/admin/alerta-roja",
        data={"accion": "desactivar", "codigo_postal": codigo_postal_prueba},
    )


def test_admin_login_clave_incorrecta(client):
    """Verifica que /admin/login devuelve 401 con clave incorrecta."""
    res_root = client.get("/admin")
    assert res_root.status_code == 302
    assert "/admin/login" in res_root.headers["Location"]

    res_bad = client.post("/admin/login", data={"password": "mal"})
    assert res_bad.status_code == 401


def test_registro_y_login_hogar_web(client):
    """Verifica el registro con subcampos de dirección y el login de usuario."""
    res_obs_mal = client.post(
        "/registro",
        data={
            "email": "obs@ejemplo.es",
            "password": "123",
            "telefono": "600000000",
            "calle": "Mayor",
            "numero": "1",
            "ciudad": "Madrid",
            "provincia": "Madrid",
            "codigo_postal": "28001",
            "observaciones": "Timbre roto @#$",
        },
    )
    assert res_obs_mal.status_code == 400

    email_unico = f"webhogar_{uuid.uuid4().hex[:8]}@ejemplo.es"
    res_ok = client.post(
        "/registro",
        data={
            "email": email_unico,
            "password": "123",
            "telefono": "600000000",
            "calle": "Mayor",
            "numero": "1",
            "ciudad": "Madrid",
            "provincia": "Madrid",
            "codigo_postal": "28001",
            "observaciones": "Dejar en porteria 2B",
            "adultos": "2",
            "ninos": "1",
            "ancianos": "0",
        },
        follow_redirects=True,
    )
    assert res_ok.status_code == 200

    res_login_mal = client.post(
        "/login",
        data={"email": email_unico, "password": "mal"},
    )
    assert res_login_mal.status_code == 401

    res_login_ok = client.post(
        "/login",
        data={"email": email_unico, "password": "123"},
        follow_redirects=True,
    )
    assert res_login_ok.status_code == 200
