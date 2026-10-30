# BioPulso

**Monitorización de plantas asequible, modular y con datos que se pueden comprobar.**

BioPulso conecta sondas junto a las raíces y cámaras de trampas adhesivas a un
servidor local. Cada planta tiene su ficha, calibración, historial y avisos.
Funciona sin servicios de pago y está preparado para trasladar el servidor a otro
equipo compatible; la preparación de la PS4 se hará aparte.

La prioridad de diseño es **conservar las funciones y reducir el hardware
repetido**. Para macetas cercanas, una controladora admite hasta cuatro puntos de
suelo independientes. Para plantas alejadas se mantiene el nodo individual.

![Panel de BioPulso con datos simulados](docs/dashboard-desktop.png)

## Cómo se organiza

```mermaid
flowchart LR
    P1["Planta 1: humedad y temperatura"] --> H["ESP32 compartido: hasta 4 plantas"]
    P2["Planta 2: humedad y temperatura"] --> H
    P3["Planta 3: humedad y temperatura"] --> H
    P4["Planta 4: humedad y temperatura"] --> H
    H -->|Wi-Fi / HTTPS| S["Servidor local y panel"]
    E["Luz y ambiente del microclima"] --> H
    C["Cámara de una trampa"] --> S
    I["Nodo individual para otra ubicación"] --> S
```

- **Por planta:** sonda de humedad, temperatura radicular, identidad, especie,
  calibración, umbrales e historial. No se sustituye su temperatura de raíz por la
  temperatura del aire ni se deduce su humedad a partir de otra maceta.
- **Por grupo cercano:** ESP32, caja, alimentación y conexión Wi-Fi. Las sondas
  llegan por cable a esa caja; el modo compartido no convierte cada sonda en un
  dispositivo inalámbrico independiente.
- **Por microclima:** luz y temperatura/humedad del aire, compartidas cuando la
  exposición sea representativa. Sol y sombra o zonas con condiciones distintas
  necesitan puntos ambientales distintos.
- **Por trampa observada:** cámara fija y referencia de tarjeta nueva. Una cámara
  vigilando una tarjeta no informa de otras tarjetas fuera de su imagen.
- **Para toda la instalación:** servidor, panel, almacenamiento y herramientas.

La guía de [controladora compartida](docs/shared-hub.md) contiene cableado,
configuración y límites. Un fallo de la controladora afecta a su grupo: cuando se
necesite autonomía de conexión por planta se usa el modo individual.

## Funciones y estado real

| Función | Implementación actual | Qué falta verificar o construir |
|---|---|---|
| Identidad de la planta | Perfil manual y nombre editables | Identificación automática no implementada |
| Humedad por planta | ADC1, calibración por sustrato, índice relativo e historial | Precisión y deriva con sondas reales |
| Temperatura radicular por planta | DS18B20 independiente, comprobación de errores | Montaje y comparación con referencia |
| Aire y luz | SHT31 y BH1750 soportados | Abrigo, exposición y representatividad |
| Varios dispositivos | API, credenciales e historial independientes | Piloto de red exterior |
| Una controladora para hasta 4 plantas | Modo `sensor_hub` con sondas y credenciales separadas | Prueba física con todos los cables/sensores |
| Trampa amarilla | JPEG, referencia limpia, ROI, ocupación y umbral de revisión | Validación con insectos e iluminación reales |
| pH y EC | Registro manual de medidas con método, fecha y unidades | **Medición automática en suelo pendiente** |
| Fertilidad y vitalidad | Tendencias y contexto, sin una puntuación de salud inventada | Validar indicadores y análisis de suelo; NPK no implementado |
| Exterior | Diseño mecánico, visera, cableado y procedimiento de sellado | Impresión, ajuste, lluvia, condensación y duración |
| Servidor en PS4 | Aplicación independiente del anfitrión | Preparación y compatibilidad de esa consola |

**El alcance de pH/EC automático se mantiene como objetivo.** El registro manual
permite guardar medidas hoy, pero no sustituye una sonda automática. No se ha
eliminado ese requisito para reducir el presupuesto ni se promete el sistema
completo al precio del núcleo de humedad y temperatura.

