# Entregable Día 2 (UD2): Gestión de Requisitos, ERS y Matriz RTM — rescEU-Kit

**Proyecto:** rescEU-Kit (Comercio Electrónico y Resiliencia Humanitaria)
**Unidad Didáctica:** UD2 — Gestión de Requisitos y Trazabilidad
**Evaluación Práctica Oficial:** UF2406 (E2) — Certificado IFCD0210

---

## 1. Documento de Especificación de Requisitos de Software (ERS - Norma IEEE 830)

### 1.1. Requisitos Funcionales (RF)
* **RF-01 (Calculadora de Necesidades 72h):** Algoritmo interactivo para calcular los suministros vitales mínimos (agua potable a 3,0 L/persona/día y raciones alimentarias a 2.000 kcal/persona/día) en función del número de adultos, niños y ancianos para una autonomía planificada de 72 horas.
* **RF-02 (Catálogo Segmentado):** Organización del catálogo en 4 categorías certificadas de resiliencia: Kit 72h Familiar, Kit Médico/Trauma, Kit Blackout Energético y Mochila de Evacuación Rápida Go Bag.
* **RF-03 (Carrito de Compras y Checkout):** Selección dinámica de kits, modificación interactiva de cantidades, comprobación de disponibilidad de stock en tiempo real y resumen de pedido.
* **RF-04 (Bloqueo por Alerta Roja):** Módulo administrativo reservado a Protección Civil para congelar el stock de kits en almacén y destinarlo prioritariamente a envíos masivos de emergencia.
* **RF-05 (Ficha de Resiliencia en PDF):** Generación y descarga automática de la guía en PDF con pautas familiares de supervivencia 72h tras completar la confirmación del pedido.

### 1.2. Requisitos No Funcionales (RNF - Modelo FURPS+)
* **RNF-01 (Rendimiento):** Tiempo de respuesta y carga de catálogo inferior a 1,2 segundos bajo conexiones móviles degradadas (3G/satelital).
* **RNF-02 (Accesibilidad WCAG 2.1 AA):** Conmutador de modo de alto contraste para visibilidad en situaciones nocturnas/cortes de luz y navegación íntegramente accesible por teclado.
* **RNF-03 (Fiabilidad y Consistencia Transaccional):** Persistencia en base de datos SQLite garantizando propiedades ACID para impedir la venta de stock fantasma.
* **RNF-04 (Privacidad y Protección de Datos - RGPD):** Cifrado de datos personales, direcciones de entrega y teléfonos de contacto en reposo.

---

## 2. Historias de Usuario INVEST y Criterios Gherkin

### Historia de Usuario HU-01: Calculadora de Raciones Válidas (RF-01)
* **COMO:** Ciudadano afectado por una alerta meteorológica extrema o de protección civil.
* **QUIERO:** Introducir la composición de mi unidad familiar (adultos, niños y ancianos) y los días de emergencia.
* **PARA:** Conocer la cantidad exacta de agua y alimentos requeridos según directivas europeas.

**Criterios de Aceptación (Gherkin):**
* **Dado** que el usuario accede a la calculadora de 72h
* **Cuando** introduce 2 adultos, 1 niño y 1 anciano para 3 días (72 horas)
* **Entonces** el sistema calcula 36,0 litros de agua potable (4 personas × 3 L × 3 días) y 24.000 kcal totales (4 personas × 2.000 kcal × 3 días), mostrando el resultado en pantalla.

### Historia de Usuario HU-02: Catálogo Segmentado de Kits (RF-02)
* **COMO:** Usuario que prepara su equipamiento de emergencia.
* **QUIERO:** Filtrar y consultar los kits organizados en las 4 categorías oficiales de resiliencia.
* **PARA:** Encontrar rápidamente el kit adecuado a mi situación (hogar, trauma, apagón o evacuación).

**Criterios de Aceptación (Gherkin):**
* **Dado** que existen productos registrados en SQLite en las 4 categorías
* **Cuando** el usuario selecciona la categoría 'Kit Blackout Energético'
* **Entonces** el catálogo muestra únicamente los kits pertenecientes a esa categoría con su precio y stock disponible.

### Historia de Usuario HU-03: Carrito y Checkout con Validación de Stock (RF-03, RNF-03)
* **COMO:** Comprador en la plataforma rescEU-Kit.
* **QUIERO:** Añadir kits al carrito, ajustar cantidades y confirmar el pedido con garantía de stock real.
* **PARA:** Asegurar que mi compra se procesa sin errores ni sobreventas.

