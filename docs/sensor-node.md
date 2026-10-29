# Montar y programar el nodo de suelo

El firmware de `firmware/sensor` está preparado para un ESP32 clásico con módulo
WROOM y perfil PlatformIO `esp32dev`. Una placa C3/S3 o un ESP32-CAM requiere otro
pinout y no es intercambiable sin adaptar este proyecto. La referencia eléctrica
es [ESP32-DevKitC V4](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html);
las dimensiones de clones DevKit V1 pueden cambiar.

La versión inicial usa alimentación USB 5 V continua, toma muestras cada cinco
minutos y funciona sin la PS4. Compilar el código no demuestra que el montaje
físico sea correcto; las pruebas de campo siguen pendientes.

Para compartir placa/caja entre hasta cuatro plantas próximas manteniendo sondas
individuales, usar [modo hub](shared-hub.md). En esta guía, la compilación/carga
individual se selecciona con `-e sensor`. El archivo `secrets.h` de un hub se basa
en `secrets.hub.example.h`; no es la misma configuración individual.

## Cableado

Montar sin alimentación y verificar continuidad y polaridad con multímetro. Los
GPIO trabajan a 3,3 V. Una única fuente alimenta la placa: no conectar USB y una
fuente externa a los pines de alimentación simultáneamente.

| Componente | Conexión |
|---|---|
| SEN0308 rojo | 3V3 |
| SEN0308 negro | GND |
| SEN0308 amarillo | Resistencia 10 kΩ → unión A |
| Unión A | GPIO34, resistencia 10 kΩ a GND, condensador 100 nF a GND |
| DS18B20 VDD / GND | 3V3 / GND; confirmar colores del proveedor |
| DS18B20 DQ | GPIO4 y resistencia 4,7 kΩ a 3V3 |
| SHT31 opcional | 3V3, GND, SDA21, SCL22; dirección 0x44 |
| BH1750 opcional | 3V3, GND, SDA21, SCL22; dirección 0x23 |

El divisor de humedad reduce una salida máxima de 3 V a aproximadamente 1,5 V.
Usar resistencias de 1 %. GPIO34 pertenece a ADC1, que evita el conflicto de ADC2
con Wi-Fi del ESP32 clásico. Confirmar la tensión real antes de conectar al GPIO.
No usar los números de posición de la cabecera como si fueran números GPIO.

Mantener I²C dentro de la caja o su abrigo inmediato. Los módulos I²C deben tener
pull-ups a 3,3 V, nunca a 5 V. SHT31 necesita aire circulante y abrigo frente al
sol/lluvia; dentro de una caja hermética mediría el microclima de la electrónica.
BH1750 necesita una ventana transparente y debe quedar libre de sombras del
soporte. El firmware devuelve `null` si se satura bajo sol intenso; lux no es PPFD.
La primera versión admite un DS18B20 por nodo y no usa alimentación parásita.

## Compilación reproducible

Desde la raíz del repositorio, con Python y PlatformIO disponibles:

```powershell
python -m pip install platformio==6.2.0
python -m platformio run -d firmware/sensor
```

