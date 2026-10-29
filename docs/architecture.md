# Arquitectura y decisiones

```mermaid
flowchart LR
    S1[ESP32 · suelo planta 1] -->|Wi-Fi 2,4 GHz · HTTPS · token 1| API
    S2[ESP32 · suelo planta 2] -->|HTTPS · token 2| API
    C[ESP32-CAM · trampa compartida] -->|JPEG diario · token 3| API
    API[BioPulso · FastAPI] --> DB[(SQLite · lecturas y última imagen)]
    API --> V[OpenCV · control óptico y ocupación]
    P[Panel del usuario] -->|Token administrador| API
    L[pH y EC · equipo calibrado] -->|Registro manual con método y fecha| P
```

El equipo de suelo cuesta menos y consume menos sin cámara. La cámara se comparte
por trampa/zona; `parent_node_id` permite asociarla a un sensor. Cada sensor tiene
su propia calibración y credencial revocable. La especie la decide el usuario: se
elige un perfil o se escribe otra especie en la etiqueta con perfil `custom`.

Las tarjetas de perfil contienen pautas de observación, sin umbrales numéricos de
humedad inventados. Los límites locales se establecen tras calibración y varios
ciclos de riego. El panel muestra observaciones y datos ausentes, sin una puntuación
de vitalidad o diagnóstico que estos sensores no pueden sustentar.

## Transporte y almacenamiento

HTTP JSON v1 se mantiene simple para depurar, reintentar e integrar después. No se
necesita broker, cloud, GPU ni suscripción. Un futuro adaptador MQTT puede publicar
el mismo contrato sin cambiar el significado de medidas. Wi-Fi requiere cobertura
2,4 GHz en cada nodo: comprobarla con vegetación húmeda. No se promete cobertura de
huerta grande; una red LoRa exigiría radio, gateway y firmware distintos.

Clave administrador distinta de claves de nodo; el servidor solo guarda el hash
SHA256 de tokens aleatorios de nodo. Los secretos reales van en `data/` y cabeceras
locales ignoradas por Git. Las fotos se limitan por bytes y dimensiones antes de
decodificarse. La API rechaza JSON duplicado, valores no finitos y campos extra.
No hay inscripción abierta de dispositivos ni contraseñas predeterminadas.

El sensor conserva 12 muestras en RAM y descarta la más antigua al llenarse; se
pierden al cortar alimentación. Cada muestra incluye `observed_at` si conoce UTC,
además de `uptime_ms`. La hora de recepción se almacena separada. Si no se conoce
fecha de muestreo el panel advierte la incertidumbre. Las muestras atrasadas no
se presentan como estado actual. Los reintentos mantienen la misma identidad y
contenido. Una secuencia con contenido distinto devuelve 409.

Por nodo se conservan las 10 000 últimas lecturas (~34 días a cinco minutos), la
última foto y una referencia de tarjeta. No hay archivo histórico de imágenes ni
automatización de riego. Se mantiene registro de muestras manuales de laboratorio.
Para conservar más historial, cambiar la política y medir tamaño/coste. Para copias
consistentes se utiliza `SQLite.Connection.backup`, también con WAL activo.

## Equipo anfitrión y futura PS4

El servidor funciona en Python 3.11+ con paquetes de su plataforma. Se entrega
Docker Compose como opción Linux, pendiente de ejecutar donde haya Docker. La PS4
no se modifica ni se da por compatible: otro día habrá que comprobar modelo,
firmware, posibilidad real de Linux, arquitectura, red y persistencia. El servidor
no depende de la consola y puede funcionar antes en este PC u otro equipo Linux.

## Intemperie y alimentación

Primera versión USB 5 V con fuente seca y cable de baja tensión. Ningún cálculo de
autonomía está validado. Solar/batería queda para después de medir corriente real,
arranques, pérdidas y temperaturas. No se ha diseñado un cargador de litio exterior.
El ESP32 y su antena permanecen sobre tierra; solo entran las zonas aptas de las sondas.
Caja UV comercial, junta, prensaestopas y visera son la solución recomendada. Hay
también una cápsula imprimible experimental y soportes originales en OpenSCAD/STL.

## Evolución verificable

1. Una unidad USB con humedad cruda y temperatura; medir y calibrar.
2. Ensayar mecánica vacía, completar piloto exterior y ajustar umbrales.
3. Añadir cámara fija y validar ocupación con fotos reales separadas del desarrollo.
4. Replicar nodos y medir pérdidas de red y mantenimiento.
5. Evaluar pH/EC continuo de suelo y solar con referencias y consumo reales.
6. Trasladar servidor al anfitrión elegido cuando esté preparado.
