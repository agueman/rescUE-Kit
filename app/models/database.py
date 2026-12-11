"""Gestor de base de datos SQLite con soporte transaccional ACID."""

import sqlite3
import uuid
from typing import Dict, List, Optional

from werkzeug.security import check_password_hash, generate_password_hash

from app.exceptions import AlertaRojaActivaError, StockInsuficienteError
from app.services.cifrado_service import CifradoService


class DatabaseManager:
    """Administra el esquema SQLite y las operaciones ACID de rescEU-Kit."""

    def __init__(self, db_path: str = "resceu_kit.db") -> None:
        """Inicializa la conexión y crea las tablas si no existen."""
        self.db_path = db_path
        self._cifrado = CifradoService()
        self._inicializar_esquema()
        self._sembrar_datos_iniciales()

    def _conectar(self) -> sqlite3.Connection:
        """Devuelve una conexión SQLite con claves foráneas activadas."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _inicializar_esquema(self) -> None:
        """Crea las tablas del modelo de datos en SQLite."""
        with self._conectar() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS hogares (
                    id TEXT PRIMARY KEY,
                    email TEXT UNIQUE,
                    password_hash TEXT,
                    telefono TEXT,
                    direccion_cifrada TEXT,
                    codigo_postal TEXT NOT NULL,
                    region_nuts3 TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS miembros_hogar (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hogar_id TEXT NOT NULL,
                    grupo_edad TEXT NOT NULL CHECK (grupo_edad IN ('ADULTO', 'NINO', 'ANCIANO')),
                    condiciones_especiales TEXT DEFAULT '',
                    FOREIGN KEY (hogar_id) REFERENCES hogares(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS calculo_72h (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hogar_id TEXT NOT NULL,
                    litros_agua_72h REAL NOT NULL,
                    kcal_totales_72h INTEGER NOT NULL,
                    botiquines_sugeridos INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (hogar_id) REFERENCES hogares(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS catalogo_kits (
                    sku TEXT PRIMARY KEY,
                    nombre TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    precio REAL NOT NULL,
                    peso_kg REAL NOT NULL DEFAULT 1.0
                );

                CREATE TABLE IF NOT EXISTS inventario_stock (
                    sku TEXT PRIMARY KEY,
                    stock_disponible INTEGER NOT NULL CHECK (stock_disponible >= 0),
                    stock_reservado_pc INTEGER NOT NULL DEFAULT 0,
                    umbral_alerta INTEGER NOT NULL DEFAULT 5,
                    FOREIGN KEY (sku) REFERENCES catalogo_kits(sku) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS pedidos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hogar_id TEXT,
                    estado TEXT NOT NULL,
                    total_eur REAL NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS alertas_rojas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo_postal TEXT NOT NULL,
                    nivel TEXT NOT NULL DEFAULT 'NUTS3',
                    activo INTEGER NOT NULL DEFAULT 0,
                    triggered_by TEXT DEFAULT 'ERCC'
                );

                CREATE TABLE IF NOT EXISTS admin_usuarios (
                    usuario TEXT PRIMARY KEY,
                    password_hash TEXT NOT NULL
                );
                """
            )

    def _sembrar_datos_iniciales(self) -> None:
        """Inserta los 3 SKUs por perfil y kits complementarios si está vacío."""
        kits = [
            ("KIT-72H-ADULTO", "Kit Adulto (1 día · 2000 kcal)", "Kit 72h Familiar", 9.95, 1.5),
            ("KIT-72H-NINO", "Kit Niño (1 día · 1600 kcal)", "Kit 72h Familiar", 8.30, 1.2),
            ("KIT-72H-ANCIANO", "Kit Anciano (1 día · 1800 kcal)", "Kit 72h Familiar", 9.30, 1.3),
            ("KIT-MED-TRAUMA", "Botiquín Trauma Avanzado", "Kit Médico/Trauma", 64.50, 1.8),
            ("KIT-BLACKOUT", "Kit Blackout Solar + Radio", "Kit Blackout Energético", 119.00, 2.5),
            ("KIT-GOBAG-45L", "Mochila Go Bag Evacuación 45L", "Mochila de Evacuación Rápida Go Bag", 95.00, 3.2),
        ]
        stock_inicial = [
            ("KIT-72H-ADULTO", 30, 0, 5),
            ("KIT-72H-NINO", 20, 0, 5),
            ("KIT-72H-ANCIANO", 20, 0, 5),
            ("KIT-MED-TRAUMA", 10, 0, 3),
            ("KIT-BLACKOUT", 8, 0, 3),
            ("KIT-GOBAG-45L", 12, 0, 4),
        ]
        with self._conectar() as conn:
            count = conn.execute("SELECT COUNT(*) FROM catalogo_kits;").fetchone()[0]
            if count == 0:
                conn.executemany(
                    "INSERT INTO catalogo_kits (sku, nombre, categoria, precio, peso_kg) VALUES (?, ?, ?, ?, ?);",
                    kits,
                )
                conn.executemany(
                    "INSERT INTO inventario_stock (sku, stock_disponible, stock_reservado_pc, umbral_alerta) VALUES (?, ?, ?, ?);",
                    stock_inicial,
                )

            admin_count = conn.execute("SELECT COUNT(*) FROM admin_usuarios;").fetchone()[0]
            if admin_count == 0:
                conn.execute(
                    "INSERT INTO admin_usuarios (usuario, password_hash) VALUES (?, ?);",
                    ("ercc", generate_password_hash("ERCC-2026")),
                )

    def listar_kits(self, categoria: Optional[str] = None) -> List[Dict[str, object]]:
        """Lista los kits del catálogo junto con su stock disponible en SQLite."""
        query = """
            SELECT c.sku, c.nombre, c.categoria, c.precio, c.peso_kg, i.stock_disponible AS stock
            FROM catalogo_kits c
            JOIN inventario_stock i ON c.sku = i.sku
        """
        params: tuple = ()
        if categoria:
            query += " WHERE c.categoria = ?"
            params = (categoria,)
        query += " ORDER BY c.categoria, c.nombre;"

        with self._conectar() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(row) for row in rows]

    def registrar_hogar(
        self,
        email: str,
        password: str,
        telefono: str,
        direccion: str,
        codigo_postal: str,
        adultos: int = 1,
        ninos: int = 0,
        ancianos: int = 0,
    ) -> str:
        """Registra un hogar con contraseña hash y datos personales cifrados (RGPD)."""
        hogar_id = str(uuid.uuid4())
        with self._conectar() as conn:
            conn.execute(
                """
                INSERT INTO hogares (id, email, password_hash, telefono, direccion_cifrada, codigo_postal)
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (
                    hogar_id,
                    email.strip().lower(),
                    generate_password_hash(password),
                    self._cifrado.cifrar(telefono),
                    self._cifrado.cifrar(direccion),
                    codigo_postal.strip(),
                ),
            )
            miembros = (
                [(hogar_id, "ADULTO")] * max(0, adultos)
                + [(hogar_id, "NINO")] * max(0, ninos)
                + [(hogar_id, "ANCIANO")] * max(0, ancianos)
            )
            if miembros:
                conn.executemany(
                    "INSERT INTO miembros_hogar (hogar_id, grupo_edad) VALUES (?, ?);",
                    miembros,
                )
        return hogar_id

    def autenticar_hogar(self, email: str, password: str) -> Optional[Dict[str, object]]:
        """Autentica un hogar y devuelve su perfil descifrado y composición familiar."""
        with self._conectar() as conn:
            row = conn.execute(
                "SELECT * FROM hogares WHERE email = ?;",
                (email.strip().lower(),),
            ).fetchone()
            if not row or not row["password_hash"]:
                return None
            if not check_password_hash(str(row["password_hash"]), password):
                return None

            miembros = conn.execute(
                "SELECT grupo_edad, COUNT(*) AS total FROM miembros_hogar WHERE hogar_id = ? GROUP BY grupo_edad;",
                (row["id"],),
            ).fetchall()
            conteo = {m["grupo_edad"]: int(m["total"]) for m in miembros}

            return {
                "id": row["id"],
                "email": row["email"],
                "codigo_postal": row["codigo_postal"],
                "telefono": self._cifrado.descifrar(row["telefono"]) if row["telefono"] else "",
                "direccion": self._cifrado.descifrar(row["direccion_cifrada"]) if row["direccion_cifrada"] else "",
                "adultos": conteo.get("ADULTO", 0),
                "ninos": conteo.get("NINO", 0),
                "ancianos": conteo.get("ANCIANO", 0),
            }

    def verificar_admin(self, password: str, usuario: str = "ercc") -> bool:
        """Verifica la clave de Protección Civil contra el hash en SQLite."""
        with self._conectar() as conn:
            row = conn.execute(
                "SELECT password_hash FROM admin_usuarios WHERE usuario = ?;",
                (usuario,),
            ).fetchone()
            if not row:
                return False
            return check_password_hash(str(row["password_hash"]), password)

    def obtener_stock(self, sku: str) -> Optional[int]:
        """Devuelve el stock disponible de un SKU."""
        with self._conectar() as conn:
            row = conn.execute(
                "SELECT stock_disponible FROM inventario_stock WHERE sku = ?;",
                (sku,),
            ).fetchone()
            return int(row["stock_disponible"]) if row else None

    def establecer_stock(self, sku: str, cantidad: int) -> None:
        """Actualiza manualmente el stock disponible de un SKU."""
        with self._conectar() as conn:
            conn.execute(
                "UPDATE inventario_stock SET stock_disponible = ? WHERE sku = ?;",
                (max(0, int(cantidad)), sku),
            )

    def restaurar_stock_inicial(self) -> None:
        """Restaura las cantidades iniciales de stock en inventario_stock."""
        cantidades = [
            (30, "KIT-72H-ADULTO"),
            (20, "KIT-72H-NINO"),
            (20, "KIT-72H-ANCIANO"),
            (10, "KIT-MED-TRAUMA"),
            (8, "KIT-BLACKOUT"),
            (12, "KIT-GOBAG-45L"),
        ]
        with self._conectar() as conn:
            conn.executemany(
                "UPDATE inventario_stock SET stock_disponible = ? WHERE sku = ?;",
                cantidades,
            )

    def activar_alerta_roja(self, codigo_postal: str = "NACIONAL") -> int:
        """Activa una alerta roja y devuelve el ID de la fila creada."""
        cp = (codigo_postal or "NACIONAL").strip().upper()
        with self._conectar() as conn:
            cursor = conn.execute(
                "INSERT INTO alertas_rojas (codigo_postal, activo) VALUES (?, 1);",
                (cp,),
            )
            return int(cursor.lastrowid)

    def desactivar_alerta_roja(self, codigo_postal: Optional[str] = None) -> None:
        """Desactiva la alerta roja de un código postal o todas si no se indica."""
        with self._conectar() as conn:
            if codigo_postal:
                conn.execute(
                    "UPDATE alertas_rojas SET activo = 0 WHERE codigo_postal = ?;",
                    (codigo_postal.strip().upper(),),
                )
            else:
                conn.execute("UPDATE alertas_rojas SET activo = 0;")

    def esta_alerta_activa(self, codigo_postal: str = "NACIONAL") -> bool:
        """Indica si hay alerta roja activa para el código postal o a nivel nacional."""
        cp = (codigo_postal or "NACIONAL").strip().upper()
        with self._conectar() as conn:
            row = conn.execute(
                "SELECT 1 FROM alertas_rojas WHERE activo = 1 AND codigo_postal IN (?, 'NACIONAL') LIMIT 1;",
                (cp,),
            ).fetchone()
            return row is not None

    def listar_alertas_activas(self) -> List[str]:
        """Devuelve la lista de códigos postales con alerta roja activa."""
        with self._conectar() as conn:
            rows = conn.execute(
                "SELECT DISTINCT codigo_postal FROM alertas_rojas WHERE activo = 1 ORDER BY codigo_postal;"
            ).fetchall()
            return [str(r["codigo_postal"]) for r in rows]

    def procesar_checkout_acid(
        self,
        items: List[Dict[str, object]],
        codigo_postal: str = "28001",
        *,
        hogar_id: str,
    ) -> float:
        """Ejecuta el descuento de stock y registro de pedido de forma atómica (ACID)."""
        conn = self._conectar()
        try:
            conn.execute("BEGIN IMMEDIATE;")
            cp = (codigo_postal or "NACIONAL").strip().upper()

            alerta = conn.execute(
                "SELECT 1 FROM alertas_rojas WHERE activo = 1 AND codigo_postal IN (?, 'NACIONAL') LIMIT 1;",
                (cp,),
            ).fetchone()
            if alerta:
                raise AlertaRojaActivaError("Compra bloqueada por Alerta Roja activa.")

            total = 0.0
            for item in items:
                sku = str(item["sku"])
                cantidad = int(item["cantidad"])
                row = conn.execute(
                    """
                    SELECT c.precio, i.stock_disponible
                    FROM catalogo_kits c
                    JOIN inventario_stock i ON c.sku = i.sku
                    WHERE c.sku = ?;
                    """,
                    (sku,),
                ).fetchone()

                if row is None or cantidad <= 0 or row["stock_disponible"] < cantidad:
                    raise StockInsuficienteError(f"Stock insuficiente para {sku}.")

                conn.execute(
                    """
                    UPDATE inventario_stock
                    SET stock_disponible = stock_disponible - ?
                    WHERE sku = ? AND stock_disponible >= ?;
                    """,
                    (cantidad, sku, cantidad),
                )
                total += float(row["precio"]) * cantidad

            total_eur = round(total, 2)
            conn.execute(
                "INSERT INTO pedidos (hogar_id, estado, total_eur) VALUES (?, 'PAGADO', ?);",
                (hogar_id, total_eur),
            )
            conn.commit()
            return total_eur
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
