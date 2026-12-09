# Entregable Día 6 (UD6): Testing Automatizado con Pytest — rescEU-Kit

**Proyecto:** rescEU-Kit (Plataforma de Comercio Electrónico y Resiliencia Humanitaria)  
**Unidad Didáctica:** UD6 — Testing y Verificación de Software  
**Evaluación Práctica Oficial:** UF2406 (E2) — Certificado IFCD0210  

---

## 1. Batería de Pruebas Unitarias con Pytest

El proyecto cuenta con una suite completa de pruebas automatizadas en la carpeta 'tests/' que validan el cálculo de raciones, la disponibilidad de stock, el control de excepciones ('StockInsuficienteError', 'AlertaRojaActivaError') y las rutas principales de Flask:

* 'tests/conftest.py': Fixtures reutilizables ('app', 'client', 'catalogo_service', 'alerta_service', 'checkout_service').
* 'tests/test_calculadora_72h.py': 3 pruebas sobre cálculos estándar, dimensionamiento dinámico y valores límite.
* 'tests/test_catalogo.py': 2 pruebas sobre listado completo y filtrado por categoría.
* 'tests/test_checkout_stock.py': 3 pruebas sobre descuento de stock, 'StockInsuficienteError' y 'AlertaRojaActivaError'.
* 'tests/test_routes.py': 2 pruebas de integración sobre '/' y '/api/calculadora'.

---

## 2. Checklist de Autocontrol UD6
* [x] Fixtures reutilizables configuradas en 'tests/conftest.py'.
* [x] Suite con un mínimo de 8 pruebas unitarias ejecutables en 'pytest' (10 pruebas pasando al 100%).
* [x] Pruebas cubriendo casos felices, límites y lanzamiento de excepciones.
