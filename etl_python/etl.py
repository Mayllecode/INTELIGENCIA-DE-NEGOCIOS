"""Olist: extracción, validación, preparación y carga transaccional a SQL Server.

Los CSV y dbo permanecen intactos. SSIS consume OlistDB.etl_python.
Uso: python etl.py validar | comprobar-conexion | ejecutar
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import logging
import math
import re
import sys
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from uuid import uuid4

BASE = Path(__file__).resolve().parent
KEYS = {
    "olist_customers_dataset": ("customer_id",),
    "olist_sellers_dataset": ("seller_id",),
    "olist_products_dataset": ("product_id",),
    "product_category_name_translation": ("product_category_name",),
    "olist_orders_dataset": ("order_id",),
    "olist_order_items_dataset": ("order_id", "order_item_id"),
    "olist_order_payments_dataset": ("order_id", "payment_sequential"),
    "olist_order_reviews_dataset": ("review_id", "order_id"),
    "olist_geolocation_dataset": (),
}
HEADERS = {
    "olist_customers_dataset": "customer_id customer_unique_id customer_zip_code_prefix customer_city customer_state",
    "olist_sellers_dataset": "seller_id seller_zip_code_prefix seller_city seller_state",
    "olist_products_dataset": "product_id product_category_name product_name_lenght product_description_lenght product_photos_qty product_weight_g product_length_cm product_height_cm product_width_cm",
    "product_category_name_translation": "product_category_name product_category_name_english",
    "olist_orders_dataset": "order_id customer_id order_status order_purchase_timestamp order_approved_at order_delivered_carrier_date order_delivered_customer_date order_estimated_delivery_date",
    "olist_order_items_dataset": "order_id order_item_id product_id seller_id shipping_limit_date price freight_value",
    "olist_order_payments_dataset": "order_id payment_sequential payment_type payment_installments payment_value",
    "olist_order_reviews_dataset": "review_id order_id review_score review_comment_title review_comment_message review_creation_date review_answer_timestamp",
    "olist_geolocation_dataset": "geolocation_zip_code_prefix geolocation_lat geolocation_lng geolocation_city geolocation_state",
}
OPTIONAL = set("product_category_name product_name_lenght product_description_lenght product_photos_qty product_weight_g product_length_cm product_height_cm product_width_cm order_approved_at order_delivered_carrier_date order_delivered_customer_date review_comment_title review_comment_message".split())
INTEGER = set("order_item_id payment_sequential payment_installments review_score customer_zip_code_prefix seller_zip_code_prefix product_name_lenght product_description_lenght product_photos_qty product_weight_g product_length_cm product_height_cm product_width_cm".split())
DECIMAL = {"price", "freight_value", "payment_value", "geolocation_lat", "geolocation_lng"}
DATES = set("shipping_limit_date order_purchase_timestamp order_approved_at order_delivered_carrier_date order_delivered_customer_date order_estimated_delivery_date review_creation_date review_answer_timestamp".split())
STATES = set("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())
STATUSES = set("created approved invoiced processing shipped delivered unavailable canceled".split())
TEXT_FIELDS = {"review_comment_title", "review_comment_message"}
ID_FIELDS = {"customer_id", "customer_unique_id", "seller_id", "product_id", "order_id", "review_id"}
FK = {
    "olist_orders_dataset": {"customer_id": "olist_customers_dataset"},
    "olist_order_items_dataset": {"order_id": "olist_orders_dataset", "product_id": "olist_products_dataset", "seller_id": "olist_sellers_dataset"},
    "olist_order_payments_dataset": {"order_id": "olist_orders_dataset"},
    "olist_order_reviews_dataset": {"order_id": "olist_orders_dataset"},
}


def normalize(field: str, value: str) -> str:
    """No inventar fechas, reseñas, importes ni dimensiones faltantes."""
    if value is None:
        raise ValueError("cantidad de campos inválida")
    value = value if field in TEXT_FIELDS else value.strip()
    if not value.strip():
        if field not in OPTIONAL:
            raise ValueError("valor requerido vacío")
        return ""
    if field in ID_FIELDS and not re.fullmatch(r"[0-9a-f]{32}", value):
        raise ValueError("identificador Olist inválido")
    if field.endswith("_state"):
        value = value.upper()
        if value not in STATES:
            raise ValueError("estado de Brasil inválido")
    if field == "order_status" and value not in STATUSES:
        raise ValueError("estado de pedido inválido")
    if field in INTEGER | DECIMAL:
        try:
            number = Decimal(value)
        except InvalidOperation as exc:
            raise ValueError("número inválido") from exc
        if not number.is_finite():
            raise ValueError("número no finito")
        if field in INTEGER:
            if number != number.to_integral_value():
                raise ValueError("se esperaba entero")
            number = int(number)
            if number < 0:
                raise ValueError("entero negativo")
            if field == "review_score" and not 1 <= number <= 5:
                raise ValueError("reseña fuera de 1–5")
            if field in {"order_item_id", "payment_sequential"} and number < 1:
                raise ValueError("secuencia menor que 1")
            if field.endswith("zip_code_prefix") and number > 99999:
                raise ValueError("prefijo postal fuera de rango")
            return str(number)
        if field == "geolocation_lat" and not -90 <= number <= 90:
            raise ValueError("latitud fuera de rango")
        if field == "geolocation_lng" and not -180 <= number <= 180:
            raise ValueError("longitud fuera de rango")
        if field not in {"geolocation_lat", "geolocation_lng"} and number < 0:
            raise ValueError("importe negativo")
        if field in {"price", "freight_value", "payment_value"} and number != number.quantize(Decimal("0.01")):
            raise ValueError("importe con más de dos decimales")
        return format(number, "f")
    if field == "geolocation_zip_code_prefix":
        if not value.isdigit() or len(value) > 5:
            raise ValueError("prefijo postal inválido")
        return value.zfill(5)
    if field in DATES:
        try:
            parsed = datetime.fromisoformat(value)
        except ValueError as exc:
            raise ValueError("fecha inválida") from exc
        if parsed.tzinfo is not None:
            raise ValueError("zona horaria no prevista en este origen")
        return parsed.isoformat(sep=" ", timespec="seconds")
    return value


def load_config(path: Path) -> dict:
    config = json.loads(path.read_text(encoding="utf-8-sig"))
    for name in ("output_dir", "source_dir"):
        value = Path(config[name])
        config[name] = value if value.is_absolute() else path.parent / value
    if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", config["prepared_schema"]):
        raise ValueError("Nombre de esquema inválido")
    return config


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def prepare(config: dict, folder: Path) -> dict:
    folder.mkdir(parents=True, exist_ok=True)
    prepared = folder / "preparados"
    prepared.mkdir()
    audit = {"run_id": folder.name, "status": "validating", "started_at": datetime.now().astimezone().isoformat(), "tables": {}, "errors": 0, "rules": ["CSV originales inmutables", "Nulos legítimos conservados", "Duplicados exactos eliminados; claves en conflicto bloquean carga", "Reseñas múltiples por pedido conservadas", "Validación de claves entre tablas", "Sin imputación de importes, fechas o reseñas"]}
    references = {}
    with (folder / "incidencias.csv").open("w", newline="", encoding="utf-8-sig") as issues:
        writer = csv.writer(issues)
        writer.writerow(["tabla", "registro", "nivel", "campo", "motivo"])
        for table, key_fields in KEYS.items():
            path = config["source_dir"] / (table + ".csv")
            metrics = {"input_rows": 0, "output_rows": 0, "duplicates_removed": 0, "rejected_rows": 0, "changed_cells": 0, "nulls": Counter(), "warnings": Counter(), "source_sha256": sha256(path)}
            audit["tables"][table] = metrics
            seen = {}
            references[table] = set()
            logging.info("Validando %s", table)
            with path.open(encoding="utf-8-sig", newline="") as source, (prepared / path.name).open("w", encoding="utf-8-sig", newline="") as target:
                reader = csv.DictReader(source)
                headers = HEADERS[table].split()
                if reader.fieldnames != headers:
                    raise ValueError(f"Columnas inesperadas en {path.name}: {reader.fieldnames}")
                output = csv.DictWriter(target, fieldnames=headers)
                output.writeheader()
                for index, raw in enumerate(reader, 1):
                    metrics["input_rows"] += 1
                    if None in raw:
                        audit["errors"] += 1
                        metrics["rejected_rows"] += 1
                        writer.writerow([table, index, "ERROR", "", "campos sobrantes"])
                        continue
                    clean = {}
                    errors = []
                    for field in headers:
                        try:
                            clean[field] = normalize(field, raw[field])
                        except ValueError as exc:
                            errors.append((field, str(exc)))
                    for field, parent in FK.get(table, {}).items():
                        if field in clean and clean[field] not in references[parent]:
                            errors.append((field, "clave sin correspondencia en " + parent))
                    for field in key_fields:
                        if field in clean and not clean[field]:
                            errors.append((field, "clave natural vacía"))
                    if errors:
                        metrics["rejected_rows"] += 1
                        audit["errors"] += len(errors)
                        for field, reason in errors:
                            writer.writerow([table, index, "ERROR", field, reason])
                        continue
                    signature = hashlib.sha256(json.dumps(clean, ensure_ascii=False).encode("utf-8")).digest()
                    key = tuple(clean[field] for field in key_fields) if key_fields else signature
                    if key in seen:
                        if seen[key] == signature:
                            metrics["duplicates_removed"] += 1
                        else:
                            metrics["rejected_rows"] += 1
                            audit["errors"] += 1
                            writer.writerow([table, index, "ERROR", ",".join(key_fields), "misma clave con contenido diferente"])
                        continue
                    seen[key] = signature
                    if len(key_fields) == 1:
                        references[table].add(clean[key_fields[0]])
                    for field, value in clean.items():
                        metrics["nulls"][field] += not bool(value)
                        metrics["changed_cells"] += value != raw[field]
                    if table == "olist_order_payments_dataset" and clean["payment_installments"] == "0":
                        metrics["warnings"]["cuotas_cero_conservadas"] += 1
                    if table == "olist_orders_dataset":
                        purchase = clean["order_purchase_timestamp"]
                        if clean["order_approved_at"] and clean["order_approved_at"] < purchase:
                            metrics["warnings"]["aprobacion_anterior_compra_conservada"] += 1
                        if clean["order_status"] == "delivered" and not clean["order_delivered_customer_date"]:
                            metrics["warnings"]["entregado_sin_fecha_conservado"] += 1
                    output.writerow(clean)
                    metrics["output_rows"] += 1
            if metrics["output_rows"] == 0:
                audit["errors"] += 1
                writer.writerow([table, 0, "ERROR", "", "tabla vacía"])
            metrics["prepared_sha256"] = sha256(prepared / path.name)
            if sha256(path) != metrics["source_sha256"]:
                raise ValueError(f"El CSV de origen cambió durante la lectura: {table}")
        with (prepared / "olist_products_dataset.csv").open(encoding="utf-8-sig", newline="") as source:
            missing = sum(bool(r["product_category_name"]) and r["product_category_name"] not in references["product_category_name_translation"] for r in csv.DictReader(source))
        audit["tables"]["olist_products_dataset"]["warnings"]["categoria_sin_traduccion_conservada"] = missing
    audit["status"] = "validated" if audit["errors"] == 0 else "validation_failed"
    return audit


def connect(config: dict):
    try:
        import pyodbc
    except ImportError as exc:
        raise RuntimeError("Instala requirements.txt en el entorno .venv") from exc
    return pyodbc.connect(
        f"DRIVER={{{config['driver']}}};SERVER={config['server']};DATABASE={config['database']};"
        "Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate=yes;APP=OlistPythonETL;",
        timeout=10, autocommit=False,
    )


def sql_columns(cursor, schema: str, table: str) -> list:
    return cursor.execute(
        "SELECT c.name,t.name,c.max_length,c.precision,c.scale,c.is_nullable "
        "FROM sys.columns c JOIN sys.tables tb ON tb.object_id=c.object_id "
        "JOIN sys.schemas s ON s.schema_id=tb.schema_id "
        "JOIN sys.types t ON t.user_type_id=c.user_type_id "
        "WHERE s.name=? AND tb.name=? ORDER BY c.column_id", schema, table,
    ).fetchall()


def sql_value(value: str, column, audit: dict):
    name, kind, width, precision, scale, nullable = column
    if not value:
        if not nullable:
            raise ValueError(f"SQL no admite NULL en {name}")
        return None
    if kind in {"nvarchar", "varchar", "nchar", "char"}:
        length = len(value.encode("utf-16-le")) // 2 if kind.startswith("n") else len(value)
        limit = width // 2 if kind.startswith("n") else width
        if width != -1 and length > limit:
            raise ValueError(f"{name} supera longitud SQL {limit}; no se trunca texto")
        return value
    if kind in {"tinyint", "smallint", "int", "bigint"}:
        number = int(value)
        ranges = {"tinyint": (0, 255), "smallint": (-32768, 32767), "int": (-2147483648, 2147483647), "bigint": (-2**63, 2**63-1)}
        low, high = ranges[kind]
        if not low <= number <= high:
            raise ValueError(f"{name} fuera del rango SQL {kind}")
        return number
    if kind in {"float", "real"}:
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("Número fuera de rango")
        return number
    if kind in {"decimal", "numeric"}:
        number = Decimal(value)
        adjusted = number.quantize(Decimal(1).scaleb(-scale))
        if number != adjusted:
            audit["sql_decimal_rounding"][name] += 1
        return adjusted
    if kind in {"datetime", "datetime2", "smalldatetime", "date"}:
        return datetime.fromisoformat(value)
    raise ValueError(f"Tipo SQL no previsto: {name}/{kind}")


def load_sql(config: dict, folder: Path, audit: dict) -> None:
    """Publicar nueve tablas preparadas en una sola transacción, sin tocar dbo."""
    import pyodbc
    schema = config["prepared_schema"]
    if schema.lower() in {"dbo", "sys", "guest", "information_schema"}:
        raise ValueError("El destino debe ser un esquema separado de los originales")
    if audit["errors"]:
        raise ValueError("Carga bloqueada por errores de calidad")
    connection = connect(config)
    audit["sql_decimal_rounding"] = Counter()
    loaded = {}
    try:
        cursor = connection.cursor()
        cursor.execute("SET XACT_ABORT ON; SET NOCOUNT ON;")
        result = cursor.execute("DECLARE @r int; EXEC @r=sys.sp_getapplock @Resource='OLIST_PYTHON_ETL',@LockMode='Exclusive',@LockOwner='Transaction',@LockTimeout=0; SELECT @r;").fetchone()[0]
        if result < 0:
            raise RuntimeError("Otra carga Python está en ejecución")
        if not cursor.execute("SELECT 1 FROM sys.schemas WHERE name=?", schema).fetchone():
            cursor.execute(f"CREATE SCHEMA [{schema}]")
        for table in KEYS:
            logging.info("Cargando %s.%s", schema, table)
            source = folder / "preparados" / (table + ".csv")
            if sha256(source) != audit["tables"][table]["prepared_sha256"]:
                raise ValueError(f"El archivo preparado cambió: {table}")
            columns = sql_columns(cursor, "dbo", table)
            headers = HEADERS[table].split()
            if [c[0] for c in columns] != headers:
                raise ValueError(f"Esquema dbo incompatible: {table}")
            names = ",".join("[" + name + "]" for name in headers)
            # El origen utiliza float. Los importes preparados se guardan como
            # decimal para evitar pérdidas de centavos al cargar SSIS/DW.
            money = {"price", "freight_value", "payment_value"}
            columns = [tuple([c[0], "decimal", 9, 18, 2, c[5]]) if c[0] in money else tuple(c) for c in columns]
            if not sql_columns(cursor, schema, table):
                expressions = ",".join(f"CAST([{name}] AS decimal(18,2)) AS [{name}]" if name in money else f"[{name}]" for name in headers)
                cursor.execute(f"SELECT TOP (0) {expressions} INTO [{schema}].[{table}] FROM [dbo].[{table}]")
            for column in sql_columns(cursor, schema, table):
                if column[0] in money and tuple(column)[1:5] != ("decimal", 9, 18, 2):
                    nullable = "NULL" if column[5] else "NOT NULL"
                    cursor.execute(f"ALTER TABLE [{schema}].[{table}] ALTER COLUMN [{column[0]}] decimal(18,2) {nullable}")
            if [tuple(c) for c in sql_columns(cursor, schema, table)] != [tuple(c) for c in columns]:
                raise ValueError(f"Esquema preparado incompatible: {table}")
            cursor.execute(f"DELETE FROM [{schema}].[{table}]")
            insert = f"INSERT INTO [{schema}].[{table}] ({names}) VALUES ({','.join('?' for _ in headers)})"
            bulk = connection.cursor()
            bulk.fast_executemany = True
            sizes = []
            for name, kind, width, precision, scale, nullable in columns:
                if kind in {"nvarchar", "nchar"}:
                    sizes.append((pyodbc.SQL_WVARCHAR, width // 2, 0))
                elif kind in {"decimal", "numeric"}:
                    sizes.append((pyodbc.SQL_DECIMAL, precision, scale))
                else:
                    sizes.append(None)
            bulk.setinputsizes(sizes)
            with source.open(encoding="utf-8-sig", newline="") as handle:
                batch = []
                for row in csv.DictReader(handle):
                    batch.append(tuple(sql_value(row[c[0]], c, audit) for c in columns))
                    if len(batch) >= config["batch_size"]:
                        bulk.executemany(insert, batch)
                        batch.clear()
                if batch:
                    bulk.executemany(insert, batch)
            bulk.close()
            count = cursor.execute(f"SELECT COUNT_BIG(*) FROM [{schema}].[{table}]").fetchone()[0]
            if count != audit["tables"][table]["output_rows"]:
                raise ValueError(f"Reconciliación de filas fallida: {table}")
            loaded[table] = count
        audit["sql_controls"] = {
            "product_sales": str(cursor.execute(f"SELECT SUM(CAST(price AS decimal(18,2))) FROM [{schema}].[olist_order_items_dataset]").fetchone()[0]),
            "item_rows": loaded["olist_order_items_dataset"],
            "orders_with_items": cursor.execute(f"SELECT COUNT(DISTINCT order_id) FROM [{schema}].[olist_order_items_dataset]").fetchone()[0],
        }
        connection.commit()
        audit["loaded_rows"] = loaded
        audit["status"] = "loaded"
    except Exception:
        connection.rollback()
        audit["status"] = "sql_failed_rolled_back"
        raise
    finally:
        connection.close()


def save_audit(folder: Path, audit: dict) -> None:
    audit["finished_at"] = datetime.now().astimezone().isoformat()
    (folder / "auditoria.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = []
    for name, values in audit.get("tables", {}).items():
        cells = [name, values["input_rows"], values["output_rows"], values["duplicates_removed"], values["rejected_rows"], values["changed_cells"]]
        rows.append("<tr>" + "".join("<td>" + html.escape(str(x)) + "</td>" for x in cells) + "</tr>")
    content = '<!doctype html><html lang="es"><meta charset="utf-8"><title>Auditoría ETL Olist</title><style>body{font:16px system-ui;margin:3em;color:#153044}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:9px}th{background:#e8f1f7}</style>'
    content += "<h1>Auditoría ETL Olist</h1><p>Ejecución: " + html.escape(audit["run_id"]) + "</p><p>Estado: " + html.escape(audit["status"]) + "</p><p>CSV originales y tablas dbo conservados. Nulos legítimos preservados. Solo se eliminan duplicados exactos.</p>"
    content += "<table><tr><th>Tabla</th><th>Entrada</th><th>Preparados</th><th>Duplicados</th><th>Rechazados</th><th>Celdas normalizadas</th></tr>" + "".join(rows) + "</table><p>Los detalles de nulos, advertencias y controles SQL están en auditoria.json. Los errores aparecen en incidencias.csv.</p></html>"
    (folder / "auditoria.html").write_text(content, encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["validar", "ejecutar", "comprobar-conexion"])
    parser.add_argument("--config", type=Path, default=BASE / "config.json")
    args = parser.parse_args(argv)
    config = load_config(args.config.resolve())
    if args.action == "comprobar-conexion":
        with connect(config) as connection:
            result = connection.cursor().execute("SELECT DB_NAME(),SUSER_SNAME()").fetchone()
            print(f"Conexión correcta: {result[0]}; Windows: {result[1]}")
        return 0
    folder = config["output_dir"] / (datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid4().hex[:6])
    folder.mkdir(parents=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", handlers=[logging.StreamHandler(), logging.FileHandler(folder / "pipeline.log", encoding="utf-8")], force=True)
    audit = {"run_id": folder.name, "status": "failed", "tables": {}}
    try:
        audit = prepare(config, folder)
        if audit["errors"]:
            raise ValueError(f"Se detectaron {audit['errors']} errores; no se modificó SQL Server")
        if args.action == "ejecutar":
            load_sql(config, folder, audit)
        logging.info("Resultado: %s; auditoría: %s", audit["status"], folder)
        return 0
    except Exception as exc:
        audit["error"] = str(exc)
        if audit["status"] not in {"validation_failed", "sql_failed_rolled_back"}:
            audit["status"] = "failed"
        logging.exception("ETL interrumpido")
        return 1
    finally:
        save_audit(folder, audit)
        (config["output_dir"] / "ultima_ejecucion.json").write_text(json.dumps({"folder": str(folder), "status": audit["status"]}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
