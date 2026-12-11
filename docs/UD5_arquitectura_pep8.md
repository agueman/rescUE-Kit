# Entregable Día 5 (UD5): Arquitectura Limpia en 3 Capas y Calidad PEP 8 — rescEU-Kit

**Proyecto:** rescEU-Kit (Plataforma de Comercio Electrónico y Resiliencia Humanitaria)  
**Unidad Didáctica:** UD5 — Arquitectura Limpia y Calidad de Código  
**Evaluación Práctica Oficial:** UF2406 (E2) — Certificado IFCD0210  

---

## 1. Diseño de Arquitectura en 3 Capas

La aplicación desacopla estrictamente las responsabilidades:
1. **Capa de Dominio / Modelos ('app/models/producto.py'):** Define las entidades de negocio ('Producto') y las categorías certificadas.
2. **Capa de Negocio / Servicios ('app/services/calculadora_service.py', 'app/services/catalogo_service.py'):** Implementa las reglas de cálculo 72h y el filtrado del catálogo sin acoplarse a Flask ni a la vista.
3. **Capa de Presentación / Controladores ('app/__init__.py', 'app/routes.py', 'app/templates/'):** Gestiona la interacción HTTP con el usuario y delega toda la lógica en los servicios.

---

## 2. Checklist de Autocontrol UD5
* [x] Estructura modular en 3 capas limpia y desacoplada.
* [x] Cumplimiento del estándar PEP 8 verificado mediante linters.
