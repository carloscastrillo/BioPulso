# Componentes y coste de BioPulso

Para comprar por cantidades y con enlaces directos, ver la
[lista de compra revisada el 30-10-2026](shopping-list.md). Esta lista recoge
precios concretos nuevos para DS18B20, SHT31 y BH1750; los rangos siguientes
siguen siendo planificación de arquitectura, no cotizaciones de compra cerradas.

Actualización: **29-10-2026**. Optimización por controladora compartida, conservando
las medidas individuales. Todos los rangos en EUR son estimaciones de materiales,
salvo los precios observados identificados. No hay compra ni cesta entregada cerrada.
Portes, herramientas, mano de obra y servicio de impresión aparte.

## 1. Núcleo para cuatro plantas próximas

El modo `sensor_hub` usa un ESP32 para cuatro sondas de humedad y cuatro DS18B20,
con una caja y una fuente. Cada planta mantiene su identidad y calibración. Ver
[cableado del hub](shared-hub.md). No representa un aparato Wi-Fi autónomo por planta.

### Elementos compartidos

| Elemento | Cantidad por grupo | EUR de planificación |
|---|---:|---:|
| ESP32 DevKit V1 WROOM clásico | 1 | 5,90 observado; reservar 6 |
| Caja con junta, espacio y entradas suficientes | 1 | 10–18 estimados |
| Fuente 5 V y cable de entrada, fuente en seco | 1 | 6–12 estimados |
| Placa, conexión común, entradas/fijación y soporte sencillo | lote | 5–12 estimados |
| **Subtotal compartido** | | **27–48** redondeado |

El presupuesto usa una caja funcional y pasos adecuados para todos los cables.
No se supone que una caja de 2 EUR o la cápsula individual admita automáticamente
el hub. Una caja más grande, protección UV, insertos multiorificio especiales o
alimentación exterior pueden superar estos rangos: cotizarlos con las piezas reales.
Una fuente existente válida reduce el gasto de compra, no su consumo ni desgaste.

### Elementos por planta

| Elemento | Económico, candidato a piloto | Humedad encapsulada, referencia SEN0308 |
|---|---:|---:|
| Sonda de humedad | 2,00 observado, V1.2 genérico | 16–23 estimados en EUR |
| DS18B20 encapsulado de tres hilos | 3–5 estimados | 3–5 estimados |
| Divisor 10 kΩ + 10 kΩ, 100 nF, pull-up 4,7 kΩ y conexión | 1,50–3 estimados | 1,50–3 estimados |
| Cable/fijación local adicional | 1–3 estimados | 1–3 estimados |
| **Subtotal por punto** | **7,50–13** | **21,50–34** |

No comprar el DS18B20 desnudo TO-92 para enterrarlo. Verificar pinout y calidad del
encapsulado. Las sondas genéricas de 2 EUR tienen electrónica/cantos expuestos: son
una vía de ensayo, no una alternativa exterior de duración equivalente demostrada.
El recubrimiento y protección que se pruebe puede alterar la calibración. No se
cuantifica su vida útil ni se promete una protección IP del montaje.

### Suma del núcleo

`Total = compartidos + número de plantas × coste de sondas por planta`.

| Núcleo completo | Grupo de 4 | Coste repartido por planta |
|---|---:|---:|
| Sondas genéricas, duración exterior pendiente | **57–100 EUR** | **14,25–25 EUR** |
| Humedad encapsulada SEN0308 | **113–184 EUR** | **28,25–46 EUR** |

Por ejemplo, el mínimo económico es `27 + 4 × 7,50 = 57 EUR`. El máximo es
`48 + 4 × 13 = 100 EUR`. No se han supuesto descuentos por volumen ni portes gratis.
Con dos plantas se reparte la infraestructura entre dos; no aplicar el coste medio
de cuatro. Plantas alejadas o requisitos de independencia necesitan otra placa/caja.

## 2. Funciones que se añaden al núcleo

| Función | Distribución | EUR adicionales estimados |
|---|---|---:|
| Aire: SHT31 y abrigo ventilado | Por microclima | 7–20 |
| Luz: BH1750 y ventana adecuada | Por exposición representativa | 3–7 |
| Estación de trampa: ESP32-CAM, caja/ventana, soporte, fuente y primeras tarjetas | Por trampa observada | 27–58 |
| Programador USB-UART de lógica 3,3 V o base compatible | Herramienta reutilizable | 3–8 |
| pH/EC manual: instrumento, patrones, almacenamiento y consumibles | Equipo de muestreo compartido | 40–120, sin cotización cerrada |
| **pH/EC automático de suelo** | Sensor físico donde se necesite la medida | **Sin presupuesto cerrado, integración pendiente** |

