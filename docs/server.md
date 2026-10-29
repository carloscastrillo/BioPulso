# Ejecutar el servidor y probar BioPulso

## En este PC, sin comprar piezas

Desde PowerShell en la carpeta del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe tools/manage.py init
.\.venv\Scripts\python.exe tools/manage.py serve
```

Abrir `http://127.0.0.1:8000`. Copiar la clave del archivo privado
`data/admin-token.txt` en el panel. No se imprime en los registros ni se sube a Git.
La clave se mantiene en memoria en la página; recargar o salir exige introducirla
de nuevo. No guardar la clave administrador en un dispositivo.

En otra terminal del mismo directorio:

```powershell
.\.venv\Scripts\python.exe tools/simulate.py
```

Se crean tres nodos de suelo y una cámara, con etiquetas `[SIMULADO]`, 72 lecturas
y dos imágenes sintéticas (tarjeta limpia y marcada al 10 %). No son mediciones
reales. Repetir simulación añade lecturas, conserva identidades y recalibra solo la
trampa `demo-trampa`. No usar ese identificador para hardware real. El historial
de demo incluye fechas simuladas cada cinco minutos, enviadas juntas.

## Añadir hardware

1. En el panel pulsar «Añadir dispositivo». ID minúsculo sin espacios, como
   `albahaca-01`; elegir sensor o cámara y perfil. Para otra especie usar «Otra
   especie / perfil propio» y escribirla en el nombre. El perfil se cambia después.
2. Copiar el token del nodo; solo se muestra al crearlo. Configurar la cabecera
   local del [sensor](sensor-node.md) o de la [cámara](trap-camera.md).
3. Para que una placa alcance el PC, utilizar la IP LAN real del PC y ejecutar el
   servidor con `--host 0.0.0.0`. El enlace `127.0.0.1` es exclusivo del PC. Permitir
   puerto en la red privada de Windows si hace falta. La apertura de firewall no
   se ha automatizado en este proyecto.
4. HTTP solo está habilitado conscientemente para banco en IP privada. Para
   operación usar HTTPS con un certificado confiable y nombre que coincida.
   No publicar el puerto 8000 del servidor directamente en Internet.
5. Esperar medidas, calibrar la sonda, fijar umbrales locales y completar piloto.

El panel permite perfiles, límites de humedad, umbral visual de trampa, fotografía
de referencia, ROI y registro puntual de pH/EC. Tras cambiar ajustes, volver a abrir
detalle para consultar el estado actualizado.

## HTTPS local verificable

El servidor admite TLS directamente a través de Uvicorn. Preparar una CA local y
un certificado de servidor con SAN del nombre elegido, por ejemplo
`biopulso.home.arpa`, usando el gestor de certificados de la red o OpenSSL.
Mantener la clave privada del servidor en el equipo anfitrión. Resolver ese nombre
por DNS de la LAN y sincronizar hora de placas por NTP. Añadir la CA pública a los
equipos que acceden al panel y a `BIOPULSO_ROOT_CA`/`SERVER_ROOT_CA` del firmware.

Con archivos de certificado y clave existentes:

```powershell
$env:PYTHONPATH='server'
$env:BIOPULSO_ADMIN_TOKEN=[IO.File]::ReadAllText((Join-Path (Get-Location) 'data/admin-token.txt')).Trim()
.\.venv\Scripts\python.exe -m uvicorn biopulso.app:create_app --factory --host 0.0.0.0 --port 8443 --ssl-certfile data/server.crt --ssl-keyfile data/server.key --no-access-log
```

URL del nodo: `https://biopulso.home.arpa:8443`. Un proxy inverso con CA propia o
certificado público es otra opción. Se ha compilado el uso de CA en firmware,
pero no se ha probado una negociación TLS con placas reales. El nombre mostrado
es ilustrativo; no se ha configurado DNS, CA, certificado ni router en tu red.

## Copias y traslado

```powershell
.\.venv\Scripts\python.exe tools/manage.py backup --output .tools/biopulso-backup.sqlite3
```

El destino debe ser nuevo; no se sobrescriben copias. La copia SQLite incluye
coherentemente WAL. Guardar también la clave administrador por separado. Para
restaurar: parar servidor, conservar la base anterior, poner la copia como
`data/biopulso.sqlite3` y arrancar. No reemplazar una base con el proceso abierto.

Si se pierde el token de un nodo, un administrador puede rotarlo con
`POST /api/v1/nodes/<id>/rotate-token`; el anterior queda invalidado. Cambiarlo
también en el dispositivo. La recuperación de clave administrador requiere acceso
local al archivo/variable y reiniciar servidor; no existe puerta trasera web.

## Linux / contenedor futuro

`requirements-runtime.txt` fija dependencias de ejecución; `requirements-lock.txt`
añade herramientas de desarrollo y compilación. Python 3.12 es la versión probada.
Se incluye `Dockerfile` y `compose.yaml` con volumen persistente y puerto ligado a
loopback. Definir `BIOPULSO_ADMIN_TOKEN` aleatorio antes de `docker compose up --build`.
El contenedor y una PS4 concreta están **pendientes de ejecución**, pues aquí no
hay Docker disponible ni se ha preparado la consola.

El diseño no exige PS4. Una futura instalación Linux compatible puede recibir el
mismo repositorio, base y CA. Validar primero arquitectura, paquetes, red, disco,
reloj y copias. La preparación de la PS4 se deja para otro día según lo solicitado.

## Pruebas de desarrollo

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check server tests tools
.\.venv\Scripts\python.exe tools/check_meshes.py
node --check server/biopulso/static/app.js
.\.venv\Scripts\python.exe -m platformio run -d firmware/sensor
.\.venv\Scripts\python.exe -m platformio run -d firmware/camera
```

En un entorno Windows aislado puede hacer falta ejecutar pytest con `--basetemp`
dentro del proyecto. Si la red instala una CA de empresa/antivirus, usar la CA de
confianza adecuada en las herramientas; nunca desactivar verificación TLS.
`tools/windows_ca.py` facilita un bundle público para ese caso en Windows.

La prueba opcional de navegador usa Playwright en `.tools/browser`, con Chromium
instalado; `tools/browser_check.cjs` comprueba la demo, historia, cámara y móvil.
Las capturas en esta entrega son de datos simulados. No incluye prueba de radio,
lectura eléctrica, sensores, lluvia ni detección de insectos reales.
