# Monitor vegetal modular

Investigación y propuesta de BioPulso · 29 de octubre de 2026.

BioPulso se construye como una red de pequeños nodos de suelo ESP32 y estaciones
opcionales de cámara para trampas amarillas. El primer montaje usa alimentación
USB, humedad capacitiva encapsulada y temperatura radicular, con caja elevada
respecto al suelo. La especie se introduce manualmente. Esa combinación permite
observar ciclos de riego, temperatura y cambios de una trampa, con límites claros
sobre lo que puede interpretarse de cada medida.

## Qué puede observar

| Necesidad | Solución elegida | Interpretación y límite |
|---|---|---|
| Humedad del suelo | SEN0308 capacitivo, ADC1 y calibración por sustrato | Índice relativo, no contenido volumétrico universal |
| Temperatura de raíz | DS18B20 de tres hilos | Temperatura en un punto, no toda la maceta |
| Ambiente | SHT31 opcional en abrigo ventilado | Microclima local, separado del calor de la placa |
| Luz | BH1750 opcional | Lux visibles; no PAR, PPFD ni fotosíntesis |
| Especie | Perfil manual editable | La sonda no identifica plantas |
| pH/EC | Medición puntual con equipo calibrado, registrada con método | No medición continua implementada en el nodo económico |
| Fertilidad | Análisis de suelo y observación contextual | EC no indica qué nutrientes existen ni cuánto NPK hay |
| Vitalidad | Tendencias y comprobaciones locales | Sin puntuación de salud ni diagnóstico de enfermedad |
| Trampa | Cámara fija, tarjeta nueva de referencia y ROI | Superficie visual alterada, incluye manchas e insectos |

