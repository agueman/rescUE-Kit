"""Pruebas de flujo completo: catálogo, checkout multi-categoría y expiración de sesión."""

import sqlite3
import uuid
from datetime import timedelta

from flask import Flask
from flask.sessions import SecureCookieSessionInterface
import pytest


def test_sesion_expira_en_5_minutos_y_se_borra_al_salir(app, client):
    """Verifica que la sesión dura 5 minutos y /logout borra los datos."""
    assert app.config["PERMANENT_SESSION_LIFETIME"] == timedelta(minutes=5)

    with client.session_transaction() as sess:
        sess["hogar"] = {"email": "test@ejemplo.es"}

    res = client.get("/logout", follow_redirects=True)
    assert res.status_code == 200
    with client.session_transaction() as sess:
        assert "hogar" not in sess


def test_carrito_y_checkout_requieren_login(client):
    """Verifica que las acciones del carrito sin sesión redirigen a /login."""
    res_carrito = client.get("/carrito")
    assert res_carrito.status_code == 302
    assert "/login" in res_carrito.headers["Location"]

    res_agregar = client.post(
        "/carrito/agregar",
        data={"adultos": "1", "dias": "1"},
    )
    assert res_agregar.status_code == 302
    assert "/login" in res_agregar.headers["Location"]

    res_agregar_sku = client.post(
        "/carrito/agregar-sku",
        data={"sku": "KIT-72H-ADULTO", "cantidad": "1"},
    )
    assert res_agregar_sku.status_code == 302
    assert "/login" in res_agregar_sku.headers["Location"]

    res_checkout = client.post("/checkout", data={"codigo_postal": "28001"})
    assert res_checkout.status_code == 302
    assert "/login" in res_checkout.headers["Location"]


