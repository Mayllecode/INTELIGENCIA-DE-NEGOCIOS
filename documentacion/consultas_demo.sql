/* =====================================================================
   Proyecto BI Olist · Consultas para la demostración en SSMS
   Abre este archivo en SSMS (Archivo > Abrir > Archivo), selecciona UNA
   consulta y pulsa F5 (o "Ejecutar"). Ejecuta solo lo seleccionado.
   ===================================================================== */

/* ---------- 1. Las bases del proyecto ---------- */
SELECT name AS base_de_datos, create_date AS creada
FROM sys.databases
WHERE name IN ('OlistDB', 'OlistDW');

/* ---------- 2. OlistDB: tablas por esquema y filas ----------
   dbo        = los 9 CSV tal como llegan
   etl_python = las mismas tablas ya validadas por el ETL de Python */
USE OlistDB;
SELECT s.name AS esquema, t.name AS tabla, SUM(p.rows) AS filas
FROM sys.tables t
JOIN sys.schemas s    ON s.schema_id = t.schema_id
JOIN sys.partitions p ON p.object_id = t.object_id AND p.index_id IN (0, 1)
GROUP BY s.name, t.name
ORDER BY t.name, s.name;

/* ---------- 3. OlistDB: columnas de una tabla original ---------- */
USE OlistDB;
SELECT COLUMN_NAME AS columna, DATA_TYPE AS tipo, IS_NULLABLE AS admite_nulos
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'dbo' AND TABLE_NAME = 'olist_order_items_dataset'
ORDER BY ORDINAL_POSITION;

/* ---------- 4. Qué cambió la limpieza de Python ----------
   geolocalización: se eliminan las filas repetidas exactas */
USE OlistDB;
SELECT 'dbo (crudo)' AS origen, COUNT(*) AS filas FROM dbo.olist_geolocation_dataset
UNION ALL
SELECT 'etl_python (limpio)', COUNT(*) FROM etl_python.olist_geolocation_dataset;

/* ---------- 5. OlistDW: tablas del modelo estrella y filas ---------- */
USE OlistDW;
SELECT t.name AS tabla,
       CASE WHEN t.name LIKE 'Fact%' THEN 'Hechos'
            WHEN t.name LIKE 'Dim%'  THEN 'Dimensión'
            WHEN t.name LIKE 'Mineria%' THEN 'Minería'
            ELSE 'Control' END AS tipo,
       SUM(p.rows) AS filas
FROM sys.tables t
JOIN sys.partitions p ON p.object_id = t.object_id AND p.index_id IN (0, 1)
GROUP BY t.name
ORDER BY tipo DESC, t.name;

/* ---------- 6. OlistDW: columnas de la tabla de hechos ---------- */
USE OlistDW;
SELECT COLUMN_NAME AS columna,
       DATA_TYPE + CASE WHEN DATA_TYPE = 'decimal'
                        THEN '(' + CAST(NUMERIC_PRECISION AS varchar) + ',' + CAST(NUMERIC_SCALE AS varchar) + ')'
                        ELSE '' END AS tipo
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'Fact_Ventas'
ORDER BY ORDINAL_POSITION;

/* ---------- 7. OlistDW: claves primarias y foráneas (la "estrella") ---------- */
USE OlistDW;
SELECT fk.name AS clave_foranea,
       OBJECT_NAME(fk.parent_object_id)     AS tabla_hechos,
       COL_NAME(fc.parent_object_id, fc.parent_column_id) AS columna,
       OBJECT_NAME(fk.referenced_object_id) AS dimension
FROM sys.foreign_keys fk
JOIN sys.foreign_key_columns fc ON fc.constraint_object_id = fk.object_id
ORDER BY dimension;

/* ---------- 8. Una fila de hechos con sus 4 dimensiones ---------- */
USE OlistDW;
SELECT TOP 5
       f.order_id, f.order_item_id,
       t.fecha, c.customer_state AS estado_cliente,
       p.categoria_en AS categoria, v.seller_state AS estado_vendedor,
       f.precio, f.flete, f.review_score
FROM dbo.Fact_Ventas f
JOIN dbo.Dim_Tiempo   t ON t.tiempo_key   = f.tiempo_key
JOIN dbo.Dim_Cliente  c ON c.cliente_key  = f.cliente_key
JOIN dbo.Dim_Producto p ON p.producto_key = f.producto_key
JOIN dbo.Dim_Vendedor v ON v.vendedor_key = f.vendedor_key
ORDER BY f.venta_key;

/* ---------- 9. Control de calidad del ETL ----------
   Esperado: 112650 ítems · 98666 pedidos · 13591643.70 · 0 duplicados */
USE OlistDW;
SELECT COUNT(*)                 AS items,
       COUNT(DISTINCT order_id) AS pedidos,
       SUM(precio)              AS ventas_netas,
       COUNT(*) - (SELECT COUNT(*) FROM (SELECT DISTINCT order_id, order_item_id FROM dbo.Fact_Ventas) x) AS duplicados
FROM dbo.Fact_Ventas;

/* ---------- 10. Ventas por año (cuadra con Power BI y el reporte SSRS) ---------- */
USE OlistDW;
SELECT t.anio, COUNT(*) AS items, COUNT(DISTINCT f.order_id) AS pedidos, SUM(f.precio) AS ventas_netas
FROM dbo.Fact_Ventas f
JOIN dbo.Dim_Tiempo t ON t.tiempo_key = f.tiempo_key
GROUP BY t.anio
ORDER BY t.anio;

/* ---------- 11. Por qué valor_pago no se suma directo ----------
   El pago es del PEDIDO y se repite en cada ítem: se cuenta una vez por pedido */
USE OlistDW;
SELECT SUM(valor_pago) AS suma_directa_incorrecta,
       (SELECT SUM(p) FROM (SELECT order_id, MAX(valor_pago) AS p FROM dbo.Fact_Ventas GROUP BY order_id) x) AS total_pagado_correcto
FROM dbo.Fact_Ventas;

/* ---------- 12. Minería: tablas que crea el notebook ---------- */
USE OlistDW;
SELECT riesgo, COUNT(*) AS pedidos, AVG(CAST(mala_resena AS float)) AS pct_mala_resena_real
FROM dbo.Mineria_RiesgoPedido
GROUP BY riesgo, orden_riesgo
ORDER BY orden_riesgo;

SELECT segmento, COUNT(*) AS clientes, AVG(monto) AS gasto_medio
FROM dbo.Mineria_SegmentoCliente
GROUP BY segmento
ORDER BY clientes DESC;

SELECT TOP 5 antecedente, consecuente, confianza, lift
FROM dbo.Mineria_Reglas
WHERE tipo = N'Condiciones y reseña'
ORDER BY lift DESC;
