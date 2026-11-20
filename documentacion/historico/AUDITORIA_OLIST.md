# Auditoría y mejoras del dashboard Olist

**Actualización del 19 de octubre de 2026:** se localizaron los CSV y el proyecto SSIS en `D:\practica_BI`. La integración Python y la conciliación posterior están documentadas en `etl_python/README.md`. La suma de productos del origen es R$ 13.591.643,70; se detectó una pérdida previa de R$ 358,00 al convertir importes en SSIS. El paquete corregido requiere ejecutarse desde Visual Studio y actualizar después Power BI. Los valores y las limitaciones de acceso siguientes corresponden a la revisión del 9 de octubre, antes de localizar y conectar esos proyectos.

Aplicadas el 9 de octubre de 2026 mediante PBIR/TMDL. Validación de cálculos por el MCP local de Power BI; sin Computer Use. La apariencia final y la geocodificación del mapa quedan pendientes de comprobar en Power BI después de recargar el proyecto.

## Resultado por página

| Página | Función y mejora |
|---|---|
| 1. Resumen ejecutivo | KPI, comparación por estados y categorías, tendencia mensual. Eje temporal explícito AAAA-MM. Conserva el diseño original. |
| 2. Tendencia y estacionalidad | Matriz mensual, línea con promedio móvil y comparación trimestral. Meses y trimestres ordenados cronológicamente; nota de cobertura. |
| 3. Productos y categorías | Tabla ABC, Pareto completo, Top 10, dispersión precio/volumen y treemap. No se añadió Top N al ABC ni al Pareto. La clase del total queda vacía. |
| 4. Geografía y logística | Nuevo mapa Azure Maps por estado de Brasil, acompañado por barras para comparar valores exactos. Conserva flete relativo, ciudades y matriz vendedor/cliente. |
| 5. Satisfacción del cliente | Nuevo anillo con satisfechos, neutrales e insatisfechos entre pedidos con reseña. Conserva distribución por estrellas, dispersión, categorías y árbol de descomposición. Añade cobertura de reseñas y pedidos sin reseña. |
| 6. Vendedores | Ranking, concentración de ventas, dispersión ventas/calidad y distribución por estado. Conserva mínimo de 10 pedidos para la dispersión. |
| 7. Hallazgos y recomendaciones | Textos con porcentajes observados y respuestas explícitas a selecciones vacías o sin clase A. Distingue referencias históricas/nacionales de la selección actual. |

Año, trimestre y estado del cliente tienen controles visibles vinculados a los mismos grupos de sincronización en las siete páginas. Los grupos ya existían en la primera; se añadieron los controles de las páginas restantes. La interacción real se debe comprobar después de cargar los cambios.

## Comparaciones temporales

Se mantiene toda la historia de ventas. La cobertura irregular no debe confundirse con una caída comercial: septiembre de 2018 tiene un solo pedido y octubre no tiene ventas. El inicio de 2016 también es parcial.

La ventana explícita para comparaciones es enero de 2017 a agosto de 2018. MoM comienza en febrero de 2017; MM3 exige tres meses de esa ventana, por lo que comienza en marzo de 2017. No se muestran variaciones ni MM3 del cierre irregular. Los límites corresponden a esta extracción histórica y deben revisarse si se amplía el origen.

YoY solo compara fechas seleccionadas de enero–agosto de 2018 con las mismas fechas de 2017. El hallazgo histórico enero–agosto ignora año/trimestre deliberadamente y lo declara en su texto. Los hallazgos nacionales de SP ignoran filtros de cliente/estado y también lo declaran.

## Evidencia de datos y pruebas

