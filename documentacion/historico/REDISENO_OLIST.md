# Rediseño oscuro de Olist

Implementado sobre `Dashboard_Olist_Final.pbip`, conservando los identificadores y el orden de las siete páginas. El PBIX anterior no contiene este rediseño.

## Contenido entregado

- Lienzo 1600 × 900, tema oscuro, Segoe UI y colores semánticos.
- Navegación superior a las siete páginas y botón nativo **Limpiar segmentadores** en cada página.
- Año, trimestre, mes, estado del cliente y categoría sincronizados en las siete páginas; selección múltiple y búsqueda habilitadas.
- Filtros locales de ciudad, grupo de satisfacción y estado del vendedor en las páginas 4, 5 y 6, respectivamente.
- Resumen con cuatro indicadores, tendencia y rankings; tendencia con promedio móvil y matriz mensual; productos con ABC, Pareto, Top 10, treemap y dispersión.
- Geografía con matriz de calor estado–mes, desglose estado→ciudad, flete y origen–destino. Se utiliza la alternativa prevista al mapa por el problema previo de acceso/inicio de sesión.
- Satisfacción con cobertura de reseñas, anillo, estrellas, categorías con ≥200 pedidos, dispersión y árbol de descomposición.
- Vendedores con actividad, concentración, tabla, dispersión con ≥10 pedidos y distribución por estado.
- Hallazgos con cuatro cifras destacadas y tres recomendaciones; las referencias nacionales e históricas explican qué filtros ignoran.

Las categorías y nombres de meses originales se conservan como datos. Los filtros y el orden de los visuales analíticos reutilizados permanecen idénticos. ABC y Pareto no tienen Top N y reciben el universo de los segmentadores; las selecciones de otros gráficos no recortan su clasificación.

Las 55 medidas originales permanecen intactas. Se agregan seis medidas exclusivamente de presentación: contexto de selección, aclaración del hallazgo histórico y cuatro cifras extraídas de los textos originales para destacarlas. No se modificaron Python, SSIS, relaciones, columnas, consultas de origen ni particiones.

## Verificación realizada

- Esquemas oficiales de PBIR y propiedades de formato: sin errores.
- Referencias de campos/medidas, navegación, sincronización declarada, interacciones, límites y solapamientos de paneles: comprobados.
- Lectura del modelo TMDL mediante MCP: seis tablas, cuatro relaciones y 61 medidas.
- Pareto con todas las categorías, una categoría y varios estados: último acumulado **100 %**. Las participaciones suman 100 %, salvo precisión de coma flotante.
- Noviembre de 2016, periodo existente sin ventas: indicadores vacíos y mensajes de ausencia de datos correctos. La referencia histórica continúa visible, identificada como tal.
- La eliminación semántica de los filtros probados recupera las ventas y pedidos generales.
- El modelo abierto conserva la base de referencia: ventas **R$ 13.591.285,70**, **98.666** pedidos y **112.650** ítems. Se verificó que las expresiones de negocio en los archivos no cambiaron. Las medidas nuevas se probaron mediante `DEFINE`, sin modificar la sesión abierta de Desktop.

Evidencia: `scripts/dark_redesign_validation.json` y `scripts/dark_redesign_data_checks.json`. Construcción reproducible: `scripts/redesign_olist_dark.py`; validación: `scripts/validate_olist_redesign.py`.

## Cargar y revisar en Power BI Desktop

1. Cerrar la versión anterior abierta. Si Desktop ofrece guardar, no sobrescribir los archivos externos del rediseño con esa versión anterior; cualquier cambio manual pendiente debe guardarse aparte.
2. Abrir **Dashboard_Olist_Final.pbip** de esta carpeta. Reabrir permite cargar conjuntamente informe y las medidas auxiliares nuevas. No es necesario iniciar sesión para la matriz geográfica.
3. Revisar las siete páginas con **Ajustar a la página**, especialmente textos, tarjetas de hallazgos, barras y matrices con desplazamiento.
4. Seleccionar una categoría y varios estados, navegar entre páginas y comprobar que los cinco filtros compartidos se conserven. Probar los filtros locales y confirmar que no aparezcan en otras páginas.
5. En Productos, comprobar el final del Pareto al 100 %. Con una sola categoría, el ABC existente puede clasificarla como C porque el acumulado ya supera 95 %; la explicación de Hallazgos respeta esa definición.
6. Probar noviembre de 2016 y **Limpiar segmentadores**. En modo edición, Power BI puede requerir **Ctrl+clic** para activar botones de navegación y acciones.

**Pendiente:** revisión del renderizado y clics reales en Desktop después de cargar el PBIP. La validación de archivos y DAX no sustituye esa revisión. No se usó Computer Use y no se considera verificada la ejecución del ETL por las capturas anteriores.

## Respaldo

Informe y modelo originales completos: `backups/olist-dark-20261020-230259/Project.zip`. El rediseñador siempre lee las plantillas de ese respaldo. No volver a ejecutar los antiguos scripts de creación de páginas sobre el proyecto rediseñado.
