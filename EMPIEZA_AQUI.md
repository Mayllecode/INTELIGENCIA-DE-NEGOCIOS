# Olist — entrega para el equipo

Extrae **todo** el ZIP antes de abrir archivos. Conserva juntas las carpetas del proyecto. Usa una carpeta corta, por ejemplo `C:\BI\Olist_Equipo`. No hace falta una unidad `D:` ni usar las rutas de la PC donde se creó el proyecto.

## 1. Ver el dashboard de siete páginas

En Windows, abre `powerbi\Dashboard_Olist_Final.pbip` con Power BI Desktop. Las carpetas `.Report` y `.SemanticModel` deben permanecer al lado del `.pbip`. Si Desktop solicita la característica de proyectos Power BI (PBIP), actívala en sus opciones y reinicia Desktop.

El ZIP incluye `powerbi\Dashboard_Olist_Final.SemanticModel\.pbi\cache.abf`, una copia de los datos importados guardada con el proyecto. Úsala para revisar el dashboard sin configurar SQL primero y **no pulses Actualizar** hasta conectar tu Data Warehouse. La caché es una instantánea anterior a la corrección de centavos: los importes de la reconstrucción pueden variar ligeramente. Si Desktop no acepta la caché, cierra el proyecto, mueve solo `cache.abf` fuera de esa carpeta, reconstruye el DW como sigue y actualiza. No se incluye el PBIX antiguo de tres páginas. Para obtener un PBIX del informe actual con los datos ya cargados, usa **Archivo → Guardar como → Power BI (.pbix)**.

## 2. Reconstruir Olist en tu PC

Necesitas Windows, **SQL Server** con autenticación de Windows y permisos para crear dos bases locales, **Python 3.14 x64**, acceso a PyPI al configurar Python y **ODBC Driver 18 for SQL Server**. Usa SSMS para revisar las bases. Para ejecutar el paquete SSIS original necesitas **Visual Studio 2022** con la extensión **SQL Server Integration Services Projects** que ofrezca destino **SQL Server 2025**, y **Microsoft OLE DB Driver for SQL Server 18** (`MSOLEDBSQL.1`, x64). Para abrir solo el dashboard, estos componentes adicionales no son necesarios.

Abre PowerShell **en la raíz del ZIP extraído** y ejecuta:

```powershell
.\Olist.ps1 -Accion Configurar -Servidor 'localhost\SQLEXPRESS'
.\Olist.ps1 -Accion CrearBases
```

Si tu instancia se llama `SQLDEV`, usa `'localhost\SQLDEV'` en el primer comando. Para una instancia predeterminada usa `'localhost'`. El configurador instala la dependencia de Python en un entorno local y ajusta, en esta copia, las conexiones de Power BI, SSIS, Tabular y el cubo. Cierra los proyectos antes de configurar. Si mueves la carpeta después de configurar, vuelve a extraer una copia limpia en la ruta definitiva y configura de nuevo: el entorno virtual tiene rutas propias de tu PC.

Si tu equipo no permite ejecutar scripts de PowerShell, puedes usar Python directamente desde la misma carpeta, sin cambiar políticas:

```powershell
py -3.14 -m venv .\etl_python\.venv
& .\etl_python\.venv\Scripts\python.exe -m pip install -r .\etl_python\requirements.txt
& .\etl_python\.venv\Scripts\python.exe .\reconstruir.py configurar --servidor 'localhost\SQLEXPRESS'
& .\etl_python\.venv\Scripts\python.exe .\reconstruir.py crear-bases
```

En esa ruta, usa el mismo `reconstruir.py` con `cargar` o `verificar` en lugar de `Olist.ps1` cuando el instructivo mencione esas acciones.

`CrearBases` verifica los CSV, crea `OlistDB` y `OlistDW` y carga las tablas originales de `OlistDB.dbo`. Si ya existe cualquiera de las bases, se detiene para no tocarla; usa una instancia de práctica distinta. Si una creación fue interrumpida, inspecciona ambas bases antes de reintentar; cuando las dos ya se crearon correctamente pero falló la carga a `dbo`, corrige el error y usa `-Accion CargarOriginales` (solo admite tablas originales vacías).

**Ruta con Visual Studio:** abre `visual_studio\ETL_OlistBI\ETL_OlistBI.sln`, selecciona `ETL_OlistBI.dtsx.dtsx` y ejecútalo. La primera tarea llama a Python, que valida los CSV y carga `OlistDB.etl_python`; después SSIS carga las dimensiones y `Fact_Ventas`. Si el proyecto no abre o la extensión no ofrece el destino requerido, usa la alternativa de abajo. No ejecutes ambas rutas a la vez.

**Ruta sin SSIS:** ejecuta `.\Olist.ps1 -Accion Cargar`. Llama al mismo Python y usa las cinco consultas del paquete SSIS para construir el mismo DW en una transacción. No necesitas Visual Studio para esta ruta. Las recargas regeneran el DW de esta entrega y no modifican los CSV originales.

```powershell
.\Olist.ps1 -Accion Verificar
```

Control esperado: **112.650 ítems**, **98.666 pedidos**, **R$ 13.591.643,70** de ventas de productos y cero pares de pedido/ítem duplicados. Luego abre el PBIP y pulsa **Actualizar**, usando autenticación de Windows si se solicita. Los archivos de auditoría del ETL quedan en `etl_python\salidas` de tu equipo.

## 3. Tabular y cubo (proyectos adicionales)

- **Tabular:** abre `visual_studio\OlistTabular\OlistTabular.sln` con la extensión **Microsoft Analysis Services Projects**. Usa área integrada para revisar el diseño. Para desplegar, en las propiedades del proyecto cambia el servidor de implementación a tu instancia **Analysis Services en modo Tabular**. El origen SQL ya queda configurado como tu `OlistDW`; el servidor de implementación SSAS es otro servicio. La cuenta de servicio de SSAS necesita lectura en las cinco tablas del DW para procesar. Despliega y procesa después del ETL. Si Visual Studio rechaza la edición del servidor pero compila, usa el asistente de implementación de SSAS de SSMS con el `.asdatabase` generado en `bin`.
- **Cubo multidimensional:** abre `visual_studio\OlistCubo\OlistCubo.sln` con la misma extensión. Para desplegarlo necesitas una instancia **Analysis Services en modo Multidimensional**, distinta de la Tabular. Ajusta el destino SSAS en propiedades y da lectura sobre `OlistDW` a la cuenta de servicio correspondiente antes de procesar. El cubo no es requisito para abrir el PBIP.

Flujo principal: `CSV → Python → OlistDB.etl_python → SSIS (o consultas SQL equivalentes) → OlistDW → Power BI`. Tabular y el cubo son consumidores independientes de `OlistDW`; Power BI no depende de ellos.

Para conceder lectura en el motor SQL, usa `sql\Permisos-SSAS.sql` con la cuenta de servicio real de tu instancia SSAS. El script concede SELECT solo sobre las cinco tablas del DW.

Datos originales: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Ver atribución y licencia en `datos/FUENTE.txt`. La documentación histórica registra decisiones del proyecto original; para instalar usa este archivo.

Referencias: [caché de proyectos Power BI](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset), [asistente de despliegue de Analysis Services](https://learn.microsoft.com/en-us/analysis-services/deployment/deploy-model-solutions-using-the-deployment-wizard).
