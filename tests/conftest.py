"""Fixtures reutilizables para la suite de pruebas con pytest."""

import os
import sqlite3
import uuid
from pathlib import Path

import pytest

from app import create_app
from app.models.database import DatabaseManager
from app.services.alerta_service import AlertaRojaService
from app.services.catalogo_service import CatalogoService
from app.services.checkout_service import CheckoutService


_ORDEN_BORRADO_TABLAS = (
    "miembros_hogar",
    "calculo_72h",
    "inventario_stock",
    "pedidos",
    "alertas_rojas",
    "admin_usuarios",
    "catalogo_kits",
    "hogares",
)
_CLAVES_SEMILLA = {
    "catalogo_kits": ("sku",),
    "inventario_stock": ("sku",),
    "admin_usuarios": ("usuario",),
}


def _capturar_estado_inicial(db_path):
    """Guarda el esquema y el estado mutable antes de crear la aplicación."""
    path = Path(db_path)
    if not path.exists():
        return {
            "existia": False,
            "tablas": set(),
            "claves_semilla": {},
            "stock": {},
            "alertas": {},
        }

    with sqlite3.connect(str(path)) as conexion:
        conexion.row_factory = sqlite3.Row
        tablas = {
            fila["name"]
            for fila in conexion.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table';"
            )
            if not fila["name"].startswith("sqlite_")
        }
        claves_semilla = {}
        for tabla, columnas in _CLAVES_SEMILLA.items():
            if tabla in tablas:
                columnas_sql = ", ".join(f'"{columna}"' for columna in columnas)
                claves_semilla[tabla] = {
                    tuple(fila)
                    for fila in conexion.execute(
                        f'SELECT {columnas_sql} FROM "{tabla}";'
                    )
                }

        stock = {}
        if "inventario_stock" in tablas:
            stock = {
                fila["sku"]: (
                    fila["stock_disponible"],
                    fila["stock_reservado_pc"],
                    fila["umbral_alerta"],
                )
                for fila in conexion.execute(
                    """
                    SELECT sku, stock_disponible, stock_reservado_pc, umbral_alerta
                    FROM inventario_stock;
                    """
                )
            }

        alertas = {}
        if "alertas_rojas" in tablas:
            alertas = {
                fila["id"]: (
                    fila["codigo_postal"],
                    fila["nivel"],
                    fila["activo"],
                    fila["triggered_by"],
                )
                for fila in conexion.execute(
                    """
                    SELECT id, codigo_postal, nivel, activo, triggered_by
                    FROM alertas_rojas;
                    """
                )
            }

    return {
        "existia": True,
        "tablas": tablas,
        "claves_semilla": claves_semilla,
        "stock": stock,
        "alertas": alertas,
    }


def _borrar_archivos_sqlite(db_path):
    """Elimina el archivo creado por los tests y sus posibles sidecars."""
    path = Path(db_path)
    candidates = (
        path,
        Path(f"{path}-journal"),
        Path(f"{path}-wal"),
        Path(f"{path}-shm"),
    )
    for candidate in candidates:
        if candidate.exists():
            candidate.unlink()


