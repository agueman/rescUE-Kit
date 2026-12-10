"""Servicio de cálculo de necesidades vitales para autonomía de 72 horas."""

from typing import Dict


class Calculadora72hService:
    """Calcula las necesidades mínimas de agua potable, calorías y kits por perfil."""

    LITROS_AGUA_DIA = 3.0
    LITROS_MASCOTA_DIA = 1.5
    LITROS_LACTANTE_DIA = 1.0

    KCAL_ADULTO_DIA = 2000
    KCAL_ANCIANO_DIA = 1800
    KCAL_NINO_DIA = 1600

    @classmethod
    def calcular(
        cls,
        adultos: int = 0,
        ninos: int = 0,
        ancianos: int = 0,
        dias: int = 3,
        mascotas: int = 0,
        lactantes: int = 0,
    ) -> Dict[str, object]:
        """Calcula litros de agua, kcal totales y kits recomendados por perfil."""
        adultos_val = max(0, int(adultos))
        ninos_val = max(0, int(ninos))
        ancianos_val = max(0, int(ancianos))
        dias_val = max(1, int(dias))
        mascotas_val = max(0, int(mascotas))
        lactantes_val = max(0, int(lactantes))

        total_personas = adultos_val + ninos_val + ancianos_val
        litros_agua = round(
            (
                total_personas * cls.LITROS_AGUA_DIA
                + mascotas_val * cls.LITROS_MASCOTA_DIA
                + lactantes_val * cls.LITROS_LACTANTE_DIA
            )
            * dias_val,
            2,
        )
        total_kcal = (
            adultos_val * cls.KCAL_ADULTO_DIA
            + ninos_val * cls.KCAL_NINO_DIA
            + ancianos_val * cls.KCAL_ANCIANO_DIA
        ) * dias_val

        return {
            "total_personas": total_personas,
            "dias": dias_val,
            "litros_agua": litros_agua,
            "total_kcal": total_kcal,
            "unidades_kit_recomendadas": total_personas * dias_val,
            "kits_por_perfil": {
                "KIT-72H-ADULTO": adultos_val,
                "KIT-72H-NINO": ninos_val,
                "KIT-72H-ANCIANO": ancianos_val,
            },
        }
