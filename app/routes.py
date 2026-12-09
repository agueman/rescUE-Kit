"""Rutas principales de la capa de presentación (Flask Blueprint)."""

from flask import Blueprint, jsonify, render_template, request

from app.services.calculadora_service import Calculadora72hService
from app.services.catalogo_service import CatalogoService

main_bp = Blueprint("main", __name__)
_catalogo_service = CatalogoService()


@main_bp.route("/", methods=["GET"])
def index():
    """Renderiza la vista principal con la Calculadora 72h."""
    return render_template("calculadora.html")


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


@main_bp.route("/api/catalogo", methods=["GET"])
def api_catalogo():
    """Devuelve el catálogo completo o filtrado por categoría."""
    categoria = request.args.get("categoria")
    productos = _catalogo_service.listar(categoria=categoria)
    return jsonify([p.__dict__ for p in productos]), 200
