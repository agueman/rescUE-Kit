"""Rutas principales de la capa de presentación (Flask Blueprint)."""

import re
from io import BytesIO

from flask import (
    Blueprint,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)

from app.exceptions import AlertaRojaActivaError, StockInsuficienteError
from app.models.database import DatabaseManager
from app.models.producto import CATEGORIAS_CERTIFICADAS
from app.services.calculadora_service import Calculadora72hService
from app.services.pdf_service import PdfResilienciaService

main_bp = Blueprint("main", __name__)


def _get_db() -> DatabaseManager:
    """Devuelve el gestor de base de datos asociado a la aplicación actual."""
    return current_app.extensions["database_manager"]


@main_bp.route("/", methods=["GET"])
def index():
    """Renderiza la vista principal con la Calculadora 72h."""
    return render_template("calculadora.html", hogar=session.get("hogar"))


@main_bp.route("/registro", methods=["GET", "POST"])
def registro():
    """Registra un hogar con datos cifrados (RGPD) y composición familiar."""
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        telefono = request.form.get("telefono", "")
        codigo_postal = request.form.get("codigo_postal", "28001")
        observaciones = request.form.get("observaciones", "").strip()

        if len(observaciones) > 255 or (
            observaciones and not re.fullmatch(r"[A-Za-z0-9áéíóúÁÉÍÓÚñÑüÜ ]+", observaciones)
        ):
            return (
                render_template(
                    "registro.html",
                    error="Observaciones: máximo 255 caracteres, solo letras y números.",
                ),
                400,
            )

        partes_dir = [
            f"{request.form.get('calle', '').strip()} {request.form.get('numero', '').strip()}".strip(),
            f"Portal {request.form.get('portal', '').strip()}" if request.form.get("portal", "").strip() else "",
            f"Esc. {request.form.get('escalera', '').strip()}" if request.form.get("escalera", "").strip() else "",
            f"Piso {request.form.get('piso', '').strip()}" if request.form.get("piso", "").strip() else "",
            f"Letra {request.form.get('letra', '').strip()}" if request.form.get("letra", "").strip() else "",
            request.form.get("ciudad", "").strip(),
            request.form.get("provincia", "").strip(),
            f"Obs: {observaciones}" if observaciones else "",
        ]
        direccion = ", ".join(p for p in partes_dir if p)

        adultos = int(request.form.get("adultos", 1) or 1)
        ninos = int(request.form.get("ninos", 0) or 0)
        ancianos = int(request.form.get("ancianos", 0) or 0)

        try:
            _get_db().registrar_hogar(
                email=email,
                password=password,
                telefono=telefono,
                direccion=direccion,
                codigo_postal=codigo_postal,
                adultos=adultos,
                ninos=ninos,
                ancianos=ancianos,
            )
        except Exception:
            return render_template("registro.html", error="Ese correo ya está registrado."), 400

        session["hogar"] = _get_db().autenticar_hogar(email, password)
        return redirect(url_for("main.index"))
    return render_template("registro.html")


@main_bp.route("/login", methods=["GET", "POST"])
def login():
    """Inicia sesión de un hogar y carga su composición familiar."""
    if request.method == "POST":
        hogar = _get_db().autenticar_hogar(
            request.form.get("email", ""),
            request.form.get("password", ""),
        )
        if hogar:
            session["hogar"] = hogar
            return redirect(url_for("main.index"))
        return render_template("login.html", error="Credenciales incorrectas."), 401
    return render_template("login.html")


@main_bp.route("/logout", methods=["GET"])
def logout():
    """Cierra la sesión del hogar."""
    session.pop("hogar", None)
    return redirect(url_for("main.index"))


@main_bp.route("/catalogo", methods=["GET"])
def catalogo():
    """Renderiza el catálogo segmentado con filtro opcional por categoría."""
    categoria = request.args.get("categoria")
    productos = _get_db().listar_kits(categoria=categoria)
    return render_template(
        "catalogo.html",
        productos=productos,
        categorias=CATEGORIAS_CERTIFICADAS,
        categoria_activa=categoria or "",
    )


@main_bp.route("/api/calculadora", methods=["POST"])
def api_calculadora():
    """Calcula las necesidades 72h a partir de un payload JSON."""
    datos = request.get_json(silent=True) or {}
    resultado = Calculadora72hService.calcular(
        adultos=datos.get("adultos", 0),
        ninos=datos.get("ninos", 0),
        ancianos=datos.get("ancianos", 0),
        dias=datos.get("dias", 3),
    )
    return jsonify(resultado), 200


