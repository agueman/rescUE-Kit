"""Pruebas de integración para SQLite, SKUs por perfil y transacciones ACID."""

import uuid

import pytest

from app.exceptions import AlertaRojaActivaError, StockInsuficienteError


def test_sqlite_catalogo_contiene_skus_por_perfil(database):
    """Verifica que la base indicada contiene los tres SKUs por perfil."""
    skus = {kit["sku"] for kit in database.listar_kits()}
    assert {
        "KIT-72H-ADULTO",
        "KIT-72H-NINO",
        "KIT-72H-ANCIANO",
    }.issubset(skus)


def test_sqlite_checkout_acid_descuenta_stock(database):
    """Verifica que una compra válida descuenta el stock de cada perfil."""
    db = database
    stocks_antes = {
        sku: db.obtener_stock(sku)
        for sku in ("KIT-72H-ADULTO", "KIT-72H-NINO")
    }
    assert all(stock is not None for stock in stocks_antes.values())
    precios = {
        kit["sku"]: float(kit["precio"])
        for kit in db.listar_kits()
        if kit["sku"] in stocks_antes
    }
    hogar_id = f"test-{uuid.uuid4().hex}"
    total = db.procesar_checkout_acid(
        [
            {"sku": "KIT-72H-ADULTO", "cantidad": 2},
            {"sku": "KIT-72H-NINO", "cantidad": 1},
        ],
        hogar_id=hogar_id,
    )
    assert total == round(precios["KIT-72H-ADULTO"] * 2 + precios["KIT-72H-NINO"], 2)
    assert db.obtener_stock("KIT-72H-ADULTO") == stocks_antes["KIT-72H-ADULTO"] - 2
    assert db.obtener_stock("KIT-72H-NINO") == stocks_antes["KIT-72H-NINO"] - 1


def test_sqlite_checkout_rollback_stock_insuficiente(database):
    """Verifica que si falla un SKU por stock, se hace rollback de todo el pedido."""
    db = database
    sku_adulto = "KIT-72H-ADULTO"
    sku_nino = "KIT-72H-NINO"
    stock_adulto = db.obtener_stock(sku_adulto)
    stock_nino = db.obtener_stock(sku_nino)
    assert stock_adulto is not None
    assert stock_nino is not None
    if stock_adulto == 0:
        db.establecer_stock(sku_adulto, 1)
        stock_adulto = 1

    with pytest.raises(StockInsuficienteError):
        db.procesar_checkout_acid(
            [
                {"sku": sku_adulto, "cantidad": 1},
                {"sku": sku_nino, "cantidad": stock_nino + 1},
            ],
            hogar_id=f"test-{uuid.uuid4().hex}",
        )
    assert db.obtener_stock(sku_adulto) == stock_adulto
    assert db.obtener_stock(sku_nino) == stock_nino


def test_sqlite_checkout_bloqueado_alerta_roja(database):
    """Verifica que la Alerta Roja en BD bloquea el checkout para ese código postal."""
    db = database
    codigo_postal = f"TEST-{uuid.uuid4().hex}"
    db.activar_alerta_roja(codigo_postal=codigo_postal)
    with pytest.raises(AlertaRojaActivaError):
        db.procesar_checkout_acid(
            [{"sku": "KIT-72H-ADULTO", "cantidad": 1}],
            codigo_postal=codigo_postal,
            hogar_id=f"test-{uuid.uuid4().hex}",
        )