def test_eliminar_producto_del_carrito(client_logueado):
    """Elimina el producto indicado sin modificar los demás productos."""
    with client_logueado.session_transaction() as sess:
        sess["carrito"] = [
            {
                "sku": "KIT-72H-ADULTO",
                "nombre": "Kit Adulto",
                "cantidad": 2,
                "precio": 9.95,
                "subtotal": 19.90,
            },
            {
                "sku": "KIT-MED-TRAUMA",
                "nombre": "Botiquín Trauma",
                "cantidad": 1,
                "precio": 64.50,
                "subtotal": 64.50,
            },
        ]

    response = client_logueado.post(
        "/carrito/eliminar-sku",
        data={"sku": "KIT-72H-ADULTO"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Kit Adulto" not in response.data
    assert b"Botiqu" in response.data
    with client_logueado.session_transaction() as sess:
        assert [item["sku"] for item in sess["carrito"]] == ["KIT-MED-TRAUMA"]


def test_checkout_guarda_el_id_del_hogar(client, database):
    """Comprueba que el pedido queda asociado al hogar autenticado."""
    db = database
    hogar_id = db.registrar_hogar(
        email=f"hogar_{uuid.uuid4().hex}@ejemplo.es",
        password="secreto",
        telefono="600000000",
        direccion="Calle Mayor 1",
        codigo_postal="28001",
    )

    with client.session_transaction() as sess:
        sess["hogar"] = {
            "id": hogar_id,
            "email": "hogar@ejemplo.es",
            "codigo_postal": "28001",
        }

    res_agregar = client.post(
        "/carrito/agregar-sku",
        data={"sku": "KIT-72H-ADULTO", "cantidad": "1"},
    )
    assert res_agregar.status_code == 302

    res_checkout = client.post("/checkout", data={"codigo_postal": "28001"})
    assert res_checkout.status_code == 200

    with sqlite3.connect(db.db_path) as conn:
        pedido = conn.execute(
            "SELECT hogar_id FROM pedidos WHERE hogar_id = ?;",
            (hogar_id,),
        ).fetchone()
    assert pedido is not None
    assert pedido[0] == hogar_id


@pytest.mark.parametrize(
    ("method", "path", "data"),
    [
        ("get", "/carrito", None),
        ("post", "/carrito/agregar", {"adultos": "1", "dias": "1"}),
        (
            "post",
            "/carrito/agregar-sku",
            {"sku": "KIT-72H-ADULTO", "cantidad": "1"},
        ),
        ("post", "/checkout", {"codigo_postal": "28001"}),
        ("get", "/checkout/pdf", None),
    ],
)
def test_cookie_firmada_con_clave_anterior_no_autentica(client, method, path, data):
    """Una cookie firmada con la clave fija anterior no concede acceso."""
    app_legacy = Flask("app_legacy")
    app_legacy.config["SECRET_KEY"] = "resceu-kit-dev-secret"
    serializer = SecureCookieSessionInterface().get_signing_serializer(app_legacy)
    cookie = serializer.dumps({"hogar": {"email": "intruso@ejemplo.es"}})
    client.set_cookie("session", cookie)

    response = getattr(client, method)(path, data=data)

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_catalogo_filtro_impide_agregar_otra_categoria(client_logueado):
    """Si hay una categoría seleccionada, rechaza añadir un SKU de otra categoría."""
    res = client_logueado.post(
        "/carrito/agregar-sku",
        data={
            "sku": "KIT-BLACKOUT",
            "cantidad": "1",
            "categoria_filtro": "Kit Médico/Trauma",
        },
    )
    assert res.status_code == 400
    assert b"no pertenece a la categor" in res.data


def test_checkout_un_producto_de_cada_categoria_en_mismo_pedido(
    client_logueado, database
):
    """Tramita un pedido con 1 producto de cada una de las 4 categorías a la vez."""
    skus = ["KIT-72H-ADULTO", "KIT-MED-TRAUMA", "KIT-BLACKOUT", "KIT-GOBAG-45L"]
    stock_antes = {sku: database.obtener_stock(sku) for sku in skus}

    for sku in skus:
        res_add = client_logueado.post(
            "/carrito/agregar-sku",
            data={"sku": sku, "cantidad": "1", "categoria_filtro": ""},
            follow_redirects=True,
        )
        assert res_add.status_code == 200

    res_checkout = client_logueado.post("/checkout", data={"codigo_postal": "08001"})
    assert res_checkout.status_code == 200
    assert b"Pedido Confirmado" in res_checkout.data
    assert b"SQLite" not in res_checkout.data
    assert b"Descargar Ficha de Resiliencia PDF" in res_checkout.data

    for sku in skus:
        assert database.obtener_stock(sku) == stock_antes[sku] - 1


@pytest.mark.parametrize(
    "categoria,sku",
    [
        ("Kit 72h Familiar", "KIT-72H-ADULTO"),
        ("Kit Médico/Trauma", "KIT-MED-TRAUMA"),
        ("Kit Blackout Energético", "KIT-BLACKOUT"),
        ("Mochila de Evacuación Rápida Go Bag", "KIT-GOBAG-45L"),
    ],
)
def test_checkout_por_cada_categoria_individual(
    client_logueado, database, categoria, sku
):
    """Tramita un pedido individual para cada una de las 4 categorías."""
    stock_antes = database.obtener_stock(sku)

    res_add = client_logueado.post(
        "/carrito/agregar-sku",
        data={"sku": sku, "cantidad": "1", "categoria_filtro": categoria},
        follow_redirects=True,
    )
    assert res_add.status_code == 200

    res_checkout = client_logueado.post("/checkout", data={"codigo_postal": "08001"})
    assert res_checkout.status_code == 200
    assert database.obtener_stock(sku) == stock_antes - 1


def test_checkout_falla_si_stock_cambia_antes_del_pago(client_logueado, database):
    """Si el stock baja en BD después de añadir al carrito, /checkout lanza error 400."""
    sku = "KIT-MED-TRAUMA"
    res_add = client_logueado.post(
        "/carrito/agregar-sku",
        data={"sku": sku, "cantidad": "2", "categoria_filtro": ""},
        follow_redirects=True,
    )
    assert res_add.status_code == 200

    database.establecer_stock(sku, 1)

    res_checkout = client_logueado.post("/checkout", data={"codigo_postal": "08001"})
    assert res_checkout.status_code == 400
    assert b"Stock insuficiente" in res_checkout.data