@main_bp.route("/carrito", methods=["GET"])
def carrito():
    """Renderiza la vista del carrito con los kits seleccionados."""
    hogar = session.get("hogar")
    if not hogar:
        return redirect(url_for("main.login"))
    items = session.get("carrito", [])
    total = round(sum(item["subtotal"] for item in items), 2)
    return render_template(
        "carrito.html",
        items=items,
        total=total,
        codigo_postal=hogar.get("codigo_postal", "28001"),
    )


@main_bp.route("/carrito/agregar-sku", methods=["POST"])
def agregar_sku_al_carrito():
    """Añade un producto del catálogo al carrito respetando el filtro de categoría."""
    if not session.get("hogar"):
        return redirect(url_for("main.login"))
    sku = request.form.get("sku", "").strip()
    cantidad = max(1, int(request.form.get("cantidad", 1) or 1))
    categoria_filtro = request.form.get("categoria_filtro", "").strip()

    kits = _get_db().listar_kits(categoria=categoria_filtro or None)
    kit = next((k for k in kits if k["sku"] == sku), None)
    if kit is None:
        return (
            render_template(
                "catalogo.html",
                productos=kits,
                categorias=CATEGORIAS_CERTIFICADAS,
                categoria_activa=categoria_filtro,
                error_catalogo="El producto seleccionado no pertenece a la categoría activa.",
            ),
            400,
        )

    if int(kit["stock"]) < cantidad:
        return (
            render_template(
                "catalogo.html",
                productos=kits,
                categorias=CATEGORIAS_CERTIFICADAS,
                categoria_activa=categoria_filtro,
                error_catalogo=f"Stock insuficiente para '{kit['nombre']}' (disponible: {kit['stock']}).",
            ),
            400,
        )

    carrito_actual = session.get("carrito", [])
    existente = next((i for i in carrito_actual if i["sku"] == sku), None)
    if existente:
        existente["cantidad"] += cantidad
        existente["subtotal"] = round(existente["cantidad"] * float(kit["precio"]), 2)
    else:
        carrito_actual.append(
            {
                "sku": sku,
                "nombre": kit["nombre"],
                "cantidad": cantidad,
                "precio": float(kit["precio"]),
                "subtotal": round(float(kit["precio"]) * cantidad, 2),
            }
        )
    session["carrito"] = carrito_actual
    return redirect(url_for("main.carrito"))


@main_bp.route("/carrito/eliminar-sku", methods=["POST"])
def eliminar_sku_del_carrito():
    """Elimina por completo un producto del carrito."""
    if not session.get("hogar"):
        return redirect(url_for("main.login"))

    sku = request.form.get("sku", "").strip()
    carrito_actual = session.get("carrito", [])
    session["carrito"] = [item for item in carrito_actual if item["sku"] != sku]
    return redirect(url_for("main.carrito"))


@main_bp.route("/checkout", methods=["POST"])
def checkout():
    """Comprueba stock y Alerta Roja en SQLite, descuenta stock y confirma el pedido."""
    hogar = session.get("hogar")
    if not hogar or not hogar.get("id"):
        return redirect(url_for("main.login"))
    items = session.get("carrito", [])
    if not items:
        return redirect(url_for("main.carrito"))

    codigo_postal = request.form.get("codigo_postal", "28001")
    total_actual = round(sum(item["subtotal"] for item in items), 2)

    try:
        total_confirmado = _get_db().procesar_checkout_acid(
            items,
            codigo_postal=codigo_postal,
            hogar_id=hogar["id"],
        )
    except AlertaRojaActivaError as exc:
        return (
            render_template(
                "carrito.html",
                items=items,
                total=total_actual,
                codigo_postal=codigo_postal,
                error_checkout=str(exc),
            ),
            423,
        )
    except StockInsuficienteError as exc:
        return (
            render_template(
                "carrito.html",
                items=items,
                total=total_actual,
                codigo_postal=codigo_postal,
                error_checkout=str(exc),
            ),
            400,
        )

    session["ultimo_pedido"] = {"total": total_confirmado, "items": items}
    session.pop("carrito", None)
    return render_template("confirmacion.html", total=total_confirmado)