def _restaurar_estado_inicial(db_path, estado, ids_de_prueba):
    """Borra filas creadas, restaura campos modificados y revierte el esquema nuevo."""
    if not estado["existia"]:
        _borrar_archivos_sqlite(db_path)
        return

    path = Path(db_path)
    if not path.exists():
        return

    with sqlite3.connect(str(path)) as conexion:
        conexion.execute("PRAGMA foreign_keys = ON;")
        tablas_actuales = {
            fila[0]
            for fila in conexion.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table';"
            )
            if not fila[0].startswith("sqlite_")
        }

        if "pedidos" in tablas_actuales:
            conexion.executemany(
                "DELETE FROM pedidos WHERE id = ?;",
                [(pedido_id,) for pedido_id in ids_de_prueba["pedidos"]],
            )
        if "alertas_rojas" in tablas_actuales:
            conexion.executemany(
                "DELETE FROM alertas_rojas WHERE id = ?;",
                [(alerta_id,) for alerta_id in ids_de_prueba["alertas"]],
            )
        if "hogares" in tablas_actuales:
            conexion.executemany(
                "DELETE FROM hogares WHERE id = ?;",
                [(hogar_id,) for hogar_id in ids_de_prueba["hogares"]],
            )

        for tabla in ("inventario_stock", "catalogo_kits", "admin_usuarios"):
            if tabla not in tablas_actuales or tabla not in _CLAVES_SEMILLA:
                continue
            columnas = _CLAVES_SEMILLA[tabla]
            columna = columnas[0]
            existentes = estado["claves_semilla"].get(tabla, set())
            actuales = {
                tuple(fila)
                for fila in conexion.execute(f'SELECT "{columna}" FROM "{tabla}";')
            }
            nuevas = actuales - existentes
            conexion.executemany(
                f'DELETE FROM "{tabla}" WHERE "{columna}" = ?;',
                [(clave[0],) for clave in nuevas],
            )

        if "inventario_stock" in tablas_actuales:
            conexion.executemany(
                """
                UPDATE inventario_stock
                SET stock_disponible = ?, stock_reservado_pc = ?, umbral_alerta = ?
                WHERE sku = ?;
                """,
                [
                    (*valores, sku)
                    for sku, valores in estado["stock"].items()
                ],
            )
        if "alertas_rojas" in tablas_actuales:
            conexion.executemany(
                """
                UPDATE alertas_rojas
                SET codigo_postal = ?, nivel = ?, activo = ?, triggered_by = ?
                WHERE id = ?;
                """,
                [
                    (*valores, alerta_id)
                    for alerta_id, valores in estado["alertas"].items()
                ],
            )

        tablas_nuevas = tablas_actuales - estado["tablas"]
        for tabla in _ORDEN_BORRADO_TABLAS:
            if tabla in tablas_nuevas:
                conexion.execute(f'DROP TABLE "{tabla}";')

        conexion.commit()


@pytest.fixture
def ids_de_prueba():
    """IDs de hogares, pedidos y alertas creados durante el test actual."""
    return {"hogares": set(), "pedidos": set(), "alertas": set()}


@pytest.fixture
def app(monkeypatch, ids_de_prueba):
    """Crea Flask con la base configurada y revierte los cambios al terminar."""
    db_path = os.environ.get("DATABASE_PATH") or "resceu_kit.db"
    estado = _capturar_estado_inicial(db_path)

    registrar_hogar_original = DatabaseManager.registrar_hogar
    checkout_original = DatabaseManager.procesar_checkout_acid
    activar_alerta_original = DatabaseManager.activar_alerta_roja

    def registrar_hogar_tracked(manager, *args, **kwargs):
        hogar_id = registrar_hogar_original(manager, *args, **kwargs)
        if manager.db_path == db_path:
            ids_de_prueba["hogares"].add(hogar_id)
        return hogar_id

    def checkout_tracked(manager, items, codigo_postal="28001", *, hogar_id):
        total = checkout_original(
            manager,
            items,
            codigo_postal=codigo_postal,
            hogar_id=hogar_id,
        )
        if manager.db_path == db_path:
            with sqlite3.connect(manager.db_path) as conexion:
                ids_de_prueba["pedidos"].update(
                    fila[0]
                    for fila in conexion.execute(
                        "SELECT id FROM pedidos WHERE hogar_id = ?;",
                        (hogar_id,),
                    )
                )
        return total

    def activar_alerta_tracked(manager, codigo_postal="NACIONAL"):
        alerta_id = activar_alerta_original(manager, codigo_postal)
        if manager.db_path == db_path:
            ids_de_prueba["alertas"].add(alerta_id)
        return alerta_id

    monkeypatch.setattr(DatabaseManager, "registrar_hogar", registrar_hogar_tracked)
    monkeypatch.setattr(DatabaseManager, "procesar_checkout_acid", checkout_tracked)
    monkeypatch.setattr(DatabaseManager, "activar_alerta_roja", activar_alerta_tracked)

    flask_app = None
    try:
        flask_app = create_app(
            {"TESTING": True, "DATABASE_PATH": db_path}
        )
        yield flask_app
    finally:
        _restaurar_estado_inicial(db_path, estado, ids_de_prueba)


@pytest.fixture
def database(app):
    """Devuelve el gestor SQLite asociado a la aplicación del test."""
    return app.extensions["database_manager"]


@pytest.fixture
def client(app):
    """Devuelve un cliente HTTP de pruebas para Flask."""
    return app.test_client()


@pytest.fixture
def client_logueado(client, ids_de_prueba):
    """Devuelve un cliente HTTP con sesión de hogar iniciada."""
    hogar_id = f"test-{uuid.uuid4().hex}"
    ids_de_prueba["hogares"].add(hogar_id)
    with client.session_transaction() as sess:
        sess["hogar"] = {
            "id": hogar_id,
            "email": "test@ejemplo.es",
            "codigo_postal": "28001",
        }
    return client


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
