# Mecánica BioPulso

Diseño original paramétrico en `biopulso.scad`, en milímetros. Es un prototipo sin ensayo físico ni clasificación IP. Para exterior permanente se recomienda caja comercial de policarbonato UV con junta y prensaestopas; las piezas impresas aportan soporte, visera y sujeción de la trampa. PLA se reserva para comprobar formas en interior; preferir ASA para sol o PETG en ubicación protegida.

![Vista explotada digital de la cápsula](renders/assembly.png)

La vista es un render del CAD, no una fotografía de una unidad construida.

## Archivos y piezas

| `part` | Función | Cantidad |
|---|---|---:|
| `base` | Cápsula experimental 100 × 76 × 44 mm, cuatro entradas | 1 |
| `lid` | Tapa con orejas M3 fuera del canal de junta | 1 |
| `tray` | Bandeja 78 × 54 mm con ranuras de bridas | 1 |
| `hood` | Visera ventilada independiente, para sujetar a estaca | 1 |
| `stake` | Estaca plana de 220 mm, uso experimental | 1 |
| `trap_frame` | Marco abierto de tarjeta de 100 × 150 mm | 1 |
| `trap_clip` | Pinza giratoria con tornillo M3 | 4 |
| `camera_bracket` | Brazo plano ajustable, longitud inicial 300 mm | 1 |
| `assembly` | Vista explotada de caja/visera/estaca | solo visualizar |

No imprimir `assembly` como un único sólido. El brazo de 300 mm puede no caber en la cama: cambiar `arm_length`, imprimir diagonal si cabe o usar una pletina comercial. La tarjeta y distancia son parámetros, no un requisito de compra de ese tamaño. La cámara necesita una caja aparte con ventana sellada; el brazo no es una carcasa.

## Exportar y revisar

Instalar [OpenSCAD](https://openscad.org/downloads.html), abrir el archivo, seleccionar `part` y pulsar F6 antes de exportar STL. Por CLI:

```powershell
openscad -o hardware/base.stl -D 'part="base"' hardware/biopulso.scad
openscad -o hardware/lid.stl -D 'part="lid"' hardware/biopulso.scad
```

Impresión inicial propuesta: boquilla 0,4 mm, capa 0,2 mm, 5 perímetros y 5 capas superiores/inferiores. Seguir perfil del filamento, especialmente ASA y ventilación. Orientar fondo de base en cama; tapa con cara exterior abajo; bandeja y estaca planas. La visera y pinza pueden requerir soportes o reorientación. No se aporta G-code porque depende de impresora/material.

## Ajustes obligatorios antes de imprimir todo

1. Medir PCB y conectores. La bandeja sujeta por bridas y no presupone agujeros universales. Una DevKit de 55 × 28 mm es la envolvente inicial de diseño, **no** la medida garantizada de toda placa vendida como ESP32.
2. Comprobar holgura de al menos 15 mm alrededor de la zona de antena; desplazar placa/cableado en la bandeja si es necesario. No situar batería, tornillo grande ni metal junto a antena.
3. Ajustar `gland_sensor_d` y `gland_power_d` al plano de los prensaestopas adquiridos. Los valores 12,4 y 16,4 mm son holguras iniciales; las roscas no se imprimen. Medir diámetro de cable y espesor admisible de pared. Una entrada sin usar necesita tapón con junta.
4. El canal de junta tiene 2 mm de ancho y 1,4 mm de profundidad. Probar cordón comercial de silicona de 2 mm y cierre antes de comprometer el diseño. Unión del cordón y compresión deben ensayarse; no asumir sellado por el nombre del material.
5. Cerrar con cuatro tornillos pasantes M3, arandelas y tuercas exteriores; longitud inicial M3×16, verificar pila real. La bandeja usa cuatro M3 cortos en pilotos de 2,6 mm: comprobar primero en una probeta; no perforar el fondo.
6. El soporte de cámara usa bridas y agujeros M5 para acoplarse a una escuadra/abrazadera de estaca adquirida; esa escuadra metálica y fijaciones no forman parte del STL. Ajustar inclinación y distancia con tarjeta real.

La estaca impresa es experimental: para viento y huerta conviene bambú o fibra de vidrio y abrazaderas. No clavar sensores tirando del cable ni empujar la caja contra piedras. Ver [montaje](../docs/assembly.md), [lista de piezas](../docs/bom.md) y [pruebas físicas](../docs/field-validation.md).