La EC informa de conductividad, no de cantidades de NPK. El índice de humedad no
es contenido volumétrico universal. La ocupación de trampa incluye insectos,
manchas y suciedad; no identifica especies, no cuenta insectos ni mide pegajosidad.
Si la imagen no permite una medida válida, se muestra `uncertain` y porcentaje
desconocido. Estas observaciones acompañan a la inspección de la planta.

## Cómo se abarata sin quitar funciones

1. **Compartir controladora, caja y fuente** entre plantas próximas, manteniendo
   las sondas y calibraciones individuales.
2. **Conservar sensores ambientales por zona representativa** y evitar duplicarlos
   donde solo aportarían la misma observación.
3. **Mantener cámaras por escena necesaria**, sin vídeo continuo ni procesamiento
   costoso en cada placa. El servidor analiza las fotografías.
4. **Reutilizar alimentación y equipos disponibles** y agrupar compras para reducir
   portes, siempre contabilizando los cables y entradas que realmente hacen falta.
5. **Imprimir soportes y viseras sencillos**. Las sondas, juntas y sellado siguen
   necesitando una selección y pruebas adecuadas para exterior.
6. **Comparar coste de uso y mantenimiento**, no solo precio de compra. Una sonda
   barata que requiere recambios continuos puede salir más cara.

No se selecciona una sonda expuesta como equivalente garantizado de otra
encapsulada. Las variantes de bajo coste se prueban antes de decidir la compra de
varias unidades. No hay una certificación IP del conjunto impreso.

## Presupuesto: núcleo y sistema completo

Estimaciones de materiales, consultadas/revisadas el **29-10-2026**. No son una cesta
cerrada ni precio entregado. Portes, herramientas y mano de obra aparte.

| Configuración | Estimación | Incluye / condición |
|---|---:|---|
| Punto adicional económico conectado a un hub existente | 7,50–13 EUR por planta | Humedad genérica, DS18B20, divisor, cables y fijación; duración exterior por validar |
| Hub para 4 plantas, núcleo económico | 57–100 EUR por grupo | 4 parejas de sondas, controladora, caja, fuente y conexiones; unos 14,25–25 EUR por planta |
| Hub para 4 plantas con humedad encapsulada SEN0308 | 113–184 EUR por grupo | Mismo núcleo con sondas de 16–23 EUR; unos 28,25–46 EUR por planta |
| Luz y ambiente | +10–27 EUR por microclima | SHT31, abrigo y BH1750; ubicación representativa |
| Estación de trampa | +27–58 EUR por trampa | Cámara, protección/soporte, fuente y primer paquete de tarjetas; programador aparte |
| pH/EC automático fiable | **Sin presupuesto cerrado** | Integración y validación pendientes; no incluido en los precios anteriores |

La cifra previa de **15–25 EUR** describe un núcleo económico en condiciones
concretas. **No es el precio de todas las funciones del proyecto.** El detalle de
sumas, fuentes, elementos compartidos y opciones está en la [BOM](docs/bom.md).
Para reducir el coste de un piloto completo primero se decide la distribución
real de plantas y trampas; no se supone que todas comparten el mismo ambiente.

## Probar el software sin comprar piezas

Recomendado: **Python 3.12**. En Windows puedes ejecutar
[Abrir BioPulso.cmd](Abrir%20BioPulso.cmd) y, con el servidor abierto,
[Demo BioPulso.cmd](Demo%20BioPulso.cmd).

