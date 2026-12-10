"""Factoría de la aplicación Flask para rescEU-Kit."""

import os
import secrets
from datetime import timedelta

from flask import Flask, session

from app.models.database import DatabaseManager
from app.routes import main_bp


def create_app(test_config: dict | None = None) -> Flask:
    """Crea y configura una instancia de la aplicación Flask."""
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_urlsafe(32),
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=5),
        DATABASE_PATH=os.environ.get("DATABASE_PATH") or "resceu_kit.db",
    )
    if test_config is not None:
        app.config.update(test_config)
    app.extensions["database_manager"] = DatabaseManager(str(app.config["DATABASE_PATH"]))

    @app.before_request
    def _hacer_sesion_permanente() -> None:
        session.permanent = True

    app.register_blueprint(main_bp)
    return app
