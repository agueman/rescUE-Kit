# Entregable Día 1 (UD1): Ciclo de Vida Ágil, Repositorio Git y Tablero Kanban — rescEU-Kit

## 1. Justificación del Ciclo de Vida Ágil (Scrum / Kanban)

Para el desarrollo de **rescEU-Kit** se adopta un enfoque ágil híbrido (**Scrum + Kanban**) frente a un modelo en cascada tradicional por las siguientes razones:

- **Entrega incremental de valor (MVP temprano):** Permite disponer de un producto mínimo viable funcional desde el Sprint 1 (catálogo segmentado, calculadora de 72h y accesibilidad WCAG 2.1 AA) antes de abordar módulos avanzados como el checkout ACID, la generación de PDF o el panel de Alerta Roja.
- **Gestión visual del flujo de trabajo (Kanban):** El tablero de 4 columnas ('Backlog', 'To Do', 'In Progress', 'Done') aporta visibilidad continua del estado de cada historia de usuario y tarea técnica, facilitando la detección de cuellos de botella.
- **Adaptabilidad ante cambios y riesgos:** En una plataforma orientada a resiliencia humanitaria y emergencias, la prioridad de requisitos puede variar; los sprints cortos permiten reordenar el backlog sin rehacer fases completas.
- **Calidad continua:** Cada incremento se integra mediante ramas 'feature/*' hacia 'develop' tras superar pruebas unitarias ('pytest') y revisiones de código.

---

## 2. Planificación en Sprints (Roadmap rescEU-Kit)

```mermaid
flowchart LR
    S1["Sprint 1 — Hito MVP<br/>Catálogo 4 categorías (RF-02)<br/>Calculadora 72h (RF-01)<br/>Alto contraste WCAG (RNF-02)"]
    S2["Sprint 2 — Incremento 2<br/>Carrito y ajuste de cantidades (RF-03)<br/>Checkout ACID en SQLite (RNF-03)<br/>Ficha de Resiliencia PDF (RF-05)"]
    S3["Sprint 3 — Incremento 3<br/>Panel Alerta Roja Protección Civil (RF-04)<br/>Cifrado RGPD (RNF-04)<br/>Excepciones de dominio y logs (UD7)"]
    S1 --> S2 --> S3
```

---

## 3. Tablero Kanban (Día 1)

| Columna | Elementos Asignados | Puntos de Historia |
| :--- | :--- | :---: |
| **Backlog** | 'HU-03' (2 PH), 'HU-04' (5 PH), 'HU-05' (8 PH), 'HU-06' (3 PH), 'HU-07' (5 PH), 'HU-08' (3 PH) | 26 PH |
| **To Do (Sprint 1)** | 'HU-01' Calculadora 72h (5 PH), 'HU-02' Catálogo segmentado (3 PH) | 8 PH |
| **In Progress** | — *(Listo para iniciar en fases de desarrollo)* | 0 PH |
| **Done (Día 1)** | 'T-01' Git y ramas 'main' / 'develop', 'T-02' Estructura 3 capas, 'T-03' Plan Scrum y Backlog | 4 PH |

---

## 4. Arquitectura del Repositorio y Flujo de Ramas Git

- **'main':** Entregas estables / MVP validado.
- **'develop':** Rama de integración continua del Sprint.
- **'feature/huXX-...':** Ramas de desarrollo por historia de usuario (ej. 'feature/hu01-calculadora-72h', 'feature/hu02-catalogo-kits'), que se fusionan en 'develop' tras pasar los tests ('pytest').