@main_bp.route("/checkout/pdf", methods=["GET"])
def descargar_ficha_pdf():
    """Genera y descarga la Ficha de Resiliencia 72h en PDF (RF-05)."""
    if not session.get("hogar"):
        return redirect(url_for("main.login"))
    pedido = session.get("ultimo_pedido", {"total": 0.0, "items": []})
    pdf_bytes = PdfResilienciaService.generar_ficha(pedido)
    return send_file(
        BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name="ficha_resiliencia_72h.pdf",
    )


@main_bp.route("/admin", methods=["GET"])
def admin_root():
    """Redirige /admin al formulario de inicio de sesión."""
    return redirect(url_for("main.admin_login"))


@main_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """Autenticación para el panel de Protección Civil verificada contra SQLite."""
    if request.method == "POST":
        password = request.form.get("password", "")
        if _get_db().verificar_admin(password):
            session["es_admin"] = True
            return redirect(url_for("main.admin_alerta_roja"))
        return render_template("admin_login.html", error="Clave incorrecta."), 401
    return render_template("admin_login.html")


@main_bp.route("/admin/logout", methods=["GET"])
def admin_logout():
    """Cierra la sesión de Protección Civil."""
    session.pop("es_admin", None)
    return redirect(url_for("main.index"))


@main_bp.route("/admin/alerta-roja", methods=["GET", "POST"])
def admin_alerta_roja():
    """Panel de Protección Civil para activar/desactivar Alertas Rojas."""
    if not session.get("es_admin"):
        return redirect(url_for("main.admin_login"))

    if request.method == "POST":
        accion = request.form.get("accion")
        cp = request.form.get("codigo_postal", "NACIONAL")
        if accion == "activar":
            _get_db().activar_alerta_roja(cp)
        elif accion == "desactivar":
            _get_db().desactivar_alerta_roja(cp)
        return redirect(url_for("main.admin_alerta_roja"))

    alertas = _get_db().listar_alertas_activas()
    return render_template("admin_alerta.html", alertas_activas=alertas)


@main_bp.route("/carrito/agregar", methods=["POST"])
def agregar_al_carrito():
    """Valida Alerta Roja y stock en SQLite antes de añadir al carrito."""
    if not session.get("hogar"):
        return redirect(url_for("main.login"))
    codigo_postal = request.form.get("codigo_postal", "28001")
    if _get_db().esta_alerta_activa(codigo_postal):
        return render_template(
            "calculadora.html",
            error_stock=f"Compra bloqueada por Alerta Roja de Protección Civil para el código postal {codigo_postal}.",
        ), 423

    adultos = max(0, int(request.form.get("adultos", 0) or 0))
    ninos = max(0, int(request.form.get("ninos", 0) or 0))
    ancianos = max(0, int(request.form.get("ancianos", 0) or 0))
    dias = max(1, int(request.form.get("dias", 3) or 3))

    solicitudes = [
        ("KIT-72H-ADULTO", "Kit Adulto (1 día · 2000 kcal)", adultos * dias, 9.95),
        ("KIT-72H-NINO", "Kit Niño (1 día · 1600 kcal)", ninos * dias, 8.30),
        ("KIT-72H-ANCIANO", "Kit Anciano (1 día · 1800 kcal)", ancianos * dias, 9.30),
    ]

    items_carrito = []
    for sku, nombre, cantidad, precio in solicitudes:
        if cantidad <= 0:
            continue
        stock_actual = _get_db().obtener_stock(sku)
        if stock_actual is None or stock_actual < cantidad:
            return render_template(
                "calculadora.html",
                error_stock=f"No hay stock disponible para '{nombre}' (solicitado: {cantidad}, disponible: {stock_actual or 0}).",
            ), 400
        items_carrito.append(
            {
                "sku": sku,
                "nombre": nombre,
                "cantidad": cantidad,
                "precio": precio,
                "subtotal": round(precio * cantidad, 2),
            }
        )

    session["carrito"] = items_carrito
    return redirect(url_for("main.carrito"))


@main_bp.route("/api/catalogo", methods=["GET"])
def api_catalogo():
    """Devuelve el catálogo completo o filtrado por categoría."""
    categoria = request.args.get("categoria")
    productos = _get_db().listar_kits(categoria=categoria)
    return jsonify(productos), 200
