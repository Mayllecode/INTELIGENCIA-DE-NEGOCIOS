# Proyecto BI · Olist

Ciclo completo de Inteligencia de Negocios sobre el dataset público de **Olist** (e-commerce brasileño, 2016–2018):

```
9 CSV → OlistDB (datos crudos) → ETL (Python + SSIS) → OlistDW (modelo estrella)
      → Analysis Services Tabular · Reporting Services · Power BI (8 páginas) · Minería de datos (Python)
```

**Equipo:** David Piñarreta · Fran Maylle · Guillermo Ramos · Christian Guevara · David Brenis

| Documento | Para qué |
|---|---|
| [Guía de instalación](documentacion/Guia_Instalacion_Olist.pdf) | Instalar todo en tu PC paso a paso, con capturas |
| [Guion de exposición](documentacion/Guion_Exposicion_Olist.pdf) | Qué expone cada integrante, qué decir y qué mostrar |
| [Informe del proyecto](documentacion/Informe_Proyecto_BI_Olist.pdf) | Documento completo del proyecto |

![Dashboard](documentacion/capturas/pbi_1_resumen.png)

## Instalación rápida

Requisitos: Windows, SQL Server con autenticación de Windows, ODBC Driver 18, Python 3.12+, Power BI Desktop.
Para SSIS / Tabular / SSRS: Visual Studio Community 2026 con las extensiones de Integration Services, Analysis Services y Reporting Services Projects.

Ejecuta todo desde la raíz del repositorio y cambia `'localhost'` por tu servidor (por ejemplo `'localhost\SQLEXPRESS'`):

```powershell
git clone https://github.com/Mayllecode/INTELIGENCIA-DE-NEGOCIOS.git
cd INTELIGENCIA-DE-NEGOCIOS

# 1. Entorno del ETL, configuración del servidor y creación de las bases
py -3.12 -m venv .\etl_python\.venv
& .\etl_python\.venv\Scripts\python.exe -m pip install -r .\etl_python\requirements.txt
& .\etl_python\.venv\Scripts\python.exe .\reconstruir.py configurar  --servidor 'localhost'
& .\etl_python\.venv\Scripts\python.exe .\reconstruir.py crear-bases --servidor 'localhost'

# 2. ETL hacia OlistDW (o ejecuta el paquete SSIS en Visual Studio) y verificación
& .\etl_python\.venv\Scripts\python.exe .\reconstruir.py cargar    --servidor 'localhost'
& .\etl_python\.venv\Scripts\python.exe .\reconstruir.py verificar --servidor 'localhost'

# 3. Minería de datos (crea las tablas Mineria_* en OlistDW)
py -3.12 -m venv .\mineria\.venv
& .\mineria\.venv\Scripts\python.exe -m pip install -r .\mineria\requirements.txt
cd mineria; & .\.venv\Scripts\jupyter nbconvert --to notebook --execute --inplace Mineria_Olist.ipynb; cd ..
```

Control esperado de `verificar`: **112.650 ítems · 98.666 pedidos · R$ 13.591.643,70 · 0 duplicados**.

4. Abre `powerbi\Dashboard_Olist_Final.pbip` y pulsa **Actualizar** (en Desktop, los botones de navegación se usan con **Ctrl + clic**).
5. Reporte SSRS: abre `visual_studio\OlistReportes\OlistReportes.slnx` → `RPT_VentasPorAnioCategoria.rdl` → **Preview**.

> Orden importante: **bases → ETL → minería → Power BI**. La página Minería del dashboard lee tablas que crea el notebook.

## Estructura

| Carpeta | Contenido |
|---|---|
| `datos/` | 9 CSV originales (Kaggle) |
| `etl_python/` | ETL en Python: valida los CSV y los carga a OlistDB |
| `visual_studio/` | `ETL_OlistBI` (SSIS), `OlistTabular`, `OlistCubo`, `OlistReportes` (SSRS) |
| `mineria/` | `Mineria_Olist.ipynb`: clasificación, segmentación RFM y reglas de asociación |
| `powerbi/` | Dashboard en formato proyecto (`.pbip`) |
| `plantillas/`, `sql/` | Ajuste del servidor por equipo y permisos |
| `documentacion/` | Guías, informe y capturas (`generar_guias.py` regenera los PDF) |

Datos: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) · ver `datos/FUENTE.txt`.
