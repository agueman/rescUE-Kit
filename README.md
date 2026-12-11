# rescEU-Kit — Plataforma de Comercio Electrónico y Resiliencia Humanitaria

Proyecto integrador del certificado de profesionalidad **IFCD0210 (UF2406 - E2)**.

---

## 1. Arquitectura del Proyecto (3 Capas)

- 'app/models/': Capa de dominio ('Producto', 'CATEGORIAS_CERTIFICADAS').
- 'app/services/': Capa de negocio ('Calculadora72hService', 'CatalogoService', 'CheckoutService', 'AlertaRojaService').
- 'app/templates/' y 'app/static/': Capa de presentación HTML5 semántica (Jinja2), CSS con modo Alto Contraste (WCAG 2.1 AA) y JS interactivo.
- 'app/exceptions.py' y 'app/logger.py': Jerarquía de excepciones de dominio ('RescEUError', 'StockInsuficienteError', 'AlertaRojaActivaError') y logging estructurado en 'logs/app.log'.
- 'tests/': Suite de 11 pruebas automatizadas con 'pytest'.
- 'docs/': Entregables completos de la UD1 a la UD8.

---

## 2. Instalación y Ejecución en Local (Windows / venv)

```powershell
# 1. Crear entorno virtual
py -m venv venv

# 2. Instalar dependencias dentro del entorno virtual
.\venv\Scripts\python.exe -m pip install -r requirements.txt

# Opcional: indica la base SQLite que usarán la aplicación y los tests de integración.
# $env:DATABASE_PATH = "C:\ruta\resceu_kit.db"
# Los tests usan esa misma base (no una copia temporal): eliminan los IDs creados,
# restauran stock/alertas y revierten las tablas o semillas que hayan creado.
# Ejecuta la suite sin otros procesos escribiendo en esa base de datos.

# En despliegues, configura SECRET_KEY con un valor aleatorio y persistente.
# Sin esa variable, la aplicación genera una clave aleatoria nueva al arrancar.

# 3. Ejecutar la suite de pruebas
.\venv\Scripts\python.exe -m pytest -v

# 4. Arrancar la aplicación Flask en local
.\venv\Scripts\python.exe -m flask --app app:create_app run --debug
```

---

## 3. Documentación por Unidades Didácticas (UD1 - UD8)

- 'docs/UD1_plan_agil.md': Ciclo de vida ágil, roadmap y tablero Kanban.
- 'docs/UD2_requisitos_rtm.md': ERS (IEEE 830), historias INVEST/Gherkin y Matriz RTM.
- 'docs/UD3_modelado_uml.md': Diagramas UML (Casos de Uso, Clases y Secuencia).
- 'docs/UD4_desarrollo_web_calculadora.md': Interfaz HTML5, Calculadora 72h JS y Alto Contraste CSS.
- 'docs/UD5_arquitectura_pep8.md': Arquitectura limpia en 3 capas y calidad PEP 8.
- 'docs/UD6_testing_pytest.md': Batería de pruebas unitarias e integración con pytest.
- 'docs/UD7_excepciones_logging.md': Excepciones de dominio y logging en 'logs/app.log'.
- 'docs/UD8_documentacion_readme.md': Cierre y auditoría de evaluación final.

---

## 4. Próximos Pasos Pendientes
- Conectar la capa de datos con **SQLite** (transacciones ACID, tablas de productos, pedidos y estado de Alerta Roja).
- Integrar el módulo de **cifrado RGPD** ('cryptography') y la generación de la **Ficha de Resiliencia en PDF** ('reportlab').
