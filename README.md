# BioPulso

**Un pequeño pulso de lo que sucede bajo la superficie.**

Proyecto de prototipo para monitorizar varias plantas con ESP32, sensores
calibrados y una cámara opcional que observa la ocupación de una trampa amarilla.
Servidor local y panel, sin suscripción y sin depender todavía de la PS4.

![Panel con datos simulados](docs/dashboard-desktop.png)

## Qué incluye

- Nodo ESP32 clásico: humedad relativa del sustrato y temperatura radicular;
  temperatura/humedad del aire y luz visibles opcionales.
- Especie asignada manualmente, perfiles editables, umbrales locales e historial.
- Cámara ESP32-CAM independiente por trampa/zona: referencia limpia, selección de
  ROI, control de iluminación/movimiento y porcentaje visual de ocupación.
- Servidor FastAPI/SQLite, tokens propios por dispositivo, reintentos sin
  duplicados, reconocimiento de medidas antiguas y copia consistente.
- Firmware de ambas placas, cableado SVG, diseño OpenSCAD y ocho STL exportados,
  lista de piezas, montaje, calibración y plan de pruebas físicas.
- Simulación de tres sensores y una cámara, pruebas automatizadas y CI de GitHub.

**Estado:** software y diseños digitales construidos y comprobados; hardware sin
montar ni ensayar. Los resultados exactos y límites están en
[validación](docs/validation.md). No se han comprado piezas, impreso carcasas,
flasheado placas ni modificado la PS4.

## Qué significa cada medida

| Dato | Alcance |
|---|---|
| Humedad 0–100 | Índice relativo tras calibrar esa sonda y sustrato; no agua volumétrica |
| Temperatura | Punto de medida junto a raíz; faltas de sensor como desconocidas |
| Lux | Iluminancia visible, no PAR/PPFD ni fotosíntesis |
| pH / EC | Registro de medida puntual con equipo calibrado, método y fecha |
| Fertilidad / vitalidad | Observación contextual y análisis de suelo; sin NPK o diagnóstico inventado |
| Trampa | Área con marcas añadidas respecto de tarjeta limpia; incluye insectos, suciedad y manchas |

El nodo económico **no mide pH/EC de forma continua**. Se documenta una posible
ampliación RS485, todavía sin implementar. La cámara no identifica especies ni
garantiza cuántos insectos hay. Una imagen ópticamente inválida muestra
`uncertain` y porcentaje desconocido.

## Probarlo ahora

Requiere Python 3.12 recomendado y acceso a paquetes la primera vez.
En PowerShell, desde esta carpeta:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe tools/manage.py init
.\.venv\Scripts\python.exe tools/manage.py serve
```

Abrir [el panel local](http://127.0.0.1:8000) e introducir la clave de
`data/admin-token.txt`. No compartir esa clave con las placas. En otra terminal:

```powershell
.\.venv\Scripts\python.exe tools/simulate.py
```

Aparecen cuatro nodos `[SIMULADO]`, 72 lecturas y una trampa sintética al 10 %.
Actualizar el panel. Los datos de ejemplo no son lecturas de una planta real.
Para ejecutar y preparar HTTPS, ver [guía del servidor](docs/server.md).

## Construir la primera unidad

Prioridad de coste revisada: **meta 15–25 EUR de materiales por nodo económico** de
humedad y temperatura, con alimentación existente/compartida, portes y herramientas
aparte. La sonda genérica barata es candidata para piloto; su durabilidad exterior
no está validada. El presupuesto conservador anterior de 51–94 EUR, con sonda
encapsulada, caja UV y fuente propia, queda como alternativa de mayor protección.
Cámara por trampa/zona y medidores pH/EC compartidos, sin duplicarlos por planta.
Consultar [BOM revisada, fuentes y compromisos](docs/bom.md) antes de comprar.

1. Comprar una sola unidad del nodo base, comprobar revisión y pinout.
2. Seguir [montaje y cableado](docs/assembly.md), con electrónica sobre el suelo.
3. Crear su identidad y token en el panel; [compilar/configurar sensor](docs/sensor-node.md).
4. Calibrar en el mismo sustrato y observar varios ciclos de riego.
5. Usar caja UV comercial con junta y prensaestopas para el primer montaje exterior.
   La cápsula impresa es experimental; ASA propuesto para sol, PETG protegido.
6. Completar [validación física](docs/field-validation.md) y después replicar.
7. Añadir [cámara de trampa](docs/trap-camera.md) cuando esté estable el nodo base.

![Disposición exterior](hardware/physical-layout.svg)

## Documentación y archivos

| Archivo | Contenido |
|---|---|
| [Informe de investigación](reports/Monitor%20vegetal%20modular.md) | Qué medir, límites, fuentes y decisiones |
| [Arquitectura](docs/architecture.md) | Multinodo, almacenamiento, red y futura PS4 |
| [BOM](docs/bom.md) | Componentes, precios observados y estimaciones |
| [Montaje](docs/assembly.md) | Cableado, protección y calibración |
| [Mecánica](hardware/README.md) | OpenSCAD, STL, tolerancias y material |
| [Contrato v1](docs/contract.md) | API y significado de los datos |
| [Guía del servidor](docs/server.md) | Demo, instalación, HTTPS, copias y traslado |
| [Validación](docs/validation.md) | Qué ha pasado pruebas y qué queda por probar |

`Dockerfile` y `compose.yaml` preparan una futura opción Linux; su ejecución y la
compatibilidad de una PS4 concreta siguen pendientes. El firmware inicial usa
USB 5 V y Wi-Fi 2,4 GHz. Batería, solar, LoRa y riego automático no se implementan
en esta revisión; deben diseñarse a partir de consumo, cobertura y piloto reales.

Código y diseño original bajo [licencia MIT](LICENSE). Versión de prototipo 0.1.0.
