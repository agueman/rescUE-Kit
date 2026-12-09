"""Factoría de la aplicación Flask para rescEU-Kit."""

from flask import Flask

from app.routes import main_bp


def create_app() -> Flask:
    """Crea y configura una instancia de la aplicación Flask."""
    app = Flask(__name__)
    app.register_blueprint(main_bp)
    return app