Instalación manual desde la raíz del repositorio, en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe tools/manage.py init
.\.venv\Scripts\python.exe tools/manage.py serve
```

Abre [el panel local](http://127.0.0.1:8000) e introduce la clave de administrador
del archivo privado `data/admin-token.txt`. Esa clave no va en las placas.
En otra terminal:

```powershell
.\.venv\Scripts\python.exe tools/simulate.py
```

La demo crea tres sensores y una cámara, etiquetados `[SIMULADO]`, con 72 lecturas
y una trampa sintética al 10 %. No son medidas reales. El panel permite configurar
plantas, consultar historial, ajustar umbrales, guardar muestras y calibrar la ROI.

## Construir y conectar

1. Para plantas próximas, sigue la [guía del hub](docs/shared-hub.md). Para una
   ubicación independiente, usa la [guía del nodo individual](docs/sensor-node.md).
2. Crea un nodo sensor por planta en el panel, con su propio token. Cada planta
   conserva su calibración aunque comparta placa. No publiques `secrets.h`.
3. Monta sin alimentación y verifica [cableado y tensiones](docs/assembly.md).
   Usa el ESP32 WROOM clásico; los pines no se trasladan sin cambios a C3/S3/WROVER.
4. Configura la CA del servidor para HTTPS y programa el modo elegido:

```powershell
# Una planta por controladora
.\.venv\Scripts\python.exe -m platformio run -d firmware/sensor -e sensor

# Hasta cuatro plantas por controladora
.\.venv\Scripts\python.exe -m platformio run -d firmware/sensor -e sensor_hub

# Cámara independiente
.\.venv\Scripts\python.exe -m platformio run -d firmware/camera -e esp32cam
```

5. Calibra humedad con el sustrato de cada planta y observa varios ciclos de riego.
6. Prueba caja vacía, temperatura y condensación antes de instalar electrónica.
   Solo las zonas aptas de las sondas se entierran; caja y antena quedan elevadas.
7. Añade [cámara y trampa](docs/trap-camera.md), fija encuadre y crea referencia limpia.
8. Completa las [pruebas físicas](docs/field-validation.md) antes de replicar.

La versión actual utiliza USB 5 V y Wi-Fi de 2,4 GHz. Para exterior se proponen
ASA en soportes al sol o PETG protegido; PLA sirve para comprobar formas en interior.
Los ocho STL y su fuente editable están en [hardware](hardware/README.md). El hub
puede necesitar otra caja/entradas; no se presupone que la cápsula individual admita
todos sus cables. Batería/solar requiere medir consumo y diseñar su alimentación.

## Validación y documentación

El proyecto entrega código y diseños digitales. El montaje físico sigue pendiente.
Las pruebas separan datos ausentes de cero, medidas recibidas de medidas recientes,
y escenas visuales válidas de imágenes que deben revisarse.

- Pruebas de API, persistencia, seguridad y visión, incluido aislamiento de cuatro
  puntos de un mismo hub.
- Compilaciones de firmware individual, hub y cámara mediante PlatformIO.
- Panel comprobado en escritorio y móvil con datos simulados.
- Ocho STL exportados, con comprobación de cierre y volumen de malla.
- Resultados, ejecución de CI y límites en [validación](docs/validation.md).

| Documento | Contenido |
|---|---|
| [Lista de compra](docs/shopping-list.md) | Cantidades y enlaces para cuatro plantas, ambiente/luz y una trampa |
| [BOM](docs/bom.md) | Presupuesto por grupo/planta, costes compartidos y fuentes |
| [Hub compartido](docs/shared-hub.md) | Pines, credenciales y montaje de 1–4 plantas |
| [Arquitectura](docs/architecture.md) | Transporte, almacenamiento y futuro anfitrión |
| [Servidor](docs/server.md) | Instalación, HTTPS, copias y traslado |
| [Nodo individual](docs/sensor-node.md) | Sensores y calibración por sustrato |
| [Cámara](docs/trap-camera.md) | Óptica, referencia y medida de ocupación |
| [Montaje](docs/assembly.md) | Cableado y protección exterior |
| [Mecánica](hardware/README.md) | OpenSCAD, ocho STL y tolerancias |
| [Contrato v1](docs/contract.md) | API y significado de los datos |
| [Informe inicial](reports/Monitor%20vegetal%20modular.md) | Investigación y fuentes; ver BOM/README para la arquitectura revisada |

`Dockerfile` y `compose.yaml` preparan la opción de otro anfitrión Linux. Su
funcionamiento en una PS4 concreta no se ha comprobado ni se modifica la consola
en esta entrega. No hay integración de riego automático o tratamientos.

Código y diseño original bajo [licencia MIT](LICENSE).