**Criterios de Aceptación (Gherkin):**
* **Dado** que un kit tiene 2 unidades disponibles en stock
* **Cuando** el usuario intenta confirmar un pedido con 3 unidades de ese kit
* **Entonces** el sistema cancela la transacción (rollback ACID), lanza 'StockInsuficienteError' y muestra un aviso claro sin descontar inventario.

### Historia de Usuario HU-04: Bloqueo por Alerta Roja de Protección Civil (RF-04)
* **COMO:** Administrador de Protección Civil.
* **QUIERO:** Activar el estado de Alerta Roja desde el panel administrativo.
* **PARA:** Congelar el stock de kits individuales y reservarlo para envíos de emergencia masivos.

**Criterios de Aceptación (Gherkin):**
* **Dado** que la Alerta Roja está activada en el panel administrativo
* **Cuando** un usuario particular intenta confirmar un pedido individual
* **Entonces** el sistema bloquea la compra, lanza 'AlertaRojaActivaError' e informa de la reserva prioritaria de stock.

### Historia de Usuario HU-05: Ficha de Resiliencia en PDF (RF-05)
* **COMO:** Cliente que acaba de confirmar un pedido.
* **QUIERO:** Descargar automáticamente una guía de supervivencia de 72 horas en formato PDF.
* **PARA:** Tener las instrucciones básicas accesibles incluso sin conexión a internet o sin electricidad.

**Criterios de Aceptación (Gherkin):**
* **Dado** que un pedido ha sido confirmado correctamente
* **Cuando** el usuario pulsa en 'Descargar Ficha de Resiliencia PDF'
* **Entonces** el sistema genera y entrega un archivo '.pdf' válido con las pautas de supervivencia de 72 horas.

### Historia de Usuario HU-06: Modo Alto Contraste y Accesibilidad (RNF-02)
* **COMO:** Usuario con baja visibilidad o en situación de corte eléctrico nocturno.
* **QUIERO:** Activar un modo de alto contraste y navegar usando solo el teclado.
* **PARA:** Poder utilizar la plataforma cumpliendo con WCAG 2.1 AA en condiciones adversas.

**Criterios de Aceptación (Gherkin):**
* **Dado** que el usuario navega por cualquier vista de la aplicación
* **Cuando** activa el conmutador de 'Alto Contraste' (mediante clic o teclado)
* **Entonces** la interfaz aplica la paleta de alto contraste nocturno y mantiene el foco visible en todos los elementos interactivos.

---

## 3. Matriz de Trazabilidad de Requisitos (RTM)

| ID Requisito | Descripción Breve | Módulo / Clase | Fichero de Código | Test Automatizado (Pytest) |
| :--- | :--- | :--- | :--- | :--- |
| **RF-01** | Calculadora 72h | 'Calculadora72hService' | 'app/services/calculadora_service.py' | 'tests/test_calculadora_72h.py' |
| **RF-02** | Catálogo 4 Categorías | 'ProductoModel' / 'CatalogoService' | 'app/models/producto.py', 'app/services/catalogo_service.py' | 'tests/test_catalogo.py' |
| **RF-03** | Carrito y Checkout | 'CarritoService' / 'CheckoutService' | 'app/services/checkout_service.py' | 'tests/test_checkout_stock.py' |
| **RF-04** | Alerta Roja Pro. Civil | 'AlertaRojaService' / 'EstadoSistema' | 'app/services/alerta_service.py', 'app/models/estado_sistema.py' | 'tests/test_alerta_roja.py' |
| **RF-05** | Ficha PDF Resiliencia | 'PdfResilienciaService' | 'app/services/pdf_service.py' | 'tests/test_pdf_resiliencia.py' |
| **RNF-01** | Carga < 1.2s | Optimizador Assets / Blueprints | 'app/__init__.py', 'app/static/js/main.js' | 'tests/test_rendimiento.py' |
| **RNF-02** | WCAG 2.1 Alto Contraste | Hoja de Estilos CSS / Plantilla Base | 'app/static/css/styles.css', 'app/templates/base.html' | 'tests/test_accesibilidad.py' |
| **RNF-03** | ACID SQLite Stock | 'DatabaseManager' / 'PedidoModel' | 'app/models/database.py', 'app/models/pedido.py' | 'tests/test_checkout_stock.py' |
| **RNF-04** | Cifrado RGPD | 'CifradoService' (Fernet) | 'app/services/cifrado_service.py' | 'tests/test_cifrado_rgpd.py' |

---

## 4. Checklist de Autocontrol UD2
* [x] Requisitos funcionales redactados con métricas exactas.
* [x] Requisitos no funcionales clasificados bajo el estándar FURPS+.
* [x] Historias de usuario redactadas en formato INVEST con escenarios Gherkin.
* [x] Matriz RTM trazada al 100% con clases, ficheros y pruebas unitarias.