Compartir aire/luz solo cuando representa las condiciones de las plantas. Si hay
sol/sombra u otro microclima distinto, replicar ese módulo. Cada cámara actual
analiza una referencia/ROI y una escena; compartirla por zona no equivale a vigilar
varias trampas fuera del encuadre. Su alojamiento no tapa el adhesivo.

### Ejemplo con todas las funciones automáticas ya implementadas

Cuatro plantas cercanas, un microclima, una exposición y una trampa:

| Configuración | Suma por grupo | Reparto entre cuatro plantas |
|---|---:|---:|
| Núcleo económico + aire/luz + cámara + programador | **97–193 EUR** | **24,25–48,25 EUR** |
| Núcleo con humedad encapsulada + aire/luz + cámara + programador | **153–277 EUR** | **38,25–69,25 EUR** |

Estas sumas **no incluyen pH/EC automático ni análisis de nutrientes**. No se llaman
coste del alcance completo original. El registro manual actual no sustituye la
captura automática pedida. Reutilizar fuente/programador o compartir compras puede
reducir gasto, pero se resta únicamente lo que ya se tiene y sirve realmente.

## 3. Fuentes y estado de precios

Consultadas en esta revisión:

- [Electrohobby ESP32 DevKit V1 WROOM](https://www.electrohobby.es/138-esp32):
  5,90 EUR, IVA incluido, anunciado disponible. Es el ESP32 clásico; no sustituir
  por C3/S3 sin adaptar firmware y pines.
- [Electrónica Caballero, capacitivo V1.2](https://electronicacaballero.com/sensor-capacitivo-de-humedad-de-suelo-v12):
  2 EUR IVA incluido, anunciado en stock; el vendedor declara 3,3–5 V y salida
  0–3 V. Verificar revisión y medida real antes de conectar/calibrar.
- [DFRobot SEN0308](https://www.dfrobot.com/product-2054.html): 14,90 USD en fábrica,
  descuentos anunciados por cantidad; el precio no equivale a coste entregado en
  España. [Wiki técnica](https://wiki.dfrobot.com/sen0308/).
- [Farnell España](https://es.farnell.com/dfrobot/sen0308/sensor-humedad-suelo-anal-gico/dp/3769915)
  mostró 12,90 EUR sin IVA en la investigación inicial; el nuevo acceso agotó el
  tiempo de espera. Se conserva como referencia previa, no como precio actualizado
  confirmado. [Opencircuit](https://opencircuit.es/producto/gravity-analog-waterproof-capacitive-soil)
  mostró 23 EUR con IVA en la investigación inicial. Reconfirmar antes de comprar.
- [Ejemplos de cajas](https://faselectricidad.com/categoria-producto/cuadros-y-cajas/cajas-de-registro/superficie/)
  desde 2,46 EUR en la consulta anterior. Una caja barata concreta no se declara
  adecuada para UV, tamaño o todos los cables del hub sin revisar ficha y medidas.

Son tiendas distintas: no se agrupan sus precios como si no hubiera portes. Los
restantes importes son planificación, no ofertas verificadas para todas las piezas.

## 4. pH, EC y alcance pendiente

Se mantiene el objetivo de pH/EC automático. Para elegir una solución asequible
hacen falta referencia de medida, mantenimiento, alimentación, protección y coste
entregado. Una sonda de soluciones no se presupone apta para suelo permanente.

[SEN0604 de DFRobot](https://wiki.dfrobot.com/sen0604/) es un candidato RS485 de
humedad/temperatura/pH/EC, con alimentación 5–30 V e IP68 declarado. La ficha aporta
resolución de pH, pero no su exactitud; necesita validación independiente. El
controlador Modbus y su incorporación al contrato de medidas no están implementados.
El precio de catálogo previo de 69 USD no se toma como coste final instalado.

No sustituir un valor por planta por una única lectura química en otra maceta:
suelos y fertilización pueden ser diferentes. Un equipo de muestreo compartido
reduce coste de medidas puntuales, cambiando frecuencia y automatización. Esa
modalidad está disponible, pero no cumple el mismo requisito que pH continuo.

La riqueza del suelo no se deduce de EC ni de un NPK genérico sin validación. Para
nutrientes y fertilización, presupuestar el método de análisis adecuado. No asignar
una puntuación de vitalidad que el sistema no ha demostrado medir.

## 5. Construcción y compra

Comprar primero un grupo pequeño de banco, medir/calibrar, probar protección con
la caja vacía y completar el piloto exterior. Dimensionar fuente, cableado,
prensaestopas y número real de cámaras antes de cerrar una cesta. No se han
comprado piezas ni se ha validado la durabilidad de ningún conjunto físico.

Se mantienen los [STL editables y de referencia](../hardware/README.md) y el
[plan de pruebas físicas](field-validation.md). Minimizar precio no elimina juntas,
calibración, protección de las sondas o comprobación de que cada medida representa
la planta a la que se asigna.
