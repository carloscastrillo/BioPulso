# Montaje físico de BioPulso

Este documento permite preparar el primer prototipo; no certifica un montaje ya probado. Empezar con una unidad de suelo y alimentación USB. El nombre de la planta se asigna manualmente a su dispositivo en el servidor; la sonda no identifica especies.

## 1. Separar lo enterrado de lo que debe estar seco

Solo introducir las zonas de medida del SEN0308 y la cápsula del DS18B20 cerca de raíces, a profundidad consistente y sin dañar raíces. Mantener las marcas de inserción del fabricante, conectores y empalmes fuera de la tierra. La PCB ESP32, fuente, antena, USB y unión de cables van sobre el suelo, dentro de caja protegida.

Sujetar la caja a una estaca de bambú/fibra, por encima de la zona de riego y salpicaduras. Entradas de cable hacia abajo y bucles de goteo antes del prensaestopa. La antena necesita separación de metal/cables; Espressif propone unos 15 mm libres alrededor de ella. No cubrirla con una abrazadera metálica. Comprobar recepción con caja cerrada y vegetación mojada.

![Disposición física](../hardware/physical-layout.svg)

## 2. Cablear sin alimentación

Esquema de conexión del prototipo, no diseño PCB listo para fabricar:

![Cableado](../hardware/wiring.svg)

| Dispositivo | Pin de módulo | Conectar a |
|---|---|---|
| SEN0308 | Rojo VCC | ESP32 3V3 |
| SEN0308 | Negro(s) GND | GND común; verificar ambos negros en revisión adquirida |
| SEN0308 | Amarillo señal | R1 10 kΩ → unión ADC |
| Divisor | Unión ADC | GPIO34 (ADC1) |
| Divisor | Unión ADC → R2 10 kΩ | GND |
| Filtro | Unión ADC → 100 nF | GND |
| DS18B20 tres hilos | VDD / GND | 3V3 / GND según ficha del proveedor |
| DS18B20 | DQ | GPIO4 |
| Pull-up 1-Wire | GPIO4 → 4,7 kΩ | 3V3 |
| SHT31 opcional | VCC / GND / SDA / SCL | 3V3 / GND / GPIO21 / GPIO22 |
| BH1750 opcional | VCC / GND / SDA / SCL | 3V3 / GND / GPIO21 / GPIO22 |

SEN0308 admite alimentación 3,3–5,5 V y la wiki declara salida 0–2,9 V; la ficha comercial la redondea a 3 V. Con resistencias iguales el ADC ve la mitad, hasta aproximadamente 1,5 V. Calibrar **después** de montar el divisor, no con valores copiados de un Arduino UNO. GPIO34 es solo entrada y no requiere pull-up. No usar ADC2 para esta señal con Wi-Fi activo.

DS18B20: el color de cables no es universal. Confirmar VDD/GND/DQ antes de alimentar, usar tres hilos alimentados y evitar modo parásito. No confundir 85 °C de arranque o −127 °C de error de algunas librerías con temperatura real. El firmware debe marcar ausencias/fallos como desconocidos.

Alimentar todos los módulos I²C a 3,3 V y confirmar que sus pull-ups no van a 5 V. Direcciones usuales: SHT31 0x44/0x45, BH1750 0x23/0x5C; verificar módulo real. Mantener cable I²C corto, objetivo inicial ≤30 cm, y comprobar errores; no tenderlo por toda la huerta.

## 3. Encender y programar en mesa

1. Con todo desconectado, revisar soldaduras y continuidad. Comprobar ausencia de corto entre 3V3 y GND. Etiquetar cada cable.
2. Alimentar ESP32 por USB desde una fuente adecuada; comprobar 3V3 con multímetro. No alimentar simultáneamente por USB, 5 V externo y 3V3. Usar una sola vía.
3. Programar y comprobar nodo según [guía del sensor](sensor-node.md). Registrar ID, placa, sonda, sustrato y fecha.
4. Añadir humedad y temperatura; verificar cada lectura antes de añadir opcionales. Registrar crudo ADC además del índice calibrado.
5. Configurar credenciales de red y token localmente, nunca en Git. Confirmar llegada al servidor y que una sonda desconectada produce aviso/falta de dato, no una lectura de cero inventada.

## 4. Calibrar en su sustrato

Preparar una muestra del mismo sustrato y colocar la sonda a la misma profundidad/compactación prevista. Usar al menos 15 muestras estables para la referencia seca y otras 15 para la referencia húmeda tras riego y drenaje estable. No secar la planta viva hasta dañarla: usar muestra aparte. Guardar los dos puntos y su contexto por dispositivo.