La plataforma está fijada a `espressif32@6.10.0`, que incluye Arduino ESP32 2.0.17;
se fijan también OneWire 2.3.8 y ArduinoJson 7.3.1. Las versiones se documentan para
reproducir esta base y deben revisarse antes de un despliegue duradero.
[Release de la plataforma](https://github.com/platformio/platform-espressif32/releases/tag/v6.10.0).

Sin `include/secrets.h`, el binario compila y muestra mediciones en serie, pero no
envía datos. No hay valores ficticios de calibración ni credenciales funcionales.

Para usarlo:

1. Crear el nodo en el servidor y copiar su token, que se muestra una sola vez.
2. Copiar `firmware/sensor/include/secrets.example.h` a `secrets.h` en esa carpeta.
3. Introducir SSID, contraseña Wi-Fi, `node_id`, token y URL raíz del servidor.
   No usar el token de administrador en un dispositivo.
4. Para HTTPS, pegar la CA raíz PEM que firma el certificado del servidor. El
   nombre del certificado debe coincidir con el hostname de la URL. Configurar
   NTP público o local accesible. La validación de certificados no se desactiva.
5. Activar los sensores opcionales solo si están montados.
6. Conectar por USB, ejecutar `python -m platformio device list`, identificar el
   puerto y programar:

```powershell
python -m platformio run -d firmware/sensor -t upload --upload-port COM5
python -m platformio device monitor -d firmware/sensor --port COM5 --baud 115200
```

Sustituir COM5 por el puerto observado. Algunos clones requieren mantener BOOT
durante la conexión de programación y soltarlo al empezar la escritura. No se ha
flasheado una placa real en esta sesión.

Para una prueba de mesa en una LAN propia puede activarse
`BIOPULSO_ALLOW_LAN_HTTP=true` y usar una IP literal privada, por ejemplo
`http://192.168.1.50:8000`. Ese modo transmite el token sin cifrar; no es la
configuración exterior habitual ni debe exponerse a Internet. El firmware rechaza
HTTP hacia nombres DNS o direcciones fuera de 10/8, 172.16/12 y 192.168/16, y no
sigue redirecciones. El ejemplo es una dirección ilustrativa, no una IP detectada.

## Calibrar humedad sin inventar porcentajes

`soil_raw` es una mediana de 21 lecturas ADC de 12 bits del circuito completo.
La calibración pertenece a esa sonda, divisor, placa, sustrato y posición. Si
cambia cualquiera de ellos, repetirla.

1. Dejar `BIOPULSO_SOIL_DRY_RAW=-1`, `BIOPULSO_SOIL_WET_RAW=-1` y el identificador
   vacío. Reducir temporalmente el intervalo a 5000 ms para trabajar en serie.
2. Insertar en una muestra del sustrato seco de referencia a la profundidad que
   tendrá en servicio, con buen contacto y sin bolsas de aire. Registrar varias
   lecturas estables, sin apoyar la mano en la zona sensible. Guardar la mediana
   de al menos 15 lecturas como punto seco y anotar el procedimiento.
3. Repetir en el mismo tipo de sustrato tras riego abundante y drenaje estable.
   Guardar la mediana de al menos 15 lecturas como punto húmedo. No sustituir este
   paso por un valor encontrado en Internet o por una lectura en un vaso de agua.
4. El punto seco debe superar al húmedo en al menos 100 cuentas ADC. Ambos deben
   estar entre 21 y 4074. Si no sucede, revisar conexiones, estabilidad y sustrato;
   ese umbral es una comprobación de ingeniería, no precisión certificada.
5. Introducir ambos números y un identificador propio, por ejemplo
   `maceta-a-sustrato1-2026-10-29`, de hasta 64 caracteres. Recompilar y volver al
   intervalo de 300000 ms. Conservar las medidas y condiciones originales.
6. Observar tres ciclos de riego y secado y ajustar los umbrales del perfil.

La escala es `100 × (seco − lectura) / (seco − húmedo)`. Representa un índice de
humedad entre referencias, **no porcentaje volumétrico de agua**. Se limita a
0–100; una lectura más allá de un 20 % del tramo de calibración se marca `null`
para revisar la sonda. El drenaje de referencia no prueba una medición de
capacidad de campo. El valor recomendado de riego depende de la planta y sustrato.

## Qué hace frente a errores

- ADC en extremos o con dispersión alta → `soil_raw` y humedad `null`. El divisor
  lleva una señal desconectada a GND; no puede detectar todos los fallos posibles
  de un sensor que siga generando una tensión plausible.
- DS18B20 sin presencia, familia incorrecta, conversión agotada, CRC incorrecto o
  fuera del rango aceptado −40…80 °C → temperatura `null`. Ese rango excluye el
  valor de inicio 85 °C del sensor.
- SHT31 ausente o CRC incorrecto → aire `null`; BH1750 ausente/saturado → luz `null`.
- Sin calibración válida → humedad `null`, aunque puede conservarse `soil_raw`.
- Sin Wi-Fi → hasta 12 lecturas pendientes en RAM. Al llenarse se descarta la más
  antigua y se informa por serie. Un corte de alimentación pierde esa cola.
- Reintentos con espera creciente y variación aleatoria, conexión Wi-Fi acotada a
  15 s, NTP inicial a 10 s, tiempos de red acotados. No hay bucle infinito de espera.
- Cada reinicio genera un identificador aleatorio; la secuencia aumenta por
  muestra. Un reintento conserva exactamente el JSON y su identificador para que
  el servidor no duplique una lectura. El tiempo de actividad es de 64 bits.
- Solo 200/201 confirman entrega. Errores 4xx permanentes descartan esa muestra con
  diagnóstico; 408/429 y errores de red se reintentan. Tras 401/403 revisar el token.

La hora del servidor representa recepción. Durante desconexiones, la cola puede
llegar atrasada: `uptime_ms` identifica el orden dentro de un arranque, no es una
fecha UTC ni prueba que la lectura sea reciente. No sustituir la fecha real de
muestreo por recepción al analizar períodos sin red.

Cada muestra añade `observed_at` si ya conoce UTC por NTP; de lo contrario null.
La fecha queda fija en la cola y en los reintentos. El servidor marca medidas
atrasadas como antiguas y advierte cuando no se conoce fecha de muestreo. La primera
muestra de un arranque puede no conocer UTC; la sincronización ocurre al enviar
por TLS. En banco HTTP no se exige NTP para enviar y puede quedar desconocida.

## Pruebas físicas pendientes

Verificar cada sensor en mesa; desconectar sucesivamente señal y alimentación;
comparar temperatura con referencia; ejecutar ciclos de secado/riego; bloquear
Wi-Fi y restaurarlo; reiniciar servidor y nodo; simular certificado incorrecto;
comprobar que nunca se envían credenciales a otro host. Después probar una caja
vacía frente a lluvia y condensación, y ejecutar 7–14 días exteriores supervisados.
No se declara impermeabilidad, autonomía ni precisión del conjunto sin ese ensayo.

pH, EC y nutrientes se registran mediante muestreo y análisis externo en esta
versión. No se simulan sensores que no están conectados. La investigación y sus
fuentes están en `research_notes/Monitor vegetal modular/sensors.md`.
