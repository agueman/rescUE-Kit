"""Pruebas unitarias para Calculadora72hService."""

from app.services.calculadora_service import Calculadora72hService


def test_calculo_estandar_72h():
    """Verifica el cálculo diferenciado por perfil para 4 personas durante 3 días (72h)."""
    res = Calculadora72hService.calcular(adultos=2, ninos=1, ancianos=1, dias=3)
    assert res["total_personas"] == 4
    assert res["litros_agua"] == 36.0
    assert res["total_kcal"] == 22200
    assert res["kits_por_perfil"] == {
        "KIT-72H-ADULTO": 2,
        "KIT-72H-NINO": 1,
        "KIT-72H-ANCIANO": 1,
    }


def test_calculo_una_persona_cinco_dias():
    """Verifica el dimensionamiento dinámico para 1 persona y 5 días."""
    res = Calculadora72hService.calcular(adultos=1, ninos=0, ancianos=0, dias=5)
    assert res["total_personas"] == 1
    assert res["litros_agua"] == 15.0
    assert res["total_kcal"] == 10000
    assert res["unidades_kit_recomendadas"] == 5


def test_calculo_valores_limite_negativos():
    """Asegura que valores negativos se normalizan sin fallar."""
    res = Calculadora72hService.calcular(adultos=-2, ninos=0, ancianos=0, dias=0)
    assert res["total_personas"] == 0
    assert res["dias"] == 1
    assert res["litros_agua"] == 0.0
    assert res["total_kcal"] == 0
