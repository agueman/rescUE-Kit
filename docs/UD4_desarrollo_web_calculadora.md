# Entregable Día 4 (UD4): Desarrollo Web, Calculadora 72h y Modo Alto Contraste — rescEU-Kit

**Proyecto:** rescEU-Kit (Plataforma de Comercio Electrónico y Resiliencia Humanitaria)  
**Unidad Didáctica:** UD4 — Interfaz GUI y Desarrollo Web  
**Evaluación Práctica Oficial:** UF2406 (E2) — Certificado IFCD0210  

---

## 1. Estructura HTML5 Semántica ('app/templates/base.html' y 'app/templates/calculadora.html')

Se ha implementado una plantilla base accesible con enlace de salto ('skip-link'), regiones semánticas ('header', 'nav', 'main', 'footer'), atributos ARIA ('aria-label', 'aria-pressed', 'aria-live="polite"') y navegación íntegramente operable por teclado.

La vista 'calculadora.html' recoge el número de adultos, niños, ancianos y días de autonomía (72h = 3 días por defecto).

---

## 2. Lógica JavaScript de la Calculadora ('app/static/js/calculadora.js')

El script calcula en tiempo real:
* Agua potable: 3,0 L/persona/día × días.
* Raciones calóricas: 2.000 kcal/persona/día × días.

> **Nota de evolución futura:** Actualmente el cálculo aplica valores base uniformes por persona. En futuras iteraciones, las cantidades de agua y calorías para adultos, ancianos y niños podrán variar según factores específicos de cada perfil.

Además, gestiona el conmutador de Alto Contraste nocturno guardando la preferencia del usuario en 'localStorage'.

---

## 3. Estilos CSS y Conmutador de Alto Contraste ('app/static/css/styles.css')

Se han definido variables CSS en ':root' para el tema estándar y la clase 'body.high-contrast' (fondo negro '#000000' y texto amarillo '#ffff00' / blanco '#ffffff') cumpliendo con **WCAG 2.1 AA**, junto con indicadores de foco visible (':focus-visible') para navegación por teclado.

---

## 4. Checklist de Autocontrol UD4
* [x] Formulario e interfaz web maquetados en HTML5 semántico.
* [x] Calculadora de raciones 72h funcional en JavaScript sin errores en consola.
* [x] Hoja CSS adaptada con variables para conmutación de alto contraste WCAG 2.1 AA.
