"""Servicio de cifrado simétrico (Fernet) para protección de datos RGPD."""

import base64
import hashlib
import os

from cryptography.fernet import Fernet


class CifradoService:
    """Cifra y descifra datos personales sensibles en reposo (RGPD)."""

    def __init__(self, key: bytes | None = None) -> None:
        """Inicializa Fernet con clave de entorno o derivada para desarrollo."""
        if key is None:
            env_key = os.environ.get("RESCEU_FERNET_KEY")
            if env_key:
                key = env_key.encode("utf-8")
            else:
                digest = hashlib.sha256(b"resceu-kit-rgpd-dev-key").digest()
                key = base64.urlsafe_b64encode(digest)
        self._fernet = Fernet(key)

    def cifrar(self, texto: str) -> str:
        """Cifra una cadena de texto plano y devuelve el token en UTF-8."""
        return self._fernet.encrypt(texto.encode("utf-8")).decode("utf-8")

    def descifrar(self, token: str) -> str:
        """Descifra un token Fernet y devuelve el texto original."""
        return self._fernet.decrypt(token.encode("utf-8")).decode("utf-8")
