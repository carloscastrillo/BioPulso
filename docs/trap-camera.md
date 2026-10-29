# Cámara para la trampa amarilla

BioPulso mide el **porcentaje de superficie visible con marcas añadidas** respecto a
una tarjeta nueva. Insectos, polvo, barro y ciertas sombras pueden producir marcas.
No cuenta insectos, no identifica especies, no mide pegajosidad y no prescribe
tratamientos. Solo observa una cara. Las tarjetas también pueden atrapar fauna
beneficiosa; interpretar junto a inspección de la planta, como explica
[UC IPM](https://ipm.ucanr.edu/agriculture/floriculture-and-ornamental-nurseries/monitoring-with-sticky-traps/).

## Material y geometría

- ESP32-CAM AI Thinker con PSRAM y OV2640; opcional, independiente del nodo de suelo.
- Base programadora USB compatible ESP32-CAM-MB, reutilizable entre cámaras.
- Alimentación regulada 5 V por la entrada de placa, con margen para Wi-Fi y cámara.
  UART y GPIO son lógica 3,3 V. No conectar 5 V a GPIO ni dos fuentes a la vez.
- Caja estanca comercial, ventana óptica plana transparente sellada, pequeña visera,
  soporte rígido y tarjeta amarilla reemplazable. Una carcasa impresa por sí sola no
  demuestra estanqueidad.
- Marco mate gris alrededor de la tarjeta y **cuatro marcas negras/blancas fijas**
  en las esquinas, visibles en foto y fuera de la superficie adhesiva.

Fijar cámara, marco y tarjeta al mismo conjunto. Comenzar a 15–25 cm, ajustar el
enfoque real y el encuadre; esa distancia es un punto de partida, no una especificación
de foco. Los puntos de 1 mm deberían distinguirse para evaluar objetos pequeños.
No encerrar la tarjeta detrás de la ventana: los insectos deben alcanzar el adhesivo.
La ventana protege solo la cámara. Evitar que la vegetación crezca por delante.

Dejar margen visible: las marcas y la referencia gris deben quedar al menos unos
20 píxeles fuera de la ROI en la imagen de análisis de hasta 800 px de lado mayor.
Una imagen de amarillo uniforme sin marco es insuficiente para detectar movimiento.

El [pinout de Espressif](https://github.com/espressif/arduino-esp32/blob/master/libraries/ESP32/examples/Camera/CameraWebServer/camera_pins.h)
está implementado en firmware. Los pines de cámara no son libres para sensores.
La [documentación de `esp32-camera`](https://github.com/espressif/esp32-camera)
explica JPEG y PSRAM. Este firmware no usa microSD ni flash LED.

## Preparar el firmware

1. Crear un nodo dedicado, por ejemplo `trampa-01`, desde la API/panel de BioPulso y
   guardar su token una sola vez en local.
2. Copiar `firmware/camera/include/config.example.h` a `config.local.h` en esa carpeta.
3. Introducir SSID, contraseña, URL del servidor, ID y token del nodo. Pegar el
   certificado PEM de la CA del servidor en `SERVER_ROOT_CA`. No es una clave privada.
4. Cambiar `BIOPULSO_CONFIGURED=true`. El ejemplo sin cambios compila, pero duerme y
   no intenta conectarse ni enviar imágenes.
5. Compilar desde raíz: `python -m platformio run -d firmware/camera`.
6. Con placa conectada, flashear: `python -m platformio run -d firmware/camera -t upload`.
   Si se usa USB-UART sin base automática, GPIO0 a GND durante programación, reiniciar,
   después quitar puente y reiniciar. Comprobar el puerto antes de flashear.
7. Leer monitor serie a 115200. Nunca se imprimen credenciales ni respuestas del servidor.

Se usa `espressif32@6.10.0`, `board=esp32cam`, Arduino. HTTPS verifica CA; no se usa
`setInsecure()`. HTTP requiere activar conscientemente `ALLOW_INSECURE_BENCH_HTTP`
para un banco local. En HTTP el token puede ser observado por otros equipos de red;
rotarlo antes de pasar al despliegue HTTPS.

La cámara sincroniza hora UTC por NTP antes de enviar, hace una primera foto al arrancar
y después una foto diaria a `CAPTURE_HOUR_UTC` (11 UTC por defecto). En España peninsular
eso equivale a 12:00 en invierno / 13:00 en verano. Tras fallo reintenta a los 15 minutos.
Cambiar NTP en código si la red de huerto no tiene salida a esos servidores. La primera
foto nocturna será incierta; calibrar con luz de día. Se capturan JPEG 800×600 con un
buffer en PSRAM, sin vídeo continuo. No se ha medido consumo ni autonomía de placa.

## Calibrar una tarjeta nueva

Enviar primero una imagen JPEG al endpoint del [contrato](contract.md). Después,
con token de administrador:

Para subida manual: máximo 2 MiB, lados de hasta 2048 px y menos de 4 millones de
píxeles. Usar imagen ya orientada físicamente, sin rotación EXIF pendiente; el
análisis utiliza los píxeles originales. El firmware entrega 800×600 sin EXIF.

```http
POST /api/v1/nodes/trampa-01/trap/calibrate
Authorization: Bearer <admin-token>
Content-Type: application/json

{"roi": [100, 80, 200, 200]}
```

Los números son un ejemplo para una fotografía concreta; elegir x, y, ancho y alto
en píxeles de la imagen original desde la esquina superior izquierda. Seleccionar el
interior adhesivo, excluyendo pinzas, etiquetas y borde. El sistema exige al menos
80% de amarillo limpio en esa región, referencia neutra y esquinas fijas fuera de ella.
Se admiten pequeñas impresiones de fábrica y se excluyen del área válida de referencia.
No usar esta tolerancia para calibrar una trampa ya cargada.

Al sustituir tarjeta, recalibrar. Recalibrar también tras mover cámara/marco, cambiar
resolución, enfoque, tarjeta o iluminación de forma permanente. La versión actual
requiere marco fijo y ROI rectangular; no aplica rectificación de perspectiva.

## Qué hace y qué rechaza el algoritmo

El servidor guarda una referencia PNG reducida y una ROI. Normaliza cambios moderados
de exposición usando el marco gris. Sigue esquinas exteriores para detectar movimiento,
compara bordes del marco y mide cambios de color/oscuridad dentro del amarillo original.
La medida es relativa al área amarilla limpia, no al rectángulo total ni a toda la tarjeta.

`status=ok` significa **escena ópticamente admisible**, no planta sana ni diagnóstico
de plaga. `coverage_pct` puede usarse para un aviso de revisar/reemplazar tarjeta; un
15% inicial es una preferencia de mantenimiento configurable, no umbral biológico.

`status=uncertain` y `coverage_pct=null` se devuelven ante iluminación incompatible,
marco movido/borroso/obstruido, tarjeta ausente, reflejos extensos o cobertura extrema.
Una tarjeta totalmente llena y una obstrucción pueden ser indistinguibles: el aviso
correcto es inspeccionarla. Nunca traducir `null` a 0%. Mostrar fecha de última imagen,
última lectura válida y calidad separadamente.

Limitaciones: una sombra localizada solo en el adhesivo puede parecer una mancha;
un insecto del mismo amarillo o muy pequeño puede pasar desapercibido. La prueba de
movimiento observa marco y cámara, no demuestra que una tarjeta se haya deslizado
dentro del marco sin alterar las referencias. Mantenerla sujeta y revisar las imágenes.

## Verificación antes de confiar en avisos

Pruebas de software en `tests/test_vision.py`: referencias 0%, 10%, 30%; impresión
preexistente; exposición moderada; noche; imagen negra; desplazamiento; desenfoque;
tarjeta ausente; reflejos; dimensiones; ROI inválidas; archivos corruptos y límites de
decodificación. Son imágenes sintéticas; no validan entomología ni rendimiento real.

En campo, realizar antes de uso:

1. Fotografiar tarjeta nueva y manchas recortadas de área conocida 0/5/10/20/40%.
2. Repetir con sol, sombra, mañana/tarde, gotas, tarjeta retirada y cámara desplazada.
3. Objetivo inicial de proyecto: error de cobertura <= 5 puntos porcentuales en escenas
   aceptadas y rechazo de las escenas inválidas del conjunto. Registrar fallos, no
   ajustar un umbral hasta ocultarlos.
4. Guardar al menos 30 fotos reales anotadas manualmente para comparar área ocupada.
5. Comprobar conexión, reintentos, reinicio eléctrico, ausencia de PSRAM y recepción
   HTTPS con CA correcta; comprobar que una CA errónea impide enviar.

Estas comprobaciones físicas están pendientes hasta disponer de componentes.
