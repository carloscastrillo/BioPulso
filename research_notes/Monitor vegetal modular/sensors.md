# Sensores y límites de medida de BioPulso

Consulta: 29 de octubre de 2026. Alcance: selección eléctrica y metrológica; ningún sensor físico se ha probado. Los precios son capturas orientativas, no ofertas de compra. Las propuestas de ingeniería se distinguen de las especificaciones del fabricante.

## ¿Qué conviene medir y con qué componentes?

### Takeaway
El nodo económico debe medir humedad relativa del sustrato y temperatura radicular; luz y temperatura/humedad del aire son ampliaciones útiles. El nombre de la especie se introduce manualmente y los umbrales se ajustan al sustrato y a la planta: estos sensores no identifican especies ni diagnostican salud por sí solos.

### Cited Findings
- **Humedad: DFRobot SEN0308**, capacitivo encapsulado, alimentación 3,3–5,5 V, salida analógica 0–2,9 V según wiki; rojo VCC, negro GND, amarillo señal. Dimensiones 175 × 30 mm. La ficha comercial indica salida 0–3 V y cable 1,5 m. La misma página mezcla el término IP65 con la afirmación comercial de sumersión: no equivalen a una certificación de inmersión continua del conjunto BioPulso. [Wiki SEN0308](https://wiki.dfrobot.com/sen0308/), [Ficha fabricante](https://www.dfrobot.com/product-2054.html).
- **Temperatura radicular: DS18B20**, componente digital 1-Wire: alimentación 3–5,5 V, error especificado ±0,5 °C entre −10 y +85 °C; conversión de 12 bits puede tardar 750 ms. El datasheet del chip no certifica la estanqueidad del encapsulado metálico que venda un tercero. Usar versión de tres conductores con alimentación propia y resistencia de pull-up, no alimentación parásita para el prototipo. [Analog Devices, datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf).
- **Aire: SHT31-DIS**: I²C, alimentación 2,15–5,5 V, exactitud típica ±2 %RH y ±0,2 °C en el rango de temperatura indicado por fabricante; dispone de CRC y direcciones seleccionables. La humedad que observa depende de su exposición al aire y la respuesta térmica del montaje. [Sensirion SHT3x-DIS, versión 7](https://admin.sensirion.com/media/documents/213E6A3B/63A5A569/Datasheet_SHT3x_DIS.pdf). La placa Adafruit con filtro PTFE usa 0x44/0x45. [Adafruit 2857](https://www.adafruit.com/product/2857).
- **Luz: BH1750FVI**, chip ROHM de 2,4–3,6 V, mide iluminancia; su documento declara variación ±20 % y rango ampliable mediante tiempo de medida. El PDF original de ROHM está reflejado por un fabricante de módulos; el enlace antiguo de ROHM no fue accesible al abrirlo. [Datasheet ROHM alojado en Elecrow](https://www.elecrow.com/wiki/image/4/40/BH1750FVI.pdf). La iluminancia humana no equivale a radiación fotosintética: para plantas importan PPFD y el espectro. [UMN Extension](https://extension.umn.edu/garden-and-home/yard-and-garden/gardening-in-minnesota/lighting-for-indoor-plants).
- **Controlador de referencia: ESP32-DevKitC-32E**, con GPIO34 ADC1_CH6, GPIO21/22 disponibles para I²C y GPIO4 disponible para 1-Wire. No conectar a los pines reservados para flash; alimentar por una sola vía entre USB, entrada 5 V y entrada 3V3. [Espressif DevKitC V4](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html).
- En el ESP32 clásico ADC2 se comparte con Wi-Fi: usar ADC1 para humedad. Su ADC tiene calibración y rangos efectivos dependientes de atenuación; la precisión empeora por encima de aproximadamente 2450 mV en la configuración documentada. [Espressif ADC](https://docs.espressif.com/projects/esp-idf/en/v4.4.6/esp32/api-reference/peripherals/adc.html), [ESP32-WROOM datasheet](https://documentation.espressif.com/esp32-wroom-32_datasheet_en.html).
- Adafruit advierte que su sensor capacitivo económico no entrega VWC automáticamente y que una conversión a contenido volumétrico requiere una referencia y no queda garantizada. No es una validación directa del SEN0308, pero muestra por qué una escala arbitraria no debe etiquetarse como porcentaje volumétrico. [Guía del fabricante](https://cdn-learn.adafruit.com/downloads/pdf/adafruit-stemma-soil-sensor-i2c-capacitive-moisture-sensor.pdf).

### Inferences
- **Cableado propuesto, no medido:** SEN0308 a 3V3/GND; señal → resistencia 10 kΩ → GPIO34; GPIO34 → 10 kΩ → GND; condensador 100 nF desde GPIO34 a GND. El divisor 1:1 limita 3 V a 1,5 V y aleja la lectura del extremo superior del ADC. Calibrar después de montar el divisor. Emplear resistencias 1 % y verificar con multímetro que tensión y pin coinciden antes de alimentar.
- DS18B20 a 3V3/GND, DQ GPIO4 y pull-up de 4,7 kΩ a 3V3. SHT31 y BH1750 a 3V3/GND, SDA GPIO21 y SCL GPIO22. Revisar los pull-ups reales de los módulos: nunca deben elevar el bus a 5 V. Mantener el bus I²C corto dentro del montaje; no extenderlo por toda la huerta.
- SHT31 necesita abrigo ventilado, separado del calor del ESP32 y del sol directo, con protección frente a agua líquida; encerrarlo herméticamente daría la humedad de la caja. BH1750 necesita una ventana óptica cuya atenuación y sombras se caractericen. No usar una carcasa opaca sobre el sensor de luz.
- Calibración de humedad: guardar por dispositivo y sustrato `dry_raw` en sustrato seco de referencia y `wet_raw` en el mismo sustrato tras riego abundante y drenaje estable. Mediana de al menos 15 muestras estables por punto. Calcular `100 * (dry_raw - raw) / (dry_raw - wet_raw)`. Llamarlo **índice de humedad del sustrato 0–100**, nunca VWC. Conservar la señal original, calibración, fecha y lecturas fuera de rango; rechazar puntos iguales o demasiado próximos. El punto húmedo drenado representa una referencia de manejo, no 100 % agua ni necesariamente capacidad de campo científicamente medida.
- Umbrales de alerta se obtienen siguiendo varios ciclos de riego de esa planta/sustrato. Son orientaciones configurables; ni “cualquier planta” ni un perfil de especie permiten un umbral universal. Mostrar estado desconocido cuando faltan calibración, datos recientes o la identificación manual.
- Luz en lux permite comparar exposición y horas iluminadas. No convertir automáticamente lux a PPFD/DLI sin calibración y espectro. Marcar saturación; no confundir el máximo del sensor con el valor real del sol.
- Para una primera unidad alimentada por cable se evita prometer autonomía. El consumo real del DevKit, regulador, LED, sensores y reconexión Wi-Fi debe medirse antes de dimensionar batería/solar. Deep sleep del chip no prueba consumo bajo del producto ensamblado.

### Gaps
- No hay ensayos propios de repetibilidad del SEN0308 por textura, salinidad, compactación o envejecimiento; tampoco se midió consumo ni protección de los DS18B20 encapsulados de un proveedor concreto.
- Falta validar en banco el divisor propuesto y el tiempo de estabilización de la salida del sensor. Debe probarse alimentación 3,3 V con su cable real.
- No se dispone de catálogo validado para todas las plantas. Los perfiles iniciales deben identificarse como ejemplos de configuración, con fecha y contexto agronómico.

## ¿Cómo tratar pH, conductividad, nutrientes y vitalidad sin resultados engañosos?

### Takeaway
pH y EC son útiles, pero la opción barata defendible es registrar mediciones periódicas de muestras con instrumentos calibrados. EC mide sales, no NPK; “vitalidad” debe expresarse como observaciones y alertas explicables, no como un diagnóstico fisiológico obtenido de una sonda.

### Cited Findings
- DFRobot **SEN0161-V2** es un medidor de pH para soluciones, de laboratorio e intermitente: 3,3–5,5 V, salida 0–3 V, especificación ±0,1 pH a 25 °C, calibración con buffers 4 y 7. El propio fabricante advierte deriva en mediciones prolongadas y remite a otra línea industrial para uso continuo. No es una sonda destinada a quedar clavada en tierra. [Fabricante](https://www.dfrobot.com/product-1782.html).
- DFRobot **DFR0300** es un medidor EC de soluciones de laboratorio, con rango recomendado 1–15 mS/cm, exactitud ±5 %FS y salida hasta **3,4 V**. No conectar directamente esa salida a un ADC de 3,3 V. Incluye calibración de 1413 µS/cm y 12,88 mS/cm, requiere temperatura de la muestra para compensación y no recomienda inmersión prolongada. Su rango recomendado no lo convierte en buena opción para extractos de suelo de conductividad muy baja. [Fabricante](https://www.dfrobot.com/product-1123.html).
- El medidor industrial **SEN0451** de EC para soluciones cuesta mucho más y está especificado para inmersión 24/7; no debe confundirse esa aptitud con aptitud para clavarlo en cualquier tierra. [Producto](https://www.dfrobot.com/product-2565.html), [Wiki](https://wiki.dfrobot.com/sen0451/).
- El pH directo en suelo requiere electrodo específico, preparación de un agujero, humedad adecuada y cuidado frente a piedras; Hanna recomienda preparación de suspensión para mejores resultados en su procedimiento. [Manual HI99121](https://www.hannainst.com/hubfs/product-manuals/MAN99121N_05_19.pdf). El electrodo se almacena en solución de conservación, no seco ni en agua destilada. [Hanna mantenimiento](https://knowledge.hannainst.com/en/knowledge/ph-maintenance-troubleshooting-what-should-i-store-my-ph-electrode-in).
- EC indica sales disueltas y no identifica qué sales existen; hace falta otro análisis para distinguir fertilizante de otras fuentes salinas. [UF/IFAS manual, resultado indexado; apertura redirigió en bucle](https://ask.ifas.ufl.edu/publication/SS118). La interpretación depende del método, por ejemplo extracto 1:2 frente a pasta saturada. [Penn State Extension, texto indexado; apertura 405](https://extension.psu.edu/saline-soils-and-plant-growth).
- CGIAR evaluó sensores NPK económicos en Guatemala y Colombia; el resumen informa fuerte dependencia de humedad y precisión insuficiente para recomendar su uso en decisiones precisas de fertilización. Esto no demuestra que todo sensor NPK sea inválido, pero sí impide aceptar números de un producto genérico sin validación. [CGIAR, informe 15-11-2025; resumen indexado, apertura 429](https://cgspace.cgiar.org/items/66e9e012-8409-46dc-918e-af0883333d74).
- Un análisis de laboratorio aporta textura, pH, materia orgánica y nutrientes, y orienta la fertilización. [UMN Extension](https://extension.umn.edu/garden-and-home/yard-and-garden/gardening-in-minnesota/soil-testing-for-lawns-and-gardens).
- Existe una ampliación enterrable asequible **SEN0604**, RS485, 5–30 V, humedad/temperatura/pH/EC, IP68 anunciado, pH 3–9 con resolución 0,1, EC 0–20000 µS/cm. La wiki no publica exactitud de pH; resolución no equivale a exactitud. EC declara ±3 %FS hasta 10000 µS/cm y ±5 %FS por encima. [Wiki fabricante](https://wiki.dfrobot.com/sen0604/).

### Inferences
- Implementar desde el principio el registro manual de `ph`, `ec_ms_cm`, `sample_method`, `sample_temperature_c`, `measured_at`, instrumento y última calibración; presentar estos datos como muestreo puntual, no telemetría continua. No comparar EC de diferentes métodos ni interpretar el dato sin método. Para el prototipo se propone elegir un único procedimiento escrito de extracto y conservarlo; elegir un medidor EC cuyo rango y resolución cubran los extractos esperados, no comprar DFR0300 solo por ser de Arduino.
- Aceptar valores nulos para pH y nutrientes. No calcular N, P o K a partir de EC. “Riqueza del suelo” se descompone en pH, salinidad, análisis de nutrientes/materia orgánica y notas de fertilización.
- “Vitalidad” inicial: lista de factores observados — humedad baja/alta respecto a calibración, temperaturas extremas, exposición lumínica, persistencia y evolución — con severidad y motivos. Una planta puede enfermar con todos estos parámetros normales. Añadir fotos y observaciones manuales es útil, pero un diagnóstico automático requeriría validación independiente.
- SEN0604 puede ser módulo experimental para quien quiera pH/EC continuos, con comparación periódica frente a un método de referencia antes de activar alertas agronómicas. Requiere transceptor RS485 con lógica 3,3 V, alimentación independiente compatible, y firmware Modbus verificado con el mapa de registros real. No conectar A/B directamente al ESP32. No inventar registros ni exactitud de pH ausentes.
- Prueba de aceptación para pH: verificar buffers nuevos de 4 y 7 después de calibrar, registrar error y repetibilidad. Para EC: estándar apropiado al rango de uso, temperatura estabilizada, comparar con equipo conocido y comprobar conversión µS/cm↔mS/cm (1000 µS/cm = 1 mS/cm). Los objetivos de tolerancia deben definirse a partir del instrumento adquirido y del método, no de resolución de pantalla.

### Gaps
- No se han comprado ni comparado los modelos propuestos. No hay evidencia propia para afirmar que SEN0604 mida pH con exactitud agronómica suficiente.
- No se afirma haber leído los 14 folios del informe CGIAR: se verificó su resumen institucional indexado; la descarga directa quedó limitada por HTTP 429.
- No se encontró una definición medible y universal de “vitalidad” derivada solo de estos sensores.

## ¿Qué presupuesto y comprobaciones hacen viable el primer prototipo?

### Takeaway
Priorizar una unidad fiable y ampliable; un precio muy bajo con sondas expuestas se puede pagar en corrosión y lecturas engañosas. El presupuesto siguiente separa precios observados de estimaciones de planificación y no incluye compras efectuadas.

### Cited Findings
- SEN0308: **14,90 USD** en fabricante; Farnell España mostraba **12,90 EUR sin IVA**, disponibilidad bajo pedido y entrega mostrada que debe reconfirmarse; Opencircuit **23 EUR con IVA ES**, envío anunciado desde 12,50 EUR. No convertir el precio americano en precio final español. [DFRobot](https://www.dfrobot.com/product-2054.html), [Farnell España](https://es.farnell.com/dfrobot/sen0308/sensor-humedad-suelo-anal-gico/dp/3769915), [Opencircuit](https://opencircuit.es/producto/gravity-analog-waterproof-capacitive-soil).
- SHT31 Adafruit 2857: **13,95 USD**, tarifa observada, sin convertir ni añadir impuestos/envío. [Adafruit](https://www.adafruit.com/product/2857).
- SEN0161-V2 pH: **39,50 USD**; DFR0300 EC: **69,90 USD**; SEN0451 EC industrial: **199 USD**. [pH](https://www.dfrobot.com/product-1782.html), [EC laboratorio](https://www.dfrobot.com/product-1123.html), [EC industrial](https://www.dfrobot.com/product-2565.html).
- SEN0604: **69 USD** según catálogo oficial; SEN0601 solo humedad/temperatura/EC **39 USD**, SEN0605 NPK **59 USD**. Estos precios no validan la exactitud de las medidas. [Catálogo DFRobot](https://www.dfrobot.com/category-322.html).

### Inferences
Estimación de planificación por unidad, pendiente de cesta final con proveedores y portes:

| Pieza | Cantidad | Presupuesto EUR | Estado |
|---|---:|---:|---|
| ESP32 DevKit con ESP32-WROOM-32E | 1 | 8–15 | Estimación, elegir placa y medidas antes de imprimir |
| SEN0308 | 1 | 16–23 | Rango apoyado por precios observados, IVA/portes aparte según proveedor |
| DS18B20 encapsulado de proveedor trazable | 1 | 3–8 | Estimación; verificar encapsulado y pinout |
| Divisor 10k/10k, pull-up 4k7, 100 nF, placa de soldar y conectores | 1 lote | 3–6 | Estimación |
| Caja, prensaestopas, junta, tornillería y soporte | 1 lote | 10–18 | Estimación; revisar diseño mecánico |
| Fuente USB 5 V y cable apropiado | 1 | 6–12 | Estimación; puede reutilizarse fuente disponible |
| SHT31 con abrigo, opcional | 1 | 7–20 | Estimación; placa original puede superar el mínimo |
| BH1750 con ventana, opcional | 1 | 3–7 | Estimación |

- Nodo base por cable completo: aproximadamente **46–82 EUR**, sin herramientas ni portes. Con fuente reutilizada, aproximadamente **40–70 EUR**. El coste al replicar disminuye si se comparten fuente, materiales y sensores de aire por zona; no hace falta SHT31 por maceta si comparten microclima.
- Prototipo muy barato con capacitivo sin encapsular puede servir en mesa, pero no se recomienda como solución permanente enterrada exterior. Una única estación de pH/EC compartida evita repetir esos costes por planta.
- Plan físico: (1) comprobar cortos, polaridad y 3V3 con multímetro; (2) probar cada sensor en mesa; (3) calibrar humedad en sustrato de destino; (4) comparar temperatura con termómetro de referencia; (5) ejecutar tres ciclos mojado-secado y anotar masa de maceta/lectura para comprobar monotonicidad; (6) registrar desconexión, error CRC, saturación y ausencia de Wi-Fi; (7) exponer caja vacía a lluvia simulada antes de electrónica; (8) ensayo exterior supervisado 7–14 días; (9) medir consumo en actividad, reconexión y reposo antes de batería/solar. Son pruebas propuestas, aún no ejecutadas.
- Criterios de paso propuestos: ninguna tensión fuera de especificación; fallos de sensor siempre visibles y sin ceros fingidos; repetibilidad y tendencia documentadas para el sustrato; señal válida después del riego; electrónica seca sin condensación acumulada; datos con edad y estado de calibración; no declarar grado IP del producto sin ensayo conforme.

### Gaps
- No hay precio final cerrado de ESP32, DS18B20, módulos genéricos, caja y portes a domicilio; el rango total es una estimación, no un presupuesto comercial verificado.
- No hay hardware en esta sesión, así que no hay resultados reales de montaje, calibración, duración de batería o resistencia exterior. Son puertas de validación pendientes para la siguiente fase física.