- 112.650 filas de ítems y 112.650 claves únicas pedido/ítem: no se encontraron duplicados a ese nivel.
- 98.666 pedidos; 97.917 con reseña y 749 sin reseña: cobertura 99,24%.
- El anillo divide los pedidos con reseña en 75.900 satisfechos, 8.085 neutrales y 13.932 insatisfechos. La suma coincide con los 97.917 reseñados.
- Ventas de productos: R$ 13.591.285,70. Total pagado deduplicado por pedido: R$ 15.845.822,42; sumar el pago repetido en cada ítem produciría R$ 20.307.611,93.
- No se encontraron claves de dimensiones huérfanas, puntuaciones fuera de 1–5 ni discrepancias de pago/reseña entre ítems de un mismo pedido en las consultas realizadas.
- 17 categorías A de 72 grupos con ventas concentran 79,62%. El grupo de categoría vacía permanece incluido para no perder sus R$ 185.042,92 de ventas.
- Crecimiento comparable enero–agosto de 2018 respecto de 2017: 137,26%.
- Los hallazgos se probaron sin filtros, con una sola categoría y con un año sin datos. El caso sin clase A muestra una explicación; los textos ya no concatenan cantidades vacías.
- El MCP importó correctamente los archivos TMDL: 6 tablas, 55 medidas y 4 relaciones. Se revisaron referencias de campos, orden de páginas y límites del lienzo en PBIR.

## Alcance de las métricas

“Ventas Netas” conserva su nombre por compatibilidad y significa suma del precio de productos, sin flete. El modelo no aporta ajustes por devoluciones ni estado de cancelación; no equivale a ingreso contable neto.

“Clientes Activos” contaba identificadores asociados a pedidos, no personas únicas. Se ocultó para evitar presentarlo como número de personas y se añadió “Clientes asociados a pedidos”. Sin `customer_unique_id` no se puede calcular recompra ni retención de personas. El índice de satisfacción neta tampoco es NPS.

El flete relativo y la reseña pueden asociarse; esa asociación no demuestra que el flete cause insatisfacción. Las recomendaciones de inventario son propuestas a contrastar con stock, no evidencia de faltantes observados.

## Tablas originales de Olist

No hace falta cargar todas las tablas para tener un proyecto de BI sólido. Deben incorporarse según la pregunta y manteniendo su granularidad.

| Origen adicional/campo | Análisis que habilita | Tratamiento requerido |
|---|---|---|
| `customers.customer_unique_id` | Personas únicas, recompra y retención | Conservar la relación entre identidad única e identificadores de pedido. |
| `orders` con estado y fechas de entrega | Cancelaciones, tiempo de entrega, atraso y puntualidad | Una fila por pedido; usar fechas reales y estimadas, sin multiplicarlas por ítems. |
| `order_payments` con tipo/cuotas | Composición de medios de pago y financiación | Puede haber varios pagos por pedido. Mantener hecho de pagos o agregación adecuada. |
| `geolocation` y prefijos postales | Mapas más detallados y distancia aproximada | Agregar a una ubicación por prefijo antes de relacionar; no cruzar múltiples coordenadas con cada ítem. |
| `order_reviews` con texto/fechas | Análisis de motivos de insatisfacción | Resolver posibles múltiples reseñas por pedido; documentar la regla. |

El mapa por estado utiliza nombres completos con “Brasil”; no requiere inventar latitud/longitud ni incorporar geolocalización postal. Su geocodificación depende de Azure Maps.

No se encontraron los CSV ni el ETL en este directorio. El modelo importa cuatro dimensiones y Fact_Ventas desde `OlistDW`. No se pudo verificar el esquema del SQL Server desde esta sesión; por eso no se añadieron campos de origen no comprobados ni se certificó el linaje completo desde los nueve CSV.

## Cargar la versión actual

Los cambios están en `Dashboard_Olist_Final.pbip` y sus carpetas. Al cambiar también el modelo semántico, volver a abrir el PBIP permite cargar las nuevas columnas y medidas. No sobrescribir estos cambios externos con una versión anterior abierta. Comprobar las siete pestañas, filtros compartidos, mapa, anillo y textos de la página 7; la auditoría no certifica todavía su renderizado.

Respaldo anterior a esta mejora: `backups/olist-audit-20261009-172841/Project.zip`.

## Referencias

- [Microsoft: archivos del proyecto de informe y edición de PBIR](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report).
- [Microsoft: roles y configuración de mapas en PBIR](https://github.com/microsoft/skills-for-fabric/blob/main/skills/powerbi-report-cli/references/authoring/map.md).
- [Microsoft: gráfico circular y de anillo](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-pie-donut-chart).
- [Olist: conjunto original y descripción de datos](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).
