# Entregable Día 3 (UD3): Modelado Visual de Software UML — rescEU-Kit

**Proyecto:** rescEU-Kit (Plataforma de Comercio Electrónico y Resiliencia Humanitaria)  
**Unidad Didáctica:** UD3 — Modelado Visual UML  
**Evaluación Práctica Oficial:** UF2406 (E2) — Certificado IFCD0210  

---

## 1. Diagrama de Casos de Uso del Sistema (rescEU-Kit)

### 1.1. Actores del Sistema
* **Ciudadano / Comprador:** Usuario web que consulta el catálogo, utiliza la calculadora de 72h, gestiona el carrito y adquiere kits de emergencia.
* **Administrador de Protección Civil:** Autoridad institucional encargada de gestionar alertas rojas y congelar inventario.
* **Servicio de Emisión PDF:** Subcomponente encargado de generar la guía de resiliencia.

### 1.2. Diagrama de Casos de Uso

```mermaid
flowchart LR
    Ciudadano["Ciudadano / Comprador"]
    Admin["Administrador de Protección Civil"]
    PDF["Servicio de Emisión PDF"]

    subgraph Sistema["Sistema rescEU-Kit"]
        UC1(["CU-01: Calcular necesidades 72h"])
        UC2(["CU-02: Explorar catálogo segmentado"])
        UC3(["CU-03: Gestionar carrito"])
        UC4(["CU-04: Confirmar checkout"])
        UC5(["CU-05: Validar stock ACID"])
        UC6(["CU-06: Cifrar datos RGPD"])
        UC7(["CU-07: Generar ficha resiliencia PDF"])
        UC8(["CU-08: Activar/Desactivar Alerta Roja"])
        UC9(["CU-09: Bloquear compra por Alerta Roja"])
    end

    Ciudadano --> UC1
    Ciudadano --> UC2
    Ciudadano --> UC3
    Ciudadano --> UC4

    Admin --> UC8
    PDF --> UC7

    UC4 -. "<<include>>" .-> UC5
    UC4 -. "<<include>>" .-> UC6
    UC7 -. "<<extend>>" .-> UC4
    UC9 -. "<<extend>>" .-> UC4
```

---

## 2. Diagrama de Clases del Dominio de Negocio

```mermaid
classDiagram
    class Producto {
        +int id
        +str nombre
        +str categoria
        +float precio
        +int stock
        +str descripcion
        +hay_stock(cantidad: int) bool
    }

    class Pedido {
        +int id
        +str fecha_creacion
        +float total
        +str estado
        +str datos_cliente_cifrados
        +calcular_total() float
    }

    class LineaPedido {
        +int id
        +int pedido_id
        +int producto_id
        +int cantidad
        +float precio_unitario
        +subtotal() float
    }

    class EstadoSistema {
        +bool alerta_roja_activa
        +str motivo
        +str actualizado_en
    }

    class Calculadora72hService {
        +float LITROS_DIA = 3.0
        +int KCAL_DIA = 2000
        +calcular(adultos: int, ninos: int, ancianos: int, dias: int) dict
    }

    class CheckoutService {
        +procesar_pedido(carrito: list, datos_cliente: dict) Pedido
    }

    class AlertaRojaService {
        +esta_activa() bool
        +activar(motivo: str) void
        +desactivar() void
    }

    class CifradoService {
        +cifrar(texto: str) str
        +descifrar(token: str) str
    }

    class PdfResilienciaService {
        +generar_ficha(pedido: Pedido) bytes
    }

    Pedido "1" *-- "1..*" LineaPedido : contiene
    Producto "1" <-- "0..*" LineaPedido : referenciado en
    CheckoutService ..> AlertaRojaService : consulta
    CheckoutService ..> CifradoService : cifra RGPD
    CheckoutService ..> Pedido : crea
    CheckoutService ..> Producto : descuenta stock
    PdfResilienciaService ..> Pedido : documenta
```

---

## 3. Diagrama de Secuencia: Flujo de Checkout y Confirmación

```mermaid
sequenceDiagram
    actor U as Ciudadano / Comprador
    participant V as Vista / Ruta Flask
    participant CS as CheckoutService
    participant AR as AlertaRojaService
    participant DB as SQLite (ACID)
    participant CF as CifradoService
    participant PDF as PdfResilienciaService

    U->>V: Pulsa 'Confirmar Pedido' (carrito + datos envío)
    V->>CS: procesar_pedido(carrito, datos_cliente)
    CS->>AR: esta_activa()
    alt Alerta Roja Activa
        AR-->>CS: True
        CS-->>V: Lanza AlertaRojaActivaError
        V-->>U: Muestra aviso de stock congelado por Protección Civil
    else Alerta Roja Inactiva
        AR-->>CS: False
        CS->>DB: BEGIN IMMEDIATE (Transacción ACID)
        CS->>DB: Verificar stock de cada producto
        alt Stock Insuficiente
            DB-->>CS: stock < cantidad
            CS->>DB: ROLLBACK
            CS-->>V: Lanza StockInsuficienteError
            V-->>U: Muestra error de stock insuficiente
        else Stock Disponible
            CS->>CF: cifrar(email, telefono, direccion)
            CF-->>CS: datos_cifrados
            CS->>DB: INSERT Pedido + LineaPedido + UPDATE stock
            CS->>DB: COMMIT
            DB-->>CS: Pedido confirmado (id)
            CS-->>V: Devuelve Pedido
            V-->>U: Muestra confirmación y botón de descarga PDF
            U->>V: Solicita Ficha de Resiliencia PDF
            V->>PDF: generar_ficha(pedido)
            PDF-->>V: Bytes del PDF
            V-->>U: Descarga 'ficha_resiliencia_72h.pdf'
        end
    end
```

---

## 4. Checklist de Autocontrol UD3
* [x] Diagrama de Casos de Uso incluyendo relaciones <<include>> y <<extend>>.
* [x] Diagrama de Clases de Dominio con atributos, métodos, relaciones y cardinalidades.
* [x] Diagrama de Secuencia detallando las interacciones del flujo de checkout.
