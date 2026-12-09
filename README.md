# rescEU-Kit — Plataforma de Comercio Electrónico y Resiliencia Humanitaria

Proyecto integrador del certificado de profesionalidad **IFCD0210 (UF2406)**.

## Estructura del Proyecto (Arquitectura en 3 Capas)

- 'app/models/': Capa de datos (entidades de dominio y acceso a SQLite).
- 'app/services/': Capa de negocio (calculadora 72h, checkout ACID, alertas, generación PDF).
- 'app/templates/': Capa de presentación (vistas HTML con Jinja2, WCAG 2.1 AA).
- 'app/static/': Archivos estáticos (CSS con modo alto contraste y JS).
- 'tests/': Suite de pruebas automatizadas con 'pytest'.
- 'logs/': Registro estructurado de eventos y excepciones ('app.log').
- 'docs/': Documentación ERS, arquitectura, planificación ágil y especificaciones.

## Instalación y ejecución local (próximos sprints)

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
pip install -r requirements.txt
```
