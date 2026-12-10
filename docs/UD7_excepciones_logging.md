# Entregable Día 7 (UD7): Jerarquía de Excepciones y Sistema de Logging — rescEU-Kit

**Proyecto:** rescEU-Kit (Plataforma de Comercio Electrónico y Resiliencia Humanitaria)  
**Unidad Didáctica:** UD7 — Tratamiento de Excepciones y Logging  
**Evaluación Práctica Oficial:** UF2406 (E2) — Certificado IFCD0210  

---

## 1. Tratamiento de Excepciones de Dominio

La plataforma rescEU-Kit define su propia jerarquía de excepciones en 'app/exceptions.py' heredadas de 'RescEUError(Exception)' para manejar fallos de stock ('StockInsuficienteError') e inmovilizaciones de inventario por Alerta Roja de Protección Civil ('AlertaRojaActivaError').

---

## 2. Registro Estructurado de Logs

Todas las transacciones y eventos significativos del sistema se registran con timestamp y nivel de severidad ('INFO', 'WARNING', 'ERROR') en el fichero 'logs/app.log' mediante 'app/logger.py', integrado en 'CheckoutService' y 'AlertaRojaService'.

---

## 3. Checklist de Autocontrol UD7
* [x] Excepciones de dominio personalizadas heredando de 'Exception' ('RescEUError').
* [x] Cero bloques vacíos 'except: pass'.
* [x] Fichero 'logs/app.log' estructurado con timestamps y niveles.
