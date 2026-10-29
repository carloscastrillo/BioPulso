# BioPulso — plan de entrega

## Revisión de coste sin recortar funciones

- [x] Implementar controladora compartida de hasta cuatro puntos de suelo.
- [x] Mantener IDs, tokens, calibración, temperatura e historial por planta.
- [x] Rehacer README y presupuesto distinguiendo núcleo, funciones compartidas y pendientes.
- [x] Compilar ambos modos, probar aislamiento y publicar en GitHub.

- [x] Elegir nombre con el usuario y verificar acceso a su cuenta personal.
- [x] Contrastar sensores, límites agronómicos, costes y diseño exterior con fuentes primarias.
- [x] Definir contrato de datos versionado, identificación de nodos y seguridad.
- [x] Construir servidor local, panel, perfiles de plantas y simulador multinodo.
- [x] Implementar firmware de nodo ESP32 y cámara opcional.
- [x] Implementar análisis calibrado de ocupación de trampa y sus pruebas.
- [x] Entregar BOM, cableado, carcasa paramétrica y guía de montaje/calibración.
- [x] Ejecutar pruebas de software, compilaciones y demostración de extremo a extremo.
- [x] Revisar privacidad y secretos, publicar commits y verificar remoto.

## Alcance y límites

Proyecto de prototipo reproducible. El montaje físico, la respuesta real de sensores,
la autonomía, la precisión agronómica y la resistencia a intemperie requieren piezas
y ensayos. No se considerarán validados por pasar pruebas de software. PS4 se deja
como posible anfitrión Linux futuro, sin modificar la consola en esta entrega.

## Revisión

Revisión inicial: 57 pruebas pasadas, ambos firmwares compilados, ocho STL cerrados y demo HTTP con
cuatro nodos. Navegador de escritorio/móvil comprobado. Las validaciones físicas
siguen pendientes y constan en docs/field-validation.md. Publicado en el repositorio
personal privado carloscastrillo/BioPulso. CI remota 40852841350: software y ambos
firmwares correctos. Commit de código verificado: 2648c18. La entrega digital no
se confunde con un aparato físicamente ensamblado.

Revisión de coste/README: modo hub hasta cuatro puntos con sondas independientes,
58 pruebas pasadas y CI 40871282816 correcta en los cuatro trabajos. Código validado
en commit 5a5d257. Se distingue coste de núcleo y ampliaciones; pH/EC automático
permanece como requisito pendiente y no se presenta el registro manual como equivalente.
