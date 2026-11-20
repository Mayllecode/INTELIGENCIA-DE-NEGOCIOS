# Bitácora de ejecución — Proyecto BI Olist

**Fecha:** 06/11/2026 · **Equipo:** Windows 11 Pro · **Servidor:** SQL Server 2025 Developer (`localhost`, autenticación de Windows)

Flujo implementado:

```
CSV (datos\) → Python (validación) → OlistDB.etl_python → consultas SQL del paquete SSIS → OlistDW (modelo estrella) → Power BI
```

Las salidas completas de cada paso están en `documentacion\logs\`.

## Paso 0 — Verificación previa

- Revisamos las bases existentes en el servidor (AdventureWorks2025, DataMartBI, DataMartCompras). Ninguna se llamaba `OlistDB` ni `OlistDW`, así que no había riesgo de pisar datos.
- El instalador se protege solo: no crea una base que ya existe y solo recarga las bases que tienen su marca de seguridad (`dbo.OlistPaqueteInfo`).

## Paso 1 — Entorno de Python (`logs\01_entorno.txt`)

- Creamos un entorno virtual en `etl_python\.venv` con **Python 3.12.10**, la versión instalada en el equipo. El instructivo menciona 3.14, pero el código no exige ninguna versión concreta.
- Instalamos la dependencia `pyodbc 5.3.0`.

## Paso 2 — Configuración (`logs\02_configurar.txt`)

- `reconstruir.py configurar --servidor localhost`
- Apuntamos al servidor local las conexiones de Power BI, SSIS, Tabular y el cubo.

## Paso 3 — Creación de bases y carga de datos originales (`logs\03_crear_bases.txt`)

- `reconstruir.py crear-bases`: creamos **OlistDB** (base de origen) y **OlistDW** (Data Warehouse) y cargamos los 9 CSV en `OlistDB.dbo`:

| Tabla | Filas |
|---|---:|
| olist_customers_dataset | 99.441 |
| olist_sellers_dataset | 3.095 |
| olist_products_dataset | 32.951 |
| product_category_name_translation | 71 |
| olist_orders_dataset | 99.441 |
| olist_order_items_dataset | 112.650 |
| olist_order_payments_dataset | 103.886 |
| olist_order_reviews_dataset | 99.224 |
| olist_geolocation_dataset | 1.000.163 |

## Paso 4 — ETL hacia el Data Warehouse (`logs\04_cargar_etl.txt`)

- `reconstruir.py cargar` (ruta sin Visual Studio). Python valida los CSV y carga los datos limpios en `OlistDB.etl_python`. Los importes se convierten a `decimal(18,2)` para no perder centavos.
- Luego ejecutamos, en una sola transacción, las **mismas cinco consultas del paquete SSIS** (`sql\consultas_ssis.json`) para poblar las dimensiones y la tabla de hechos.
- La auditoría del ETL quedó en `etl_python\salidas\20261106-110457-cb6214`.

## Paso 5 — Verificación (`logs\05_verificar.txt`)

| Control | Esperado | Obtenido |
|---|---:|---:|
| Ítems vendidos | 112.650 | 112.650 ✔ |
| Pedidos | 98.666 | 98.666 ✔ |
| Ventas de productos | R$ 13.591.643,70 | R$ 13.591.643,70 ✔ |
| Pares pedido/ítem duplicados | 0 | 0 ✔ |

Modelo estrella resultante en **OlistDW**:

| Tabla | Tipo | Filas |
|---|---|---:|
| Fact_Ventas | Hechos | 112.650 |
| Dim_Cliente | Dimensión | 99.441 |
| Dim_Producto | Dimensión | 32.951 |
| Dim_Vendedor | Dimensión | 3.095 |
| Dim_Tiempo | Dimensión | 774 |

## Paso 6 — Dashboard en Power BI

- Abrimos `powerbi\Dashboard_Olist_Final.pbip` en Power BI Desktop y pulsamos **Actualizar** para cargar los datos desde `OlistDW` en `localhost`.
- El dashboard tiene 7 páginas.

## Notas

- Usamos la ruta del ETL sin SSIS, que el instructivo da como equivalente: ejecuta las mismas consultas que el paquete `ETL_OlistBI.dtsx`. El proyecto SSIS sigue disponible en `visual_studio\ETL_OlistBI`.
- No desplegamos los proyectos Tabular ni el cubo multidimensional, que son opcionales y no los necesita Power BI.
