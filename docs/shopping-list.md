# Lista de compra — cuatro plantas y una trampa

Revisada el **30-10-2026**. Para cuatro macetas cercanas, una controladora compartida,
un microclima, luz y una trampa vigilada. Los cables de las sondas llegan al hub;
no son cuatro aparatos Wi-Fi autónomos. No se ha comprado ni añadido nada a carritos.

## 1. Electrónica

| Marcar | Cantidad | Artículo exacto / especificación | Referencia de precio |
|---|---:|---|---:|
| ☐ | 1 | [ESP32 DevKit V1, WROOM-32, USB-C, 30 pines](https://www.electrohobby.es/esp32/448-esp32-devkit.html) | 5,90 EUR |
| ☐ | 4 | [Sensores capacitivos de humedad V1.2, analógicos](https://www.electrocomponentes.es/inicio/1761-sensor-capacitivo-de-humedad-en-suelo-anticorrosion-v12-riego-analogico.html) | 1,99 EUR/u; 7,96 EUR |
| ☐ | 4 | [Sondas DS18B20 encapsuladas, tres hilos](https://www.electrohobby.es/climaticos/142-sensor-temperatura-ds18b20-wp.html) | 1,98 EUR/u; 7,92 EUR |
| ☐ | 1 | [Módulo SHT31 I²C](https://www.electrocomponentes.es/temperatura/936-sht31-modulo-sensor-de-precision-para-temperatura-y-humedad-relativa-i2c.html), para aire | 4,99 EUR |
| ☐ | 1 | [BH1750 / GY-302 I²C](https://www.electrohobby.es/presencia/961-bh1750-gy-302.html), para luz | 2,45 EUR |
| ☐ | 1 | [ESP32-CAM con OV2640 y PSRAM, variante de 8 MB](https://www.olimex.com/Products/IoT/ESP32/ESP32-CAM/), pinout AI Thinker compatible | 12,95 EUR de catálogo; reservar 13–16 EUR según IVA/destino |
| ☐ | 1 | [Base programadora ESP32-CAM-MB, micro-USB](https://www.otronic.es/es/adaptador-programador-esp32-cam-micro-usb) | 2,20 EUR |

Los cinco primeros precios estaban anunciados con impuestos incluidos. El IVA
final de Olimex depende de la operación/destino: no se asume que el precio de
catálogo sea el entregado. Subtotal de estos componentes, reservando 13–16 EUR
para cámara: **44,42–47,42 EUR**, antes de portes y del material siguiente.

La ficha DS18B20 enlazada anuncia una resistencia de 4,7 kΩ por unidad: comprobar
al recibir antes de comprar otras cuatro. Los módulos deben incluir cabeceras o
añadir una tira de pines de 2,54 mm si vienen sin ellas. SHT31 y BH1750 se alimentan
a 3,3 V en este montaje. Confirmar PSRAM y revisión de la cámara al pedir.

### Sonda de humedad: elección de piloto o exterior

La opción de 1,99 EUR permite empezar barato con el prototipo, pero tiene electrónica
expuesta: su duración exterior no está comprobada. No enterrar su cabeza electrónica
ni dejar conectores expuestos. La protección añadida debe ensayarse y recalibrarse.

Para un montaje exterior más protegido, sustituir esas cuatro sondas por cuatro
[DFRobot SEN0308 encapsuladas](https://www.dfrobot.com/product-2054.html), sin comprar
ambas variantes a la vez. Reservar **16–23 EUR/u** como estimación de compra europea;
el fabricante muestra 14,90 USD, que no incluye por sí solo el coste entregado en
España. El cambio añade aproximadamente **56–84 EUR** al conjunto frente al piloto.
Ninguna opción constituye una validación física ya realizada.

## 2. Conexiones y montaje

Las cantidades eléctricas mínimas corresponden a cuatro puntos. Comprar paquetes
pequeños de resistencias/condensadores si cuestan menos que unidades sueltas.

| Marcar | Cantidad | Material |
|---|---:|---|
| ☐ | 8 | Resistencias **10 kΩ, 1 %, 1/4 W**, para cuatro divisores; un paquete de 10 sirve |
| ☐ | 4 | Resistencias **4,7 kΩ, 1/4 W**, si no vienen con las sondas DS18B20 |
| ☐ | 4 | Condensadores cerámicos **100 nF (104)**, uno por entrada de humedad |
| ☐ | 1 | Placa perforada de soldar, aprox. **5 × 7 cm**, para divisores y distribución |
| ☐ | 1 lote | Cables Dupont macho-hembra y hembra-hembra para pruebas cortas; 40 unidades bastan para arrancar |
| ☐ | 1 lote | Borneras/conectores de 2,54 mm o 3,5 mm y tira de pines si los módulos no la incluyen |
| ☐ | Hasta 5 m | Cable redondo de señal, 3–4 conductores, aprox. **0,14–0,25 mm²**, solo para conexiones locales necesarias |
| ☐ | 2 | Cables USB **de datos**: USB-C para el hub y micro-USB para la base de cámara |
| ☐ | 2 | Fuentes USB reguladas **5 V / 2 A**, una por equipo; reutilizar las que ya tengas si son adecuadas |
| ☐ | 1 lote | Termorretráctil, bridas resistentes a UV, tornillería inoxidable M3 y separadores |

La reserva inicial para pasivos, placa, conectores, cables, fuentes y fijaciones es
**25–45 EUR estimados**. No corresponde a precios de una cesta cerrada. La longitud
extra depende de tu disposición real: empezar con cables originales y no comprar
tiradas largas de señal analógica sin comprobar ruido y caída de tensión.

## 3. Protección exterior, luz y trampa

| Marcar | Cantidad | Material |
|---|---:|---|
| ☐ | 1 | Caja con junta para hub, tamaño inicial **150 × 110 × 70 mm**; comprobar medidas interiores y espacio para todas las entradas |
| ☐ | 1 | Caja para cámara con **ventana transparente plana** y junta; tamaño inicial **100 × 70 × 50 mm** si aloja placa/base/cable reales |
| ☐ | Hasta 12 | Prensaestopas con junta/tapones, elegidos por diámetro del cable; PG7/M12 para señales son candidatos, el USB puede necesitar un paso divisible mayor |
| ☐ | 1 | Abrigo ventilado para SHT31, protegido de lluvia/sol directo |
| ☐ | 1 | Ventana transparente pequeña para BH1750, sin tapa opaca ni sombra del soporte |
| ☐ | 1 paquete | Tarjetas amarillas adhesivas **100 × 150 mm**, compatibles con el marco inicial |
| ☐ | 1 | Referencia gris mate con cuatro marcas de contraste, fuera del área adhesiva |
| ☐ | 1 conjunto | Visera, marco de tarjeta y soporte rígido de cámara; imprimir en ASA o PETG protegido, o reutilizar soportes apropiados |

Reserva para este bloque: **25–45 EUR estimados**. Una caja UV de marca, muchos pasos
especiales o impresión contratada puede superar esa reserva: ajustar con una cesta
real antes de pagar. No se da por certificado el conjunto al perforar una caja.

No comprar doce prensaestopas iguales sin comprobar cables: hay ocho cables de
sondas, alimentación del hub, salida ambiental y alimentación de cámara, según el
montaje. Los cables USB moldeados pueden requerir pasos divisibles. Un prensaestopa
para un cable redondo no sella automáticamente varios hilos sueltos. Tapar las
entradas sin usar. Las dimensiones propuestas son envolventes iniciales, no un plano
comprobado de los productos enlazados.

Las fuentes permanecen en lugar seco; al equipo exterior llega baja tensión. El
SHT31 necesita ventilación, el BH1750 luz y la cámara una ventana, por lo que no se
encierran todos bajo la misma tapa opaca. Se pueden fabricar abrigo y viseras con
material disponible, manteniendo estas funciones.

## 4. Total orientativo

| Conjunto para cuatro plantas + ambiente/luz + una trampa | Total materiales |
|---|---:|
| Piloto con sondas capacitivas genéricas | **95–140 EUR** redondeados |
| Con cuatro SEN0308 encapsuladas | **150–225 EUR** redondeados |

La primera suma parte de `44,42–47,42 + 25–45 + 25–45 = 94,42–137,42 EUR`.
La alternativa encapsulada añade unos 56–84 EUR. Los totales **no incluyen portes,
herramientas, mano de obra, impresión contratada ni pH/EC automático**. No son
100 EUR por cada planta. No sumar ambos tipos de sondas de humedad.

Los proveedores enlazados son referencias, no una orden de hacer cuatro pedidos:
agrupar piezas y comparar coste final con portes antes de pagar. Comprar cámara y
programador juntos suele evitar un envío desproporcionado por una pieza de 2,20 EUR.
El stock y los precios pueden variar; confirmar la referencia exacta al finalizar.

## 5. Herramientas y lo que no conviene comprar todavía

Si no las tienes: soldador con estaño, multímetro, destornilladores y cortador de
cable. Una protoboard de 830 puntos es útil para la mesa, pero no se deja como
conexión definitiva a la intemperie. Herramientas y calibración no están incluidas
en los totales de materiales.

**pH/EC automático sigue pendiente de seleccionar e integrar.** No comprar ahora
una sonda NPK genérica ni una sonda de pH para líquidos suponiendo que sirven
enterradas de forma continua. Esta lista cubre las funciones con firmware actual;
el registro manual de pH/EC no sustituye la medición automática solicitada.

No comprar Raspberry Pi, baterías, paneles solares, pantallas ni tarjetas microSD
para esta revisión: no se necesitan para su flujo actual. El servidor puede probarse
en el PC. No se ha modificado ni presupuestado la PS4.

La lista es para macetas próximas y una trampa. Si se necesitan cuatro dispositivos
inalámbricos independientes, cambian cantidades de placas, fuentes y cajas. Para
montar, seguir [hub](shared-hub.md), [cámara](trap-camera.md) y [validación física](field-validation.md).
