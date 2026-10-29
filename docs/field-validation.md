# Puertas de validación física

**Estado inicial: todas pendientes.** Compilar firmware, exportar STL o pasar pruebas con datos simulados no demuestra precisión de sensores, estanqueidad, autonomía ni rendimiento con insectos reales. Completar una ficha por unidad y conservar evidencia.

| Paso | Prueba | Criterio de paso propuesto | Evidencia |
|---|---|---|---|
| 1 | Multímetro sin tensión y luego alimentación | Sin corto; polaridad y tensiones dentro de especificación; ADC tras divisor ≤1,5 V para salida ≤3 V | Fotos, tensiones, modelo de placa |
| 2 | Sensores en banco | Lecturas estables y repetibles; desconexión visible como error/desconocido, nunca cero ficticio | Registro serial y API |
| 3 | Temperatura de raíz | Comparación en varios puntos del rango de uso con termómetro conocido; tolerancia definida antes según ambos equipos | Tabla de errores y tiempos de estabilización |
| 4 | Humedad, mismo sustrato | Dos referencias separadas y al menos 15 muestras por punto; tres ciclos húmedo/seco con tendencia coherente | Crudos, calibración, profundidad, masa opcional |
| 5 | Reinicio y Wi-Fi ausente | Reinicia sin colgarse; respeta timeouts; servidor deja visible antigüedad; recuperar enlace no mezcla IDs | Cortes controlados y trazas |
| 6 | Ajuste mecánico | Sin presión sobre PCB/cámara; cable sujeto; juntas continuas; ventana y pasos cerrados | Fotos antes de cerrar |
| 7 | Lluvia con caja vacía | Papel interior permanece seco en ensayo registrado; revisar juntas antes de poner electrónica | Tiempo, dirección/caudal aproximados, fotos |
| 8 | Ciclos térmicos supervisados | Registrar sol/sombra, máximos internos y condensación; no sobrepasar especificaciones de ningún componente | Registro de al menos 7 días |
| 9 | Consumo | Medir actividad, captura, reposo y reconexión por la entrada real de alimentación | Corriente/tiempo y cálculo de autonomía |
| 10 | Cámara con tarjeta real | ROI completa y enfocada; lectura inválida bajo desenfoque/ausencia; verificar error manual | Fotos limpia, 10/25/50 % cubiertas, reflejos y sombra |
| 11 | Muestreo pH/EC | Buffers/patrón apropiados, método/temperatura/unidad registrados, repetibilidad y error documentados | Ficha del instrumento y muestras |
| 12 | Piloto exterior | 14–30 días, revisión de sonda/corrosión, pérdidas y mantenimiento | Informe de incidencias antes de replicar |

El ensayo de lluvia propuesto es una comprobación de prototipo, **no certificación IP**. No realizar inmersión ni prueba con red eléctrica. Si aparece humedad dentro, desconectar y corregir el cierre antes de repetir.

## Verificación de humedad

Comparar `soil_raw` y el índice con observación de sustrato; no convertir el índice en VWC. Preparar sustrato sin planta para obtener referencia seca sin dañarla. Fijar profundidad y compactación. Poner en cuarentena cualquier sensor cuya deriva sea comparable a la diferencia entre estados de riego. La tolerancia debe salir del uso y de las mediciones de referencia, no de una cifra inventada en el README.

Tras fertilizar o cambiar agua/sustrato, comprobar si se altera lectura sin cambio proporcional de humedad. Repetir calibración cuando cambie sonda, divisor, placa, profundidad o sustrato. Registrar lecturas fuera de rango y cables sueltos; no suponer que un único valor ADC detecta todos los fallos de sonda.

## Verificación de trampa

Crear un conjunto etiquetado de al menos 30 fotos reales que cubra las condiciones de uso. Separar pruebas de desarrollo y validación; incluir tarjeta ausente, mojada, polvo, hojas, sombra, reflejos, sobreexposición, desenfoque, movimiento y distintos tamaños de insecto. Dos personas o dos recuentos independientes pueden ayudar a estimar la incertidumbre de la referencia manual.

Medir error de ocupación en puntos porcentuales y tasa de imágenes inválidas. Como objetivo inicial de ingeniería, intentar error absoluto medio ≤5 puntos en imágenes válidas; **no está logrado ni garantizado**. Si el objetivo falla, mejorar iluminación/fijación o mostrar solo tendencias con revisión humana. La ocupación no mide adhesividad ni especies y no se transforma en una recomendación de pesticida.

Una cara fotografiada no informa de la otra. Al sustituir tarjeta se registra nueva referencia y nueva fecha; comparar «capturas nuevas» solo dentro del mismo periodo de tarjeta y condiciones comparables.

## Plantilla de registro

```text
Fecha/hora y responsable:
ID nodo / firmware / revisión PCB:
Sensores / lotes / cableado:
Planta / sustrato / profundidad:
Caja / material / junta / prensaestopas:
Alimentación / tensiones / corrientes:
Calibración humedad (dry_raw / wet_raw / fecha):
Instrumento referencia y calibración:
Condiciones ambientales / fotos:
Prueba y criterio predefinido:
Resultado medido:
Incidencia / acción / repetición:
Paso aceptado o rechazado:
```

Mantener datos de campo en almacenamiento privado o en un conjunto anonimizado revisado; no subir SSID, claves, tokens, localización doméstica o fotos con personas por defecto.
