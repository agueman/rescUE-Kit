"""Pruebas unitarias para cifrado RGPD y registro/login de hogares."""

import uuid

from app.services.cifrado_service import CifradoService


def test_cifrado_rgpd_fernet():
    """Verifica que CifradoService cifra y descifra correctamente."""
    cifrado = CifradoService()
    original = "Calle Mayor 12, 28001 Madrid"
    token = cifrado.cifrar(original)
    assert token != original
    assert cifrado.descifrar(token) == original


def test_registro_y_login_hogar_con_miembros(database):
    """Verifica el registro con datos cifrados y la recuperación de miembros."""
    db = database
    email = f"familia_{uuid.uuid4().hex}@ejemplo.es"
    db.registrar_hogar(
        email=email,
        password="secreto123",
        telefono="600123456",
        direccion="Av. Europa 5",
        codigo_postal="28001",
        adultos=2,
        ninos=1,
        ancianos=1,
    )

    hogar = db.autenticar_hogar(email, "secreto123")
    assert hogar is not None
    assert hogar["direccion"] == "Av. Europa 5"
    assert hogar["telefono"] == "600123456"
    assert hogar["adultos"] == 2
    assert hogar["ninos"] == 1
    assert hogar["ancianos"] == 1
    assert db.autenticar_hogar(email, "mal") is None