DFRobot especifica para SEN0308 alimentación 3,3–5,5 V y salida hasta 2,9 V en su
wiki. Se propone un divisor de dos resistencias de 10 kΩ para que el ESP32 observe
aproximadamente la mitad. La calibración debe realizarse con el circuito completo.
El fabricante no aporta una conversión universal de su salida a agua volumétrica
para cualquier tierra. [Documentación SEN0308](https://wiki.dfrobot.com/sen0308/).

El DS18B20 admite tres hilos y comunica por 1-Wire. Su especificación de chip
incluye ±0,5 °C entre −10 y +85 °C; la calidad del encapsulado de una sonda comercial
se comprueba por separado. Se incluyen CRC, detección de fallos y conversión antes
de leer. [Datasheet de Analog Devices](https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf).

Se elige GPIO34 de ADC1 para humedad y GPIO4 para temperatura. En el ESP32 clásico
ADC2 presenta restricciones al coexistir con Wi-Fi, de ahí la elección de ADC1.
I²C usa GPIO21/22, con módulos y pull-ups a 3,3 V. Las placas C3/S3 y ESP32-CAM
requieren otros mapas; no se consideran sustituciones directas.
[Espressif, ADC](https://docs.espressif.com/projects/esp-idf/en/v4.4.6/esp32/api-reference/peripherals/adc.html),
[DevKitC](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html).

## pH, sales y nutrientes

Una sonda de pH económica para soluciones no está automáticamente preparada para
permanecer enterrada. DFRobot describe su SEN0161-V2 como una solución de laboratorio,
con calibración y mantenimiento. Sus condiciones de uso no justifican dejarla en
tierra durante semanas. Los equipos directos de suelo especializados también
exigen preparación, humedad y cuidado de electrodos.
[DFRobot pH V2](https://www.dfrobot.com/product-1782.html),
[manual Hanna HI99121](https://www.hannainst.com/hubfs/product-manuals/MAN99121N_05_19.pdf).

Por ello, la entrega económica permite registrar pH y EC de muestras con método,
fecha y unidades, medidos con un instrumento calibrado compartido. Comparar solo
resultados obtenidos de manera compatible. Un extracto suelo:agua no equivale
necesariamente al resultado de una pasta saturada. Para decidir fertilización,
un análisis de laboratorio aporta información que los sensores elegidos no dan.
[UMN Extension, análisis de suelo](https://extension.umn.edu/garden-and-home/yard-and-garden/gardening-in-minnesota/soil-testing-for-lawns-and-gardens).

Como ampliación existe SEN0604 de humedad/temperatura/pH/EC RS485, anunciado a
69 USD, pero no está cableado ni implementado en esta versión. Su resolución de
pH no demuestra la exactitud necesaria para recomendaciones agronómicas. Antes
de integrarlo hay que comparar contra referencias, verificar registros Modbus,
alimentación y calibración. [Documentación del fabricante](https://wiki.dfrobot.com/sen0604/).

No se compra una sonda NPK genérica basándose en una salida digital. Las notas de
investigación recogen una evaluación de CGIAR que informa problemas de precisión y
dependencia de humedad en sensores económicos; no se generaliza a todos los
instrumentos, pero sí exige validación del modelo antes de decidir abonos.
[Registro de la evaluación](https://cgspace.cgiar.org/items/66e9e012-8409-46dc-918e-af0883333d74).

## Exterior y mecánica

La cápsula impresa original se entrega con base, tapa, bandeja, visera y estaca,
además de marco, clips y brazo de cámara. Para el primer equipo permanente se
recomienda caja UV comercial con junta y prensaestopas, usando impresión para
soportes y visera. Ninguna pieza FDM se declara IP67 sin ensayo.

Prusa desaconseja PLA para usos técnicos al exterior por temperatura y UV. ASA
es la elección propuesta para sol; PETG queda para prototipo protegido. La
selección de material no garantiza sellado. Hammond, como ejemplo de fabricante
de envolventes, distingue policarbonato UV exterior de variantes ABS y pide
considerar la aplicación final.
[Prusa PLA](https://help.prusa3d.com/article/pla_2062),
[Prusa ASA](https://help.prusa3d.com/article/asa_1809),
[Hammond 1554](https://www.hammfg.com/electronics/small-case/plastic/1554).

Solo se entierran las zonas aptas de las sondas. La antena, empalmes y electrónica
quedan elevados; cables entran hacia abajo con bucle de goteo. Se ensayan caja vacía,
temperatura y condensación antes de instalar electrónica. La fuente queda seca.
La batería/solar requiere medir consumo de la placa completa; no se deduce la
autonomía del consumo teórico del chip en deep sleep.

## Ocupación de trampa

La cámara AI Thinker ESP32-CAM es independiente. Envía JPEG al servidor, que
analiza una cara respecto de una tarjeta limpia. Cámara, marco, marcas exteriores
y referencia gris deben permanecer fijos. Cambiar tarjeta o geometría requiere
recalibrar. Se rechazan cambios fuertes de iluminación, movimiento, desenfoque,
reflejos o tarjeta ausente. En esos casos se muestra ocupación desconocida.

El porcentaje se refiere a la superficie amarilla limpia de referencia con
marcas añadidas. No cuantifica insectos por especie, adhesividad ni daño biológico.
El umbral inicial de mantenimiento del 15 % es editable y constituye una decisión
de ingeniería, pendiente de experiencia real. Las trampas sirven para seguimiento
y se interpretan junto a inspección de las plantas.
[UC IPM, monitorización con trampas adhesivas](https://ipm.ucanr.edu/agriculture/floriculture-and-ornamental-nurseries/monitoring-with-sticky-traps/).

## Coste, construcción y siguiente evidencia

El presupuesto conservador del nodo base es **51–94 EUR**, incluida fuente y
caja, o 45–82 EUR con fuente existente. La estación de cámara añade aproximadamente
27–58 EUR más una herramienta compartida de programación. Son estimaciones de
planificación, con portes y herramientas aparte. En [la BOM](../docs/bom.md) se
distinguen de los precios observados y se enlazan proveedores.

Se entrega servidor local, panel, API autenticada por dispositivo, persistencia,
simulador multinodo, firmware, CAD, cableado y guías. La futura PS4 podrá evaluarse
como anfitrión cuando disponga de un entorno compatible; la entrega funciona sin
ella. No se ha modificado la consola.

El software se valida con pruebas, compilaciones y demo. La precisión de humedad,
la lectura de pH/EC, el alcance Wi-Fi, el foco real, la ocupación con insectos, el
ajuste mecánico y la resistencia exterior permanecen pendientes de piezas y
ensayos. La secuencia propuesta es una unidad de banco, piloto exterior,
estación de trampa y después replicación. Los criterios se detallan en
[validación física](../docs/field-validation.md) y los resultados de esta entrega
en [validación de software](../docs/validation.md).
