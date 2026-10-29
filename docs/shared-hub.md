# Una controladora para hasta cuatro plantas

El modo `sensor_hub` conserva humedad y temperatura radicular por planta usando
un ESP32 WROOM clásico, una caja y una fuente para hasta cuatro macetas próximas.
Cada punto aparece como un nodo sensor normal en el panel y conserva ID, token,
calibración, perfil, umbrales e historial propios. La API no cambia.

## Qué se comparte y qué se mantiene individual

| Elemento | Distribución |
|---|---|
| Sonda de humedad + divisor/filtro | Una por planta |
| DS18B20 + pull-up | Uno por planta, bus separado |
| Calibración, perfil y límites | Uno por planta |
| ESP32, caja, Wi-Fi y fuente | Uno por grupo de hasta cuatro plantas próximas |
| SHT31/BH1750 | Se comparten solo si representan el mismo microclima/exposición |
| Cámara | Una escena y trampa vigilada por cámara |
| pH/EC continuo | Objetivo pendiente, no implementado por este modo |

Los puntos dependen de la misma controladora: un corte en esta desconecta a su
grupo. Si se necesita independencia de alimentación/radio por planta, usar modo
individual. Si las plantas están lejos, no extender cable analógico sin ensayo;
usar otra controladora. No se garantiza alcance por longitud de cable.

## Cableado fijo para ESP32-WROOM

| Punto lógico | Humedad ADC1 | DS18B20 DQ |
|---|---:|---:|
| 1 | GPIO34 | GPIO4 |
| 2 | GPIO35 | GPIO16 |
| 3 | GPIO32 | GPIO17 |
| 4 | GPIO33 | GPIO25 |

Todos los ADC son ADC1. GPIO25 se usa digitalmente para 1-Wire, no como ADC2.
GPIO16/17 se reservan en algunas placas con PSRAM: **usar WROOM, no WROVER**.
La elección se contrasta con el [pinout de Espressif](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html).

Repetir por punto el divisor 10 kΩ + 10 kΩ y filtro 100 nF del
[montaje individual](assembly.md). Cada DS18B20 usa tres hilos y pull-up 4,7 kΩ
desde su DQ a 3V3. Compartir GND/3V3; no juntar las señales de suelo ni los DQ.
Los sensores conservan tensión de operación de 3,3 V. Comprobar corriente y margen
del regulador real, tensión con cuatro sondas y arranque Wi-Fi antes de cerrar.

Empezar con cables originales y macetas próximas. Comprobar ruido, referencia de
masa y caída de tensión. La caja necesita entradas estancas para los cables reales;
la cápsula original de cuatro entradas no admite automáticamente todos los cables
del hub. Usar caja mayor o insertos multiorificio adecuados, no acumular cables
sueltos bajo un prensaestopa. Mantener antena libre y visera.

## Configuración

1. Crear entre uno y cuatro nodos **sensor** en el panel. Asignar planta y guardar
   un token propio para cada uno, sin usar el token administrador.
2. Copiar `firmware/sensor/include/secrets.hub.example.h` a `secrets.h` en esa
   carpeta. No debe coexistir otra configuración individual en ese mismo archivo.
3. Completar Wi-Fi, URL, CA y la tabla `BIOPULSO_HUB_POINTS`: ID/token por fila.
   Para dos/tres plantas usar las primeras dos/tres filas, sin cambiar sus pines.
4. Medir referencias de humedad de cada sustrato y completar seco/húmedo/ID de
   calibración **por fila**. Los valores −1 iniciales mantienen humedad desconocida.
5. Activar aire/luz si están instalados y son representativos de todo el grupo.

```powershell
.\.venv\Scripts\python.exe -m platformio run -d firmware/sensor -e sensor_hub
.\.venv\Scripts\python.exe -m platformio run -d firmware/sensor -e sensor_hub -t upload --upload-port COM5
```

Cambiar COM5 por el puerto real. Sin configuración válida, compila para diagnóstico
por serie y no envía. Si faltan tokens, se repiten IDs/tokens o se altera el mapa
de pines, se deshabilita el envío del grupo. Verificar diagnóstico antes de campo.

## Datos y fallos

Una muestra por planta cada cinco minutos por defecto. Hasta 12 muestras por punto
en cola RAM (48 con cuatro puntos), con payload e índice de credencial conservados
en cada reintento. Una secuencia global y un boot ID identifican las muestras; no
hay requisito de que la secuencia sea consecutiva dentro de cada planta.

No se mezcla una lectura de suelo con el token de la siguiente planta. Desconectar
una sonda produce datos ausentes en su punto. Recalibrar solo esa fila si cambia
sonda o sustrato. El ambiente, cuando se activa, es compartido: no debe interpretarse
como cuatro ubicaciones ambientales independientes.

La compilación y la prueba de aislamiento de API no prueban los cables, alimentación
ni precisión con cuatro sondas reales. Completar las pruebas de
[validación física](field-validation.md) con todo el grupo conectado. Para comparar
costes sin ocultar funciones pendientes, ver [BOM](bom.md).
