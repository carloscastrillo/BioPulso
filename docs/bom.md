# Lista de piezas y presupuesto

Fecha de consulta: 29-10-2026. No se ha realizado ninguna compra. Los importes en EUR son rangos para planificar, salvo donde se indica una tarifa observada; no incluyen portes, herramientas, impresión subcontratada ni posibles mínimos de pedido.

## Primera unidad recomendada

| Componente | Cantidad | EUR estimados | Selección y motivo |
|---|---:|---:|---|
| ESP32 DevKit con ESP32-WROOM-32/32E, USB | 1 | 8–15 | ADC1, Wi-Fi 2,4 GHz; comprar placa con esquema y pinout |
| DFRobot SEN0308 encapsulado | 1 | 16–23 | Humedad capacitiva, evita una PCB desnuda enterrada |
| DS18B20 encapsulado, tres hilos | 1 | 3–8 | Temperatura junto a raíces; comprobar proveedor/pinout |
| Resistencias 10 kΩ 1 % ×2, 4,7 kΩ ×1, 100 nF ×1, placa de soldar y conectores | lote | 3–6 | Divisor ADC, filtro y pull-up 1-Wire |
| Caja comercial policarbonato UV con junta, útil ≥90 ×65 ×35 mm | 1 | 10–18 | La caja terminada y perforada requiere comprobar sellado |
| Prensaestopas, tapones, tornillos, junta y bridas UV | lote | 3–7 | Ajustar al diámetro real de cables; más coste con entrada USB divisible |
| Soporte y visera impresos ASA/PETG | lote | 2–5 | Material estimado; bambú o fibra puede sustituir estaca impresa |
| Fuente USB 5 V y cable | 1 | 6–12 | Fuente en lugar seco; solo baja tensión en exterior |
| **Total nodo exterior base** | | **51–94** | Presupuesto completo de planificación |

Con fuente existente: **45–82 EUR**. Tres nodos base: **153–282 EUR**, antes de portes; compartir materiales/fuente puede bajar el coste, pero no se descuenta una economía de escala sin una cesta real. No hace falta cámara por planta.

El rango mecánico aquí desglosa caja, entradas y piezas impresas; es más conservador que el rango compacto de las notas iniciales de sensores. Una caja de marca premium, membrana de presión o fuente exterior certificada puede superar estos importes.

**Precios observados de la sonda:** DFRobot anuncia [SEN0308 a 14,90 USD](https://www.dfrobot.com/product-2054.html); [Farnell España](https://es.farnell.com/dfrobot/sen0308/sensor-humedad-suelo-anal-gico/dp/3769915) mostraba 12,90 EUR sin IVA (15,61 EUR aplicando 21 %, antes de portes) y disponibilidad bajo pedido; [Opencircuit](https://opencircuit.es/producto/gravity-analog-waterproof-capacitive-soil) mostraba 23 EUR con IVA ES. Reconfirmar precio y disponibilidad antes de comprar. No convertir el precio americano en coste entregado en España.

## Ampliaciones

| Módulo | Piezas | EUR adicionales estimados | Estado |
|---|---|---:|---|
| Aire | SHT31 a 3,3 V + abrigo ventilado | 7–20 | Soportado por nodo; un punto por microclima puede bastar |
| Luz | BH1750 a 3,3 V + ventana clara | 3–7 | Lux relativos, no PPFD ni DLI |
| Trampa | ESP32-CAM AI Thinker con OV2640 y PSRAM | 8–15 | Placa separada, comprobar revisión exacta |
| Programación de cámara | Adaptador USB-UART con lógica 3,3 V | 3–8 | Herramienta compartida, o placa ESP32-CAM-MB compatible |
| Cámara exterior | Caja con ventana óptica/junta + brazo y fijaciones | 10–23 | Debe mantener óptica enfocada y electrónica seca |
| Alimentación cámara | Fuente/cable 5 V | 6–12 | Capacidad ≥1 A propuesta para margen de arranque |
| Tarjetas amarillas | Paquete compatible con marco | 3–8 | Consumible; tamaño inicial 100 ×150 mm |

Una estación de trampa con alimentación y primer paquete: **27–58 EUR**, más USB-UART compartido **3–8 EUR**. Es una estimación del conjunto, no un precio verificado de todas las referencias. Cámara por grupo de plantas/trampa, no necesariamente por nodo de suelo. Alternativa XIAO ESP32-S3 Sense cambia placa, firmware, carcasa y enfoque; no es sustitución directa del diseño AI Thinker.

## pH, EC y riqueza del suelo

La versión económica registra muestreos manuales con un equipo calibrado compartido. No compra una sonda NPK genérica ni inventa nutrientes a partir de humedad o EC. Para empezar, reservar **40–120 EUR estimados** para medidores manuales apropiados, buffers, solución de conservación y consumibles, o solicitar análisis de suelo a un laboratorio local. El precio real depende del instrumento y del análisis; no se ha obtenido una cotización.

Referencias comparativas: [DFRobot SEN0161-V2](https://www.dfrobot.com/product-1782.html), pH de laboratorio, 39,50 USD; [DFR0300](https://www.dfrobot.com/product-1123.html), EC de laboratorio, 69,90 USD. Estos módulos no están incluidos en el cableado/firmware y no deben dejarse clavados permanentemente. DFR0300 tiene salida hasta 3,4 V y rango recomendado 1–15 mS/cm: puede ser inadecuado para extractos poco conductivos. No comprarlo solo por tener interfaz Arduino.

[SEN0604](https://wiki.dfrobot.com/sen0604/) es una vía experimental futura de humedad/temperatura/pH/EC RS485 (69 USD en catálogo). Necesita alimentación y transceptor, comparación contra referencia y controlador Modbus específico; **no está implementado**. Su resolución de pH no demuestra exactitud. Consultar el informe para límites y fuentes.

## Herramientas y consumibles compartidos

Multímetro, soldador, estaño, termorretráctil, cortador, destornilladores, calibres, cable USB de datos, termómetro de comparación, balanza de maceta opcional, impresora o servicio de impresión. Para carcasa: junta de silicona, tornillería inoxidable y bridas UV; evitar que silicona acética cure sobre circuitos. No se presupuestan batería ni solar: requieren cerrar antes el consumo real.

**Orden de compra recomendado:** una sola unidad de suelo → ensayo de banco → mecánica/lluvia → piloto exterior → una cámara → replicación. Validar la primera unidad evita multiplicar una sonda, placa o carcasa incompatible.
