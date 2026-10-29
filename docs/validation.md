# Validación de la entrega digital

Fecha: 29-10-2026. Entorno local: Windows, Python 3.12.10, Node 22.23.4,
PlatformIO 6.2.0, OpenSCAD 2021.01 portátil oficial.

| Comprobación | Resultado |
|---|---|
| API, persistencia, permisos y visión | **58 pruebas pasadas**, incluido hub de cuatro plantas |
| Ruff, Python | Sin errores detectados |
| Sintaxis JavaScript | Correcta con `node --check` |
| Sensor ESP32 DevKit | Compilación correcta del modo individual revisado |
| Hub ESP32 de cuatro plantas | Compilación correcta, RAM 48 780 B / flash 950 513 B |
| Cámara AI Thinker ESP32-CAM | Compilación correcta, RAM 43 512 B / flash 729 485 B |
| Simulación HTTP real | 3 sensores, 72 lecturas y una cámara; tarjeta sintética medida al 10 % |
| Navegador Chromium | Login, cuatro nodos, detalle/historial, imagen, móvil sin desbordamiento ni errores JS |
| OpenSCAD | Ocho STL exportados; geometrías simples según CGAL |
| Mallas STL | Ocho con volumen no nulo y dos caras por arista |
| Vista mecánica | Render PNG inspeccionado; ajuste/impresión pendientes |
| GitHub Actions (Ubuntu limpio) | **Software y dos firmwares correctos**, ejecución enlazada debajo |

Las pruebas cubren: aislamiento de credenciales por nodo, rotación, reintentos
idempotentes, rechazo de secuencia con otro contenido, JSON duplicado/NaN,
campos extra, booleanos en números, rangos, fecha desconocida/antigua, límites
de tamaño de imagen, copia SQLite e integración de calibración de cámara.
La visión se prueba con 0/10/30 % de área sintética conocida, impresión previa,
exposición moderada, iluminación incompatible, movimiento, desenfoque, ausencia
de tarjeta y reflejos. Esto no sustituye fotografías de insectos reales.

Revisión del hub: cuatro nodos con el mismo boot físico, secuencia global, dos
ciclos por planta, temperaturas/calibraciones distintas, reintentos idempotentes y
rechazo del token de otra planta. Ambos modos `sensor` y `sensor_hub` compilan en
local. El hub físico, su alimentación y cables siguen pendientes de ensayo.

Verificación remota del código en commit `2648c180660a1f2af7e08f8c7fc1672b3fcb548e`:
[GitHub Actions 40852841350](https://github.com/carloscastrillo/BioPulso/actions/runs/40852841350),
con resultado `success` en software, firmware sensor y firmware camera.
Esa ejecución corresponde a la versión anterior al hub. La revisión del hub,
commit `5a5d2575a88050a0984dad31c01a014bbf9104ad`, tiene verificación remota propia:
[GitHub Actions 40871282816](https://github.com/carloscastrillo/BioPulso/actions/runs/40871282816).
Resultado `success` en software (58 pruebas), nodo individual, hub de cuatro puntos
y cámara. La revisión conserva el contrato de API. La validación física sigue pendiente.
Se comprobaron además enlaces locales y ausencia de archivos privados/clave local
en los archivos versionados. El repositorio personal está configurado como privado.

Avisos conocidos de herramientas: OneWire 2.3.8 emite dos avisos de macros en su
código de terceros al compilar con esta plataforma; compilación termina correcta.
Starlette 1.10 avisa de futura migración de TestClient de httpx a httpx2; las
pruebas actuales pasan. No se han silenciado esos avisos.

## Pendiente de validación física

Todos los pasos de [validación física](field-validation.md) siguen pendientes:
montaje eléctrico, calibración, precisión y deriva en sustrato, cobertura Wi-Fi,
TLS con una placa, consumo, autonomía, impresión/ajuste, lluvia/condensación,
enfoque y error de ocupación con trampas reales. No se han comprado piezas ni
flasheado placas. No hay certificación IP.

Docker Compose está entregado pero no ejecutado; Docker no está instalado en este
equipo. La PS4 no está preparada ni su compatibilidad ha sido comprobada. La
integración continua de pH/EC RS485 y los sensores NPK no están implementados.

## Reproducir

Los comandos se detallan en [servidor](server.md), [sensor](sensor-node.md),
[cámara](trap-camera.md) y [mecánica](../hardware/README.md). Las capturas del panel
son de la demo etiquetada `[SIMULADO]`. Cada nueva modificación relevante debe
repetir las comprobaciones afectadas antes de declarar un resultado nuevo.
