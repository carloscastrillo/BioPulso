# Contrato v1

Servidor FastAPI y SQLite, independiente del equipo anfitrión. HTTP para demo local;
HTTPS y CA de confianza para operación. El firmware no usará setInsecure().

## Autorización

`Authorization: Bearer <token>` en cada petición. Token de administrador separado,
credencial aleatoria distinta por nodo; el servidor guarda SHA256 del token de nodo.
El nodo solo puede escribir sus propias medidas/imágenes. No abre puertos entrantes.

## Lecturas

`POST /api/v1/readings`, JSON (máximo 16 KiB):

```json
{
  "schema_version": 1,
  "node_id": "huerto-01",
  "boot_id": "a1b2c3d4",
  "sequence": 0,
  "uptime_ms": 12345,
  "soil_raw": 2200,
  "soil_moisture_pct": null,
  "soil_temp_c": 20.4,
  "air_temp_c": null,
  "air_humidity_pct": null,
  "illuminance_lux": null,
  "rssi_dbm": -65,
  "calibration_id": null
}
```

Valores ausentes/desconectados: `null`, nunca cero inventado. Porcentaje de humedad
relativo a dos referencias de calibración en ese sustrato; NO contenido volumétrico
ni universal. Si no está calibrado, únicamente `soil_raw`. Firmware no mide pH/EC/NPK.
`observed_at` es opcional, UTC ISO8601 de muestreo o null si no se conoce UTC.
Se guarda separado de la recepción; `uptime_ms` no es timestamp. Medidas atrasadas
o sin fecha de muestreo no se afirman como estado actual. Unicidad
`(node_id, boot_id, sequence)` hace reintentos idempotentes. Estado recibido 201 o
200 si duplicado. 401 token inválido, 403 nodo no propio, 422 datos inválidos.

## Cámara

`POST /api/v1/nodes/{node_id}/trap/image`: cuerpo JPEG (`image/jpeg`), máximo 2 MB,
token del nodo o admin. Captura diaria inicialmente; solo una imagen latest por nodo.
`POST /api/v1/nodes/{node_id}/trap/calibrate`: admin, JSON
`{"roi": [x, y, width, height]}` píxeles para rectángulo interior de tarjeta nueva.
El servidor guarda referencia limpia; rechaza imagen sin amarillo suficiente,
movimiento o iluminación incompatible. Cambiar tarjeta implica recalibrar.
`GET /api/v1/nodes/{node_id}/trap/image`: admin, imagen para panel.

La salida de visión `status` es `ok`, `uncertain` o `uncalibrated`, y
`coverage_pct` es null si incierta. Ocupación visual incluye insectos, polvo y manchas;
no recuento, clasificación ni diagnóstico.

## Administración

`POST /api/v1/nodes`: admin crea identidad, token devuelto una sola vez.
`GET /api/v1/nodes`: listado con última lectura, alerta, perfil y trampa.
`PATCH /api/v1/nodes/{node_id}`: asignar perfil y etiqueta.
También permite `moisture_low`, `moisture_high` (null desactiva),
`stale_after_minutes` y `trap_review_pct` (1–60 %, 15 por defecto). Este último es
un umbral visual de mantenimiento editable, no biológico. Rotación de credencial:
`POST /api/v1/nodes/{node_id}/rotate-token` (admin).
`GET /api/v1/nodes/{node_id}/readings?limit=100`: historial.
`GET /api/v1/profiles`: perfiles editables de referencia, no prescripción universal.
`POST /api/v1/nodes/{node_id}/lab`: admin registra medición manual pH/EC con método,
fecha y unidad. No genera nutrientes ni sustituye análisis de laboratorio.

API y panel no tienen dependencias de PS4. No se configura la consola aquí.

## Controladora compartida

El hub expone hasta cuatro nodos lógicos de tipo sensor. Cada POST conserva el
node_id y token de ese punto; no se autoriza un token general del hub para escribir
otros IDs. El boot_id físico puede coincidir entre esos nodos y la secuencia global
puede saltar números en cada historial. La unicidad incluye node_id, por lo que
se mantienen reintentos y calibraciones individuales sin un nuevo contrato.
