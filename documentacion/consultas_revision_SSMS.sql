-- Proyecto BI Olist: revisión del Data Warehouse en SSMS
USE OlistDW;
GO
-- 1) Filas por tabla del modelo estrella
SELECT t.name AS tabla,
       CASE WHEN t.name LIKE 'Fact%' THEN 'Hechos' WHEN t.name LIKE 'Dim%' THEN 'Dimensión' ELSE 'Control' END AS tipo,
       SUM(p.rows) AS filas
FROM sys.tables t
JOIN sys.partitions p ON p.object_id = t.object_id AND p.index_id IN (0, 1)
GROUP BY t.name
ORDER BY tipo DESC, tabla;

-- 2) Valores de control del proyecto
SELECT COUNT(*) AS items_vendidos,
       COUNT(DISTINCT order_id) AS pedidos,
       SUM(precio) AS ventas_productos,
       SUM(flete) AS flete_total
FROM dbo.Fact_Ventas;

-- 3) Ventas por año (join hechos + dimensión tiempo)
SELECT t.anio, COUNT(DISTINCT f.order_id) AS pedidos, SUM(f.precio) AS ventas
FROM dbo.Fact_Ventas f
JOIN dbo.Dim_Tiempo t ON t.tiempo_key = f.tiempo_key
GROUP BY t.anio
ORDER BY t.anio;
