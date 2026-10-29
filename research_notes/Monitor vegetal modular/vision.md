# Cámara de trampa y reconocimiento de planta

Investigación verificada el 29 de octubre de 2026. Las propuestas de algoritmo, umbrales y presupuesto que siguen son decisiones de ingeniería para validar, no resultados medidos en un prototipo.

## ¿Qué cámara y montaje permiten una versión económica?

### Takeaway

Usar una ESP32-CAM AI Thinker con PSRAM como nodo opcional independiente. Mandar fotografías JPEG puntuales al servidor y analizar allí; la placa de sensores de suelo no necesita cámara ni compartir sus pines.

### Cited Findings

- El controlador oficial `esp32-camera` soporta ESP32/ESP32-S2/ESP32-S3 y OV2640. Espressif recomienda JPEG cuando hay Wi-Fi; por encima de CIF se necesita PSRAM, y un único frame buffer permite adquisición controlada. El driver se incluye en Arduino ESP32. — [Controlador oficial Espressif](https://github.com/espressif/esp32-camera)
- Pinout AI Thinker del ejemplo oficial: PWDN=32, RESET=-1, XCLK=0, SCCB SDA=26, SCL=27; D0..D7=5,18,19,21,36,39,34,35; VSYNC=25, HREF=23, PCLK=22; LED=4. — [camera_pins.h oficial](https://github.com/espressif/arduino-esp32/blob/master/libraries/ESP32/examples/Camera/CameraWebServer/camera_pins.h)
- La ficha original de Ai-Thinker incluye entrada 5V, GND, UART y GPIO0; el enlace histórico del fabricante ahora redirige al índice de documentación, por lo que hay que verificar revisión de placa antes de comprar. — [Ficha Ai-Thinker conservada por LCSC](https://datasheet.lcsc.com/lcsc/Ai-Thinker-ESP32-CAM-C277946.pdf), [enlace histórico](https://docs.ai-thinker.com/esp32-cam)
- Alternativa compacta: XIAO ESP32-S3 Sense. Seeed documenta transición de OV2640 a OV3660 y ahora OV5640 con autofocus; pueden coexistir lotes. La variante de cámara concreta debe comprobarse, no inferirse del nombre comercial. — [Seeed, inicio y revisiones](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/)

### Inferences

- Decisión: ESP32-CAM con OV2640, JPEG SVGA/UXGA según PSRAM real, un buffer, fotografía cada 2–6 horas de día; descartar primeros fotogramas mientras converge exposición. Es una política del proyecto, no una frecuencia agronómica certificada.
- Programar con base USB compatible ESP32-CAM-MB o USB-UART con lógica 3,3V. Alimentar placa por su entrada 5V regulada, nunca introducir 5V en GPIO. GPIO0 a GND solo durante flasheo, retirar después. Evitar doble alimentación simultánea.
- Presupuesto orientativo: cámara 7–15 EUR, programador 3–6 EUR compartido, caja/ventana/soporte 5–12 EUR. No se ha verificado un carrito ni IVA/transporte; no presentar estos rangos como cotización.
- Cámara y trampa solidarias al mismo soporte: tarjeta plana reemplazable, cuatro marcas visibles fuera del adhesivo y una zona gris/blanca de referencia. Proteger lente con ventana plana transparente y visera; mantener zona de adhesivo accesible a insectos.
- Distancia inicial propuesta 15–25 cm; ajustar con la cámara real para que la tarjeta ocupe buena parte de imagen y un punto de 1 mm sea distinguible. No dar por certificado enfoque a esa distancia: muchas lentes OV2640 son de foco fijo.
- Separar el fotonodo del nodo enterrable reduce coste por planta: un nodo de trampa puede atender una zona y enlazarse con varios nodos de suelo.

### Gaps

- Sin placa ni tarjeta físicas, no se pueden validar enfoque, alimentación, reflejos, resolución de insectos pequeños ni estabilidad del soporte.
- No se ha verificado disponibilidad/precio de una revisión concreta AI Thinker en España. La documentación oficial de pinout sí se ha comprobado.
- No asumir funcionamiento de PS4/Linux: diseñar contra HTTP y un servidor Linux ordinario; migración a la PS4 es otro trabajo.

## ¿Qué debe medir la visión y cómo evitar lecturas engañosas?

### Takeaway

El resultado defendible de la primera versión es ocupación visual de una cara de la tarjeta respecto a su estado limpio, con indicador de calidad. Una región oscura puede ser insecto, tierra, sombra o agua; no equivale automáticamente a un insecto ni a una plaga.

### Cited Findings

- Las trampas amarillas permiten seguir tendencias de adultos voladores; también capturan especies inofensivas o beneficiosas. La guía UC IPM recomienda inspección de plantas junto al trampeo, registrar identificación/localización y reemplazar tarjetas demasiado sucias. Las capturas acumuladas y los cambios de tarjeta deben distinguirse. — [UC IPM, Monitoring with Sticky Traps](https://ipm.ucanr.edu/agriculture/floriculture-and-ornamental-nurseries/monitoring-with-sticky-traps/)
- OpenCV ofrece conversión de color y `inRange` para segmentar por intervalos HSV. Esto identifica rangos de color, no categorías biológicas. — [Tutorial oficial HSV/inRange](https://docs.opencv.org/4.13.0/da/d97/tutorial_threshold_inRange.html)
- `getPerspectiveTransform` calcula la transformación de cuatro pares de puntos; `warpPerspective` permite rectificar un cuadrilátero fotografiado a coordenadas estables. — [Transformaciones geométricas OpenCV](https://docs.opencv.org/4.13.0/da/d54/group__imgproc__transform.html)
- `connectedComponentsWithStats` devuelve regiones conectadas y estadísticas de área. Los componentes son regiones de píxeles; su cantidad no es un conteo de animales. — [Análisis estructural OpenCV](https://docs.opencv.org/4.13.0/d3/dc0/group__imgproc__shape.html)

### Inferences

Propuesta de implementación determinista, verificable con fixtures:

1. Registrar `trap_id`, `baseline_id`, fecha de tarjeta nueva y fotografía limpia. Reemplazo de tarjeta => nueva baseline; jamás seguir acumulando la anterior.
2. Calibrar cuatro esquinas en orden TL, TR, BR, BL y región analizada sin pinzas, marcas, textos ni borde. Rechazar coordenadas fuera de imagen, cuadriláteros degenerados y áreas demasiado pequeñas.
3. Rectificar baseline y captura a tamaño fijo. Para una primera implementación puede exigirse cámara completamente fija y ROI rectangular; documentar que mover cámara/tarjeta invalida calibración. No afirmar corrección de perspectiva si no existe en código.
4. Conservar una región de control fuera del adhesivo: comprobar exposición, reflejos y desplazamiento con ella. No medir enfoque con la varianza de una tarjeta amarilla lisa: puede ser lisa y estar perfectamente enfocada. Utilizar marcas/bordes del soporte.
5. Segmentar amarillo de la baseline, limitar a esos píxeles válidos y comparar captura contra baseline en HSV/Lab. Contar cambios oscuros/no amarillos suficientemente distintos, con umbral ajustable. La normalización de iluminación debe usar referencia o amarillo remanente, no asumir que toda la tarjeta sigue limpia.
6. Emitir `coverage_pct = 100 * pixels_changed / baseline_valid_pixels`, máscara/overlay y razones de calidad. No contabilizar píxeles fuera de ROI. Rechazar baseline que ya no sea predominantemente amarilla.
7. Ante tarjeta ausente, captura totalmente negra, iluminación muy diferente, desenfoque de marcas o desplazamiento: resultado `invalid` y `coverage_pct=null`, no 0% ni 100%. Una obstrucción grande y una tarjeta realmente muy cubierta pueden ser indistinguibles: devolver `needs_inspection` y conservar imagen.
8. Umbral de aviso inicial sugerido 15% de área visible alterada y recordatorio de inspección semanal: parámetros de mantenimiento ajustables, no umbrales entomológicos validados. Mostrar por separado último resultado válido, su antigüedad y estado de última captura.
9. No recomendar pesticidas automáticamente. No anunciar detección específica de mosquitos, moscas o mosca blanca sin un clasificador validado con imágenes locales.

Validación propuesta antes de usar alertas: preparar tarjetas con manchas opacas de área conocida (0%, 5%, 10%, 20%, 40%); medir error absoluto de cobertura frente a área real; repetir con sol/sombra, gotas, suciedad, tarjeta retirada y cámara desplazada. Objetivo de aceptación interno: error <= 5 puntos porcentuales en escenas admitidas y rechazo de todas las escenas inválidas del conjunto de prueba. Este objetivo aún no está demostrado. Para insectos reales, conservar al menos 30 fotografías manualmente anotadas, separando tipo/tamaño, sol y humedad; comparar ocupación, no una falsa exactitud de conteo.

### Gaps

- No hay conjunto de imágenes reales de la trampa del usuario ni umbral de llenado validado para su adhesivo.
- La cobertura visual no mide pegajosidad residual, huevos, larvas en suelo ni número de organismos superpuestos.
- Las pruebas sintéticas verificarán código y geometría; no demostrarán rendimiento agronómico o de campo.

## ¿Cómo conocer la planta y representar su estado sin inventar salud?

### Takeaway

El usuario asigna nombre, especie opcional y perfil a cada nodo. El sistema presenta condiciones ambientales, tendencias y alertas por límites configurados; no declara una vitalidad fisiológica medida.

### Cited Findings

- Pl@ntNet devuelve una lista de especies probables ordenadas por puntuación a partir de fotografías; no se trata de una lectura de identidad desde el suelo. Admite varias imágenes del mismo ejemplar y órganos como hoja, flor, fruto y corteza. — [API oficial Pl@ntNet](https://my.plantnet.org/doc/api/identify)
- El flujo público de Pl@ntNet pide que la persona compare sugerencias y valide la elección. — [Elegir especie, documentación oficial](https://docs.plantnet.org/en/cookbook/identification-choosing-the-right-species/)

### Inferences

- Modelo: `plant_id`, `display_name`, `scientific_name` opcional, `profile_id`, `identification_method=manual`, fecha/asignación nodo. Permitir perfil genérico sin especie; no prometer rangos correctos para cualquier planta.
- Si se añade reconocimiento visual posteriormente: fotografía de hoja/flor tomada por móvil, candidatos con fuente/versión/puntuación, confirmación humana antes de cambiar perfil. No utilizar la cámara orientada a la trampa para fingir reconocimiento botánico.
- Estado compuesto recomendado: `sin_datos`, `calibrar`, `normal_segun_perfil`, `revisar_riego`, `revisar_temperatura`, `revisar_trampa`, con evidencia y hora. Si hay datos incompletos, no etiquetar toda la planta como sana.
- “Riqueza”/NPK y “vitalidad” no deben derivarse automáticamente de cámara/trampa o de humedad. Mostrar campos no medidos como nulos y explicar qué pruebas adicionales faltan.

### Gaps

- No se ha implementado ni contratado Pl@ntNet; no se necesita para la v1 manual. Tarifas, cuotas y consentimiento de envío de fotos se revisarían al añadirlo.
- No hay un modelo fisiológico validado ni un método que determine especie desde el conjunto de sensores del prototipo.