El resultado es un **índice relativo 0–100**, no porcentaje volumétrico de agua. La referencia húmeda no significa que el suelo sea 100 % agua. Registrar tres ciclos de riego/secado y ajustar umbrales observando planta y sustrato. Si cambia maceta, tierra o posición, revisar calibración. Valores fuera del intervalo deben ser visibles, no ocultarse como medida exacta.

## 5. Preparar protección exterior

Preferencia: caja de policarbonato UV con junta comercial. Alternativa experimental: imprimir base/tapa de [mecánica](../hardware/README.md) y probar con electrónica fuera. Nunca afirmar que una caja impresa es IP67 por su apariencia.

Seleccionar prensaestopas por cable y pared real. Cada cable redondo debe quedar sujeto y sellado; pasar varios cables por un orificio común deja huecos salvo inserto diseñado para ello. Para un USB moldeado usar prensaestopa divisible compatible o terminar el cable dentro tras pasarlo; no cortarlo y empalmarlo bajo lluvia. No perforar nuevos pasos sin junta. Tapar entradas opcionales vacías.

Montar PCB en bandeja elevada, sin cobre tocando tornillos/fondo, y proteger soldaduras. Añadir visera clara dejando circulación de aire. Un respiradero de membrana comercial y un desecante mantenido pueden ayudar; un agujero desnudo no equivale a respiradero. Revisar condensación y calor tras cerrar.

SHT31 va fuera del volumen caliente del ESP32 en un abrigo ventilado con protección de lluvia, no sellado herméticamente. BH1750 necesita ventana transparente, limpia y sin sombra de visera; comparar lectura antes/después de ventana. No medir luz con sensor enterrado o bajo tapa opaca.

Mantener el adaptador de red en zona seca; el nodo recibe solo baja tensión. La versión inicial no incorpora solar ni carga de litio exterior. No deducir autonomía del dato deep sleep del chip.

## 6. Estación de trampa y cámara

ESP32-CAM AI Thinker/OV2640 es un nodo independiente. Para programar: USB-UART con **señales lógicas de 3,3 V**, UART cruzado TX↔U0R/RX↔U0T y GND común, fuente 5 V al pin 5V con capacidad suficiente. GPIO0 a GND únicamente durante carga, reiniciar y retirarlo para ejecución. No usar salida UART de 5 V ni alimentar desde un adaptador débil. Seguir la [guía de cámara](trap-camera.md) y confirmar revisión/pinout antes de cablear.

Tarjeta inicial de 100 ×150 mm sujeta por cuatro clips giratorios sobre bordes secos/no adhesivos. El marco es abierto: no tapar una cara completa por accidente. Montar cámara en caja con ventana sellada y visera, aproximadamente frente al centro; el brazo permite explorar 200–400 mm, pero **la distancia final se determina por enfoque y encuadre reales**. El brazo impreso de 300 mm se acopla a una escuadra/abrazadera M5, incluida en herrajes.

Antes de desplegar, fotografiar una cuadrícula de 1 mm a la distancia elegida. Ajustar lente solo si el módulo permite hacerlo sin daño, bloquear enfoque y mantener cámara/tarjeta paralelas. No dar por hecho enfoque macro de fábrica. Comprobar reflejos de ventana, sombras del brazo y movimiento con viento. Una zona borrosa invalida la medida de ocupación.

Tomar referencia de tarjeta limpia y mantener marcas de alineación fuera de la zona adhesiva. El análisis inicial mide superficie visible ocupada/sucia de una cara; no determina especie, daño ni adhesividad restante. Al cambiar tarjeta o mover cámara crear referencia nueva y reiniciar periodo de esa tarjeta. Inspeccionar también cara trasera, pegajosidad y planta. No activar tratamientos por una cifra automática.

## 7. Validar antes de multiplicar

Completar [pruebas físicas](field-validation.md) con una unidad. Solo después repetir montaje y calibración por nodo. Cada unidad debe tener ID/token propios y pertenecer a una planta/zona. El servidor está pensado para trasladarse después a otro host: no se da por comprobada la compatibilidad de una PS4 concreta.

Fuentes de montaje: [Espressif DevKitC](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html), [SEN0308](https://wiki.dfrobot.com/sen0308/), [DS18B20](https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf), [Prusa materiales](https://help.prusa3d.com/filament-material-guide), [UC IPM trampas](https://ipm.ucanr.edu/agriculture/floriculture-and-ornamental-nurseries/monitoring-with-sticky-traps/).
