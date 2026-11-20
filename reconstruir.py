"""Local installation and verified rebuild of the Olist databases."""
import argparse
import csv
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

from etl_python import etl

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / 'etl_python/config.json'
SOURCE_SERVER = r'localhost\SQLEXPRESS'
DB_MARKER = 'OlistReproducible-v1'
NS = '{www.microsoft.com/SqlServer/Dts}'
ROOT_TOKEN = '__OLIST_ROOT__'
SERVER_TOKEN = '__OLIST_SERVER__'
PROJECT = Path('visual_studio/ETL_OlistBI/ETL_OlistBI')
PKG = PROJECT / 'ETL_OlistBI.dtsx.dtsx'


def configure(server):
    if not re.fullmatch(r'[A-Za-z0-9_.()-]+(?:\\[A-Za-z0-9_-]+)?(?:,[0-9]{1,5})?', server):
        raise ValueError('Usa un nombre de servidor SQL como localhost\\SQLEXPRESS o localhost\\SQLDEV.')
    config = json.loads(CONFIG.read_text(encoding='utf-8-sig'))
    config['server'] = server
    plan = []
    for target, template in json.loads((ROOT / 'plantillas/mapa.json').read_text(encoding='utf-8')).items():
        target = ROOT / target
        body = (ROOT / 'plantillas' / template).read_text(encoding='utf-8')
        if target.suffix == '.bim':
            body = body.replace(SERVER_TOKEN, json.dumps(server)[1:-1])
            json.loads(body)
        elif target.suffix == '.tmdl':
            body = body.replace(SERVER_TOKEN, server)
        else:
            body = body.replace(SERVER_TOKEN, escape(server)).replace(ROOT_TOKEN, escape(str(ROOT), {'"': '&quot;'}))
            ET.fromstring(body)
        plan.append((target, body))
    for path, body in plan:
        path.write_text(body, encoding='utf-8')
    CONFIG.write_text(json.dumps(config, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Configurado para:', server, '| carpeta:', ROOT)


def session(config, database):
    return etl.connect({**config, 'database': database})


def check_marker(cursor):
    if not cursor.execute("SELECT OBJECT_ID(N'dbo.OlistPaqueteInfo',N'U')").fetchone()[0]:
        raise ValueError('Esta base no fue creada por el instalador de Olist. No se modificará.')
    if not cursor.execute('SELECT 1 FROM dbo.OlistPaqueteInfo WHERE marca=?', DB_MARKER).fetchone():
        raise ValueError('La marca de seguridad de la base no coincide.')


def open_targets(config, warehouse):
    for db in (config['database'], warehouse):
        with session(config, db) as conn:
            check_marker(conn.cursor())


def create_bases(config, warehouse, *, after_create=None):
    names = (config['database'], warehouse)
    if len(set(names)) != 2 or not all(re.fullmatch('[A-Za-z0-9_]+', db) for db in names):
        raise ValueError('Nombres de bases inválidos.')
    with session(config, 'master') as conn:
        conn.autocommit = True
        cur = conn.cursor()
        for db in names:
            if cur.execute('SELECT DB_ID(?)', db).fetchone()[0] is not None:
                raise ValueError(f'Ya existe {db}. No se sobrescribirá ninguna base.')
        for db, schema in zip(names, ('OlistDB', 'OlistDW')):
            cur.execute(f'CREATE DATABASE [{db}]')
            if after_create:
                after_create(db)
            with session(config, db) as target:
                dest = target.cursor()
                dest.execute((ROOT / f'sql/{schema}.sql').read_text(encoding='utf-8'))
                if schema == 'OlistDB':
                    dest.execute('CREATE SCHEMA etl_python')
                    for table in etl.KEYS:
                        # Selecting raw columns keeps nullability; casting inside
                        # SELECT INTO can make mandatory amounts nullable.
                        dest.execute(f'SELECT TOP(0) * INTO etl_python.[{table}] FROM dbo.[{table}]')
                        for col in etl.sql_columns(dest, 'dbo', table):
                            if col[0] in {'price', 'freight_value', 'payment_value'}:
                                nullable = 'NULL' if col[5] else 'NOT NULL'
                                dest.execute(f'ALTER TABLE etl_python.[{table}] ALTER COLUMN [{col[0]}] decimal(18,2) {nullable}')
                dest.execute('CREATE TABLE dbo.OlistPaqueteInfo (marca varchar(50) NOT NULL PRIMARY KEY)')
                dest.execute('INSERT INTO dbo.OlistPaqueteInfo VALUES (?)', DB_MARKER)
    print('Bases creadas:', ', '.join(names))


def load_originals(config):
    """Recreate dbo from raw CSV, including the original geographic rows."""
    import pyodbc
    with etl.connect(config) as conn:
        cur = conn.cursor()
        check_marker(cur)
        cur.execute('SET XACT_ABORT ON; SET NOCOUNT ON;')
        names = list(etl.KEYS)  # Parents before children, as in the source validator.
        if any(cur.execute(f'SELECT TOP(1) 1 FROM dbo.[{name}]').fetchone() for name in names):
            raise ValueError('Las tablas dbo ya contienen datos. No se reemplazarán.')
        for table in names:
            columns = list(map(tuple, etl.sql_columns(cur, 'dbo', table)))
            headers = etl.HEADERS[table].split()
            if [c[0] for c in columns] != headers:
                raise ValueError(f'Estructura incompatible: {table}')
            audit = {'sql_decimal_rounding': Counter()}
            bulk = conn.cursor()
            bulk.fast_executemany = True
            bulk.setinputsizes([(pyodbc.SQL_WVARCHAR, c[2] // 2, 0) if c[1] == 'nvarchar' and c[2] > 0 else (pyodbc.SQL_DECIMAL, c[3], c[4]) if c[1] == 'decimal' else None for c in columns])
            insert = f"INSERT INTO dbo.[{table}] ({','.join('['+k+']' for k in headers)}) VALUES ({','.join('?' for _ in columns)})"
            batch = []
            with (config['source_dir'] / (table + '.csv')).open(encoding='utf-8-sig', newline='') as src:
                reader = csv.DictReader(src)
                if reader.fieldnames != headers:
                    raise ValueError(f'Cabecera incompatible: {table}')
                for row in reader:
                    batch.append(tuple(etl.sql_value(etl.normalize(c[0], row[c[0]]), c, audit) for c in columns))
                    if len(batch) == config['batch_size']:
                        bulk.executemany(insert, batch)
                        batch.clear()
                if batch:
                    bulk.executemany(insert, batch)
            bulk.close()
            print(table, cur.execute(f'SELECT COUNT_BIG(*) FROM dbo.[{table}]').fetchone()[0], flush=True)


def check_dw(cursor, database):
    a = cursor.execute(f'SELECT COUNT_BIG(*), SUM(CAST(price AS decimal(18,2))) FROM [{database}].dbo.olist_order_items_dataset').fetchone()
    b = cursor.execute('SELECT COUNT_BIG(*), SUM(precio), COUNT(DISTINCT order_id) FROM dbo.Fact_Ventas').fetchone()
    dup = cursor.execute('SELECT COUNT(*) FROM (SELECT order_id,order_item_id FROM dbo.Fact_Ventas GROUP BY order_id,order_item_id HAVING COUNT(*)>1) d').fetchone()[0]
    if not a[0] or tuple(a) != tuple(b[:2]) or dup:
        raise ValueError(f'Conciliación fallida (origen={tuple(a)}, DW={tuple(b)}, duplicados={dup}).')
    return {'items': b[0], 'ventas': str(b[1]), 'pedidos': b[2], 'duplicados': dup}


def load_dw(config, warehouse):
    """Execute the same five SELECT statements as SSIS in one SQL transaction."""
    targets = {
        'Dim_Cliente': 'customer_id,customer_city,customer_state',
        'Dim_Producto': 'product_id,categoria,categoria_en,peso_g,largo_cm,alto_cm,ancho_cm',
        'Dim_Tiempo': 'fecha,anio,mes,dia,trimestre,nombre_mes',
        'Dim_Vendedor': 'seller_id,seller_city,seller_state',
        'Fact_Ventas': 'tiempo_key,cliente_key,producto_key,vendedor_key,order_id,order_item_id,precio,flete,valor_pago,review_score',
    }
    queries = json.loads((ROOT / 'sql/consultas_ssis.json').read_text(encoding='utf-8'))
    with session(config, warehouse) as conn:
        cur = conn.cursor()
        check_marker(cur)
        cur.execute('SET XACT_ABORT ON; SET NOCOUNT ON; SET LANGUAGE us_english;')
        for table in reversed(tuple(targets)):
            cur.execute(f'DELETE FROM dbo.[{table}]; DBCC CHECKIDENT (\'{table}\', RESEED, 0) WITH NO_INFOMSGS;')
        for table, cols in targets.items():
            query = queries[table].replace('OlistDB.etl_python.', f"[{config['database']}].etl_python.")
            insert = f'INSERT INTO dbo.[{table}] ({cols})\n'
            if table == 'Dim_Tiempo':
                query = query.replace('SELECT fecha,', insert + 'SELECT fecha,', 1)
            else:
                query = insert + query
            cur.execute(query)
        metrics = check_dw(cur, config['database'])
    print(json.dumps(metrics, ensure_ascii=False), flush=True)
    return metrics


def validate_csv(config):
    from datetime import datetime
    from uuid import uuid4
    folder = config['output_dir'] / (datetime.now().strftime('%Y%m%d-%H%M%S') + '-preparar-' + uuid4().hex[:6])
    audit = etl.prepare(config, folder)
    etl.save_audit(folder, audit)
    if audit['errors']:
        raise ValueError(f'CSV inválidos. Consulta {folder / "incidencias.csv"}.')
    return folder, audit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('accion', choices=['configurar', 'crear-bases', 'cargar-originales', 'cargar', 'verificar'])
    parser.add_argument('--servidor', default=SOURCE_SERVER)
    args = parser.parse_args()
    if args.accion == 'configurar':
        configure(args.servidor)
        return
    config = etl.load_config(CONFIG)
    warehouse = 'OlistDW'
    if args.accion == 'crear-bases':
        validate_csv(config)
        create_bases(config, warehouse)
        load_originals(config)
        return
    open_targets(config, warehouse)
    if args.accion == 'cargar-originales':
        validate_csv(config)
        load_originals(config)
    elif args.accion == 'cargar':
        if etl.main(['ejecutar', '--config', str(CONFIG)]):
            raise RuntimeError('La preparación Python falló; el DW quedó sin cambios.')
        load_dw(config, warehouse)
    else:
        with session(config, warehouse) as conn:
            print(json.dumps(check_dw(conn.cursor(), config['database']), ensure_ascii=False))


if __name__ == '__main__':
    main()
