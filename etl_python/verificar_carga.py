"""Comprobar que el DW reconstruido coincide con sus fuentes originales."""
import json
from pathlib import Path

from etl import BASE, HEADERS, connect, load_config


def verify():
    config = load_config(BASE / "config.json")
    controls = {}
    with connect(config) as connection:
        cursor = connection.cursor()
        for table in HEADERS:
            controls[table] = {
                "original_rows": cursor.execute(f"SELECT COUNT_BIG(*) FROM dbo.[{table}]").fetchone()[0],
                "prepared_rows": cursor.execute(f"SELECT COUNT_BIG(*) FROM etl_python.[{table}]").fetchone()[0],
            }
        source_items, source_sales = cursor.execute("SELECT COUNT_BIG(*), SUM(CAST(price AS decimal(18,2))) FROM dbo.olist_order_items_dataset").fetchone()
        fact_items, fact_sales, orders = cursor.execute("SELECT COUNT_BIG(*), SUM(CAST(precio AS decimal(18,2))), COUNT(DISTINCT order_id) FROM OlistDW.dbo.Fact_Ventas").fetchone()
        duplicates = cursor.execute("SELECT COUNT(*) FROM (SELECT order_id,order_item_id FROM OlistDW.dbo.Fact_Ventas GROUP BY order_id,order_item_id HAVING COUNT(*)>1) d").fetchone()[0]
        orphans = cursor.execute("SELECT COUNT(*) FROM OlistDW.dbo.Fact_Ventas f LEFT JOIN OlistDW.dbo.Dim_Cliente c ON f.cliente_key=c.cliente_key LEFT JOIN OlistDW.dbo.Dim_Producto p ON f.producto_key=p.producto_key LEFT JOIN OlistDW.dbo.Dim_Vendedor v ON f.vendedor_key=v.vendedor_key LEFT JOIN OlistDW.dbo.Dim_Tiempo t ON f.tiempo_key=t.tiempo_key WHERE c.cliente_key IS NULL OR p.producto_key IS NULL OR v.vendedor_key IS NULL OR t.tiempo_key IS NULL").fetchone()[0]
        controls["dw"] = {"item_rows": fact_items, "orders": orders, "product_sales": str(fact_sales), "source_sales": str(source_sales), "duplicate_order_items": duplicates, "orphan_keys": orphans}
        assert source_items == fact_items, "No coincide la cantidad de ítems"
        assert source_sales == fact_sales, "No coincide el importe de productos"
        assert duplicates == orphans == 0, "Problema de integridad en el DW"
    report = BASE / "salidas" / "verificacion_dw.json"
    report.write_text(json.dumps(controls, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(controls["dw"], ensure_ascii=False))
    print("Verificación completa:", report)


if __name__ == "__main__":
    verify()
