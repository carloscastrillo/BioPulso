# Carcasa, alimentación y soporte de trampa

Consulta: 2026-10-29. Notas de investigación para BioPulso; dimensiones y presupuestos propuestos son decisiones de ingeniería pendientes de prototipo físico.

## ¿Qué carcasa puede permanecer en exterior?

### Takeaway
Para el primer dispositivo permanente, conviene una caja comercial de policarbonato estabilizado frente a UV, con junta y prensaestopas, más soporte y visera impresos. ASA es la opción de impresión preferida para sol; PETG sirve para un prototipo protegido. PLA queda para comprobar formas en interior.

### Cited Findings
- Prusa clasifica PLA como material de prototipos: pierde forma por encima de unos 60 °C y se degrada con UV; lo desaconseja para uso técnico exterior. Esos límites del material no son una temperatura operativa garantizada de una pieza impresa concreta. — [Prusa PLA](https://help.prusa3d.com/article/pla_2062)
- ASA tiene resistencia a UV y temperatura apropiada para exterior; Prusa informa resistencia térmica de hasta 93 °C. Su impresión tiene contracción y requiere controlar ambiente y ventilación. — [Prusa ASA](https://help.prusa3d.com/article/asa_1809)
- PETG ofrece buena adhesión entre capas, tenacidad y resistencia a humedad; Prusa lo considera apto para muchas aplicaciones exteriores por debajo de 80 °C. Esta descripción no certifica estanqueidad de una caja FDM ni resistencia UV indefinida. — [Prusa PETG](https://help.prusa3d.com/article/petg_2059)
- Hammond distingue versiones ABS de interior y policarbonato estabilizado UV de exterior en su serie 1554. Las cajas de policarbonato de la serie, con excepciones indicadas, están ensayadas IP66/67/68. Recomienda que el cliente ensaye la aplicación concreta. — [Hammond 1554](https://www.hammfg.com/electronics/small-case/plastic/1554)
- Bud ofrece respiraderos con membrana ePTFE que dejan pasar aire y bloquean agua; permiten compensar presión y reducir riesgos de condensación. Los productos concretos tienen sus propias clasificaciones IP. — [Bud respiraderos](https://www.budind.com/breathable-ip-rated-vents/)
- Añadir perforaciones puede comprometer la protección de una caja; las entradas necesitan prensaestopas y la elección de plástico debe incluir UV. — [Bud exterior](https://www.budind.com/outdoor/?load=true)
- Espressif recomienda una zona libre de al menos 15 mm alrededor de la antena dentro del producto y comprobar alcance real después de integrar la carcasa. — [Espressif diseño de antena](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/pcb-layout-design.html)

### Inferences
- Diseño recomendado: solo sondas enterradas; caja y antena sobre una estaca, por encima del suelo y de salpicaduras. Caja clara, visera blanca separada por aire, entradas por abajo y bucle de goteo en los cables. No cubrir con metal la antena. Estas son decisiones del proyecto, no prestaciones ya medidas.
- Para una cápsula íntegramente impresa: paredes de 2,4–3 mm, tapa atornillada, junta comercial de silicona, taladros de prensaestopa según el fabricante y soporte de PCB separado del fondo. Indicar «prototipo sin clasificación IP» incluso después de un ensayo doméstico.
- Mantener SHT31 exterior en abrigo ventilado; dentro de la caja mediría su microclima caliente, no el aire de la planta. La ventana de luz y la óptica necesitan evitar sombra de la visera; no confundir la protección de PCB con la exposición de un sensor.
- Conservar accesibilidad a USB, tornillos, junta y desecante. No enterrar caja, conectores ni batería. No sellar componentes que requieran contacto con aire o suelo.
- Presupuesto de diseño, no oferta verificada para España: caja comercial UV con junta 10–25 EUR; prensaestopas/juntas/tornillos 4–10 EUR; impresión soporte/visera 2–6 EUR de material. Una membrana comercial puede añadir 3–10 EUR o más. Comprobar vendedor, dimensiones, IVA y portes antes de comprar; estos importes no prueban que una referencia concreta esté disponible.

### Gaps
- No hay pieza impresa, ajuste físico, resistencia UV de un filamento/lote concreto ni prueba de estanqueidad. No asignar IP65/IP67 al conjunto BioPulso.
- Falta elegir la referencia comercial final según tamaño real de placa, cable y junta. El prensaestopa debe seleccionarse por diámetro del cable y espesor de pared, no solo por rosca M12/M16.
- Ensayo propuesto: ajuste en seco, inspección de juntas, lluvia simulada sin electrónica con papel indicador, ciclos de sol/sombra y registro de condensación, luego 7 días instrumentados y finalmente 30 días exterior. Registrar fecha, fotos y fallos. No sumergir ni usar un ensayo casero como certificación.

## ¿Cómo alimentarlo sin prometer autonomías irreales?

### Takeaway
La versión inicial debe usar 5 V por USB desde alimentación protegida; la batería y el solar requieren una segunda etapa con medida de consumo real. El consumo de un chip en deep sleep no representa el de una placa completa con cámara, regulador y sensores.

### Cited Findings
- La ficha de ESP32 da 10 µA en una modalidad de deep sleep del chip con temporizador y memoria RTC; también documenta otras modalidades con consumos distintos. Es un dato del circuito integrado, no un presupuesto de toda una placa de desarrollo. — [Espressif ESP32 datasheet](https://documentation.espressif.com/esp32_datasheet_en.html)
- Seeed publica para XIAO ESP32-S3 unos 14 µA de deep sleep y para la variante Sense unos 3 mA; su ejemplo de webcam por USB indica aproximadamente 140 mA medios y picos de 347 mA. Son cifras típicas de configuraciones del fabricante. La página advierte transición de cámaras OV3660 a OV5640 con autofocus; no asumir que todas las unidades contienen el mismo sensor. — [Seeed XIAO ESP32-S3](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/)
- El cargador solar Adafruit bq25185 dispone de power path, opción de termistor y salida LOAD que puede variar aproximadamente de 3,0 a 4,5 V; no es una salida regulada de 5 V. Se configura para la química y corriente correspondientes. — [Adafruit bq25185](https://learn.adafruit.com/adafruit-bq25185-usb-dc-solar-lithium-ion-polymer-charger?view=all)
- Adafruit recomienda supervisión térmica en proyectos exteriores/desatendidos para impedir carga con batería demasiado caliente o fría. — [Adafruit supervisión térmica](https://learn.adafruit.com/usb-dc-and-solar-lipoly-charger/using-the-charger)

### Inferences
- Base: fuente USB 5 V de calidad, con capacidad suficiente para picos y cable corto; solo baja tensión en el nodo. Adaptador de red en interior seco. Para jardín sin toma cercana, no improvisar red eléctrica: pasar a alimentación autónoma diseñada y ensayada.
- Separar cámara y nodo de suelo reduce coste y consumo donde no hay trampa. Fotografías periódicas diurnas en lugar de vídeo continuo; usar deep sleep y tiempos máximos de conexión para evitar agotar batería cuando falla Wi-Fi.
- Fórmula de estimación: I_media = suma(I_estado × segundos_estado) / segundos_ciclo. Autonomía ideal [h] = capacidad útil [mAh] / I_media [mA]. Medir en entrada de batería, incluir corriente en reposo del regulador, sensores, reconexión y pérdidas; aplicar margen por temperatura y envejecimiento.
- Ejemplo matemático únicamente: 2000 mAh útiles / 3 mA = 667 horas (~28 días), antes de capturas, Wi-Fi y demás consumos. No presentarlo como autonomía BioPulso. Una placa Sense que realmente duerma a 3 mA no se vuelve de meses o años por citar los 14 µA del modelo sin cámara.
- Para solar: batería protegida, cargador adecuado con power path y corte térmico, regulador compatible y fusible. No conectar panel directamente a 3V3/BAT ni conectar una celda de 4,2 V directamente al pin 3V3. El diseño específico queda pendiente de medida y componentes concretos.

### Gaps
- Sin hardware no se pueden verificar corriente pico/reposo, caída en cable, autonomía, arranque de powerbank ni rendimiento solar estacional.
- No se ha presupuestado un sistema solar validado. Un prototipo con powerbank puede apagarse al detectar poca carga; hay que probar su modo de baja corriente.

## ¿Cómo sujetar y fotografiar una trampa amarilla?

### Takeaway
Usar un soporte rígido con pinzas para una tarjeta sustituible y una cámara frontal fija, protegida por ventana óptica y visera. El objetivo inicial es estimar superficie ocupada y tendencia, no identificar especies o inferir automáticamente daños a la planta.

### Cited Findings
- UC IPM recomienda tarjetas amarillas, frecuentemente de 3 × 5 pulgadas o mayores, e inspección una o dos veces por semana; situarlas y ajustar altura según el cultivo. Las capturas reflejan adultos voladores y pueden incluir insectos beneficiosos o migrantes. Recomienda combinar trampas con inspección visual; una captura no demuestra necesidad de tratamiento. — [UC IPM trampas adhesivas](https://ipm.ucanr.edu/agriculture/floriculture-and-ornamental-nurseries/monitoring-with-sticky-traps/)
- Seeed documenta montaje de cámara, necesidad de PSRAM, pines reservados y autofocus específico de OV5640. OV2640/OV3660 son de foco fijo; el módulo recibido debe comprobarse. El streaming prolongado puede calentar mucho la placa. — [Seeed uso de cámara](https://wiki.seeedstudio.com/xiao_esp32s3_camera_usage/)
- La tienda del fabricante muestra XIAO ESP32-S3 Sense a 13,99 USD en el resultado de producto consultado; páginas de categorías muestran 13,90 USD. Esta discrepancia y moneda impiden tratarlo como precio final entregado en España. — [Seeed producto](https://www.seeedstudio.com/XIAO-ESP32S3-Sense-p-5639.html)

### Inferences
- Soporte parametrizable para tarjeta 100 × 150 mm, mordazas sobre bordes no adhesivos y brazo ajustable 200–400 mm como rango inicial de experimentación. La distancia definitiva depende del campo de visión y enfoque del módulo real; no prometer resolución a una distancia no medida.
- Mecánica: dos abrazaderas en una estaca de bambú/fibra, respaldo plano para que el viento no doble tarjeta, brazo con agujeros discretos de ajuste, ventana de vidrio/acrílico separada de la lente y sellada a una caja; placa y USB siempre detrás de la barrera de agua. No introducir electrónica desnuda bajo una simple visera.
- Añadir cuatro marcas de referencia fuera de la zona adhesiva, conservar imagen de tarjeta limpia y definir ROI que excluya pinzas/marcas/bordes. Si cambia tarjeta o posición, renovar referencia y poner a cero el historial de esa tarjeta.
- Fotografiar con luz estable, sin reflejos ni sombras proyectadas por cámara o brazo; verificar detalle con cuadrícula de 1 mm antes de usar insectos. Una cara fotografiada no mide automáticamente la cara trasera.
- La ocupación de píxeles oscuros es un indicador de suciedad/capturas visibles, no porcentaje de adhesivo funcional ni recuento exacto. Polvo, agua, hojas, brillos y oclusión requieren invalidar lecturas o revisión.
- Presupuesto inicial de cámara completa: 20–45 EUR estimados incluyendo placa económica, caja/ventana, cable y herrajes; no es cotización. Una XIAO con cámara AF comprada por separado puede superar ese rango; especificar revisión y lente antes de compra.

### Gaps
- Falta caracterizar enfoque a 200–400 mm, campo útil, reflejos de ventana y porcentaje mínimo detectable. Validar al menos tarjetas limpia, parcialmente cargada, llena, mojada y sombreada.
- No existe todavía juego etiquetado de fotos de campo ni error medido de ocupación/conteo. No afirmar que detecta mosquitos por especie ni que la trampa sea eficaz para cualquier plaga.
