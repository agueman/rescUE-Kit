"""Servicio de cálculo de necesidades vitales para autonomía de 72 horas."""

from typing import Dict


class Calculadora72hService:
    """Calcula las necesidades mínimas de agua potable y raciones calóricas."""

    LITROS_AGUA_DIA = 3.0
    KCAL_PERSONA_DIA = 2000

    @classmethod
    def calcular(
        cls,
        adultos: int = 0,
        ninos: int = 0,
        ancianos: int = 0,
        dias: int = 3,
    ) -> Dict[str, float]:
        """Calcula litros de agua y kcal totales para una unidad familiar.

        Nota: Actualmente se aplican valores base uniformes por persona.
        En futuras iteraciones, las cantidades de agua y calorías para
        adultos, ancianos y niños podrán variar según factores específicos
        de cada perfil.
        """
        adultos_val = max(0, int(adultos))
        ninos_val = max(0, int(ninos))
        ancianos_val = max(0, int(ancianos))
        dias_val = max(1, int(dias))

        total_personas = adultos_val + ninos_val + ancianos_val
        litros_agua = round(total_personas * cls.LITROS_AGUA_DIA * dias_val, 2)
        total_kcal = total_personas * cls.KCAL_PERSONA_DIA * dias_val

        return {
            "total_personas": total_personas,
            "dias": dias_val,
            "litros_agua": litros_agua,
            "total_kcal": total_kcal,
            "unidades_kit_recomendadas": total_personas * dias_val,
        }
