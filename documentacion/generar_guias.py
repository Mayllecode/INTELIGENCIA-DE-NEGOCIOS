"""Genera la guía de instalación y el guion de exposición (PDF en versión clara y oscura).
Uso (desde la raíz del proyecto):  python documentacion\\generar_guias.py
Requiere Microsoft Edge (viene con Windows). Las imágenes se leen de documentacion\\capturas.
"""
import subprocess, pathlib, html, tempfile, shutil

DOC = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
FECHA = "26 de noviembre de 2026"
EQUIPO = ["David Piñarreta", "Fran Maylle", "Guillermo Ramos", "Christian Guevara", "David Brenis"]

CSS = """
:root{--bg:#FFFFFF;--surf:#F4F6F8;--surf2:#EEF3F8;--ink:#1F2A37;--mut:#5B6675;--line:#E3E7EC;--acc:#2E5C8A;--acc2:#C98A3D;
--ok:#3E7C5E;--warn:#B07F22;--bad:#A9493A;--code:#F4F6F8;--codeink:#1F2A37;--cover:#1F3A5F;--coverink:#FFFFFF;--shadow:0 1px 2px rgba(31,42,55,.08)}
.oscuro{--bg:#12161C;--surf:#1A2029;--surf2:#1E2733;--ink:#E6EAF0;--mut:#9AA5B4;--line:#2A323D;--acc:#7FA7CF;--acc2:#D9A25A;
--ok:#6FB08F;--warn:#D9B05A;--bad:#D9806F;--code:#0D1117;--codeink:#D6DEE8;--cover:#1A2433;--coverink:#E6EAF0;--shadow:none}
@page{size:A4;margin:16mm 15mm 16mm 15mm}
*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
html,body{background:transparent;color:var(--ink);margin:0}
body{font:10.5pt/1.55 "Segoe UI",system-ui,sans-serif}
h1{font-size:24pt;line-height:1.15;margin:0 0 6px;font-weight:700;letter-spacing:-.3px}
h2{font-size:15pt;margin:26px 0 8px;padding-bottom:6px;border-bottom:2px solid var(--acc);color:var(--ink);break-after:avoid}
h3{font-size:11.5pt;margin:16px 0 6px;color:var(--acc);break-after:avoid}
p{margin:6px 0}
a{color:var(--acc)}
.cover{background:var(--cover);color:var(--coverink);border-radius:10px;padding:26px 28px;margin-bottom:18px}
.cover .kicker{font-size:9pt;letter-spacing:2px;text-transform:uppercase;opacity:.75}
.cover .sub{font-size:11pt;opacity:.9;margin-top:4px}
.cover .meta{margin-top:14px;font-size:9pt;opacity:.8}
.pill{display:inline-block;background:var(--surf2);color:var(--acc);border:1px solid var(--line);border-radius:999px;padding:1px 9px;font-size:8.5pt;font-weight:600}
.box{border:1px solid var(--line);border-left:4px solid var(--acc);background:var(--surf);border-radius:6px;padding:9px 12px;margin:10px 0;break-inside:avoid}
.box.ojo{border-left-color:var(--acc2)}
.box.ok{border-left-color:var(--ok)}
.box b.t{display:block;margin-bottom:2px}
pre{background:var(--code);color:var(--codeink);border:1px solid var(--line);border-radius:6px;padding:9px 11px;font:8.8pt/1.45 Consolas,"Cascadia Mono",monospace;white-space:pre-wrap;word-break:break-word;margin:8px 0;break-inside:avoid}
code{font:9pt Consolas,monospace;background:var(--surf2);padding:0 4px;border-radius:3px}
table{width:100%;border-collapse:collapse;margin:8px 0;font-size:9.5pt;break-inside:avoid}
th{text-align:left;background:var(--surf2);color:var(--mut);font-weight:600;border-bottom:1px solid var(--line);padding:6px 8px}
td{border-bottom:1px solid var(--line);padding:6px 8px;vertical-align:top}
figure{margin:10px 0 14px;break-inside:avoid;text-align:center}
figure img{max-width:100%;border:1px solid var(--line);border-radius:6px;box-shadow:var(--shadow)}
figure.m img{max-width:72%}
figure.s img{max-width:52%}
figcaption{font-size:8.5pt;color:var(--mut);margin-top:4px}
.steps{counter-reset:s;list-style:none;padding:0;margin:8px 0}
.steps>li{counter-increment:s;position:relative;padding-left:30px;margin:7px 0}
.steps>li::before{content:counter(s);position:absolute;left:0;top:1px;width:21px;height:21px;border-radius:50%;background:var(--acc);color:var(--bg);font-weight:700;font-size:9pt;display:flex;align-items:center;justify-content:center}
.flow{display:flex;gap:6px;align-items:stretch;margin:10px 0;flex-wrap:wrap}
.flow div{flex:1;min-width:80px;background:var(--surf);border:1px solid var(--line);border-top:3px solid var(--acc);border-radius:6px;padding:7px 8px;font-size:8.8pt;text-align:center}
.flow div b{display:block;font-size:9.5pt}
.flow span{align-self:center;color:var(--mut)}
.part{break-before:page}
.who{display:flex;gap:10px;align-items:center;margin:4px 0 10px}
.who .n{width:38px;height:38px;border-radius:50%;background:var(--acc);color:var(--bg);font-weight:700;font-size:15pt;display:flex;align-items:center;justify-content:center}
.who .x{font-size:9pt;color:var(--mut)}
.say{border-left:3px solid var(--acc2);padding:2px 0 2px 12px;margin:8px 0}
.say p{margin:5px 0}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:8px 0}
.kpis div{background:var(--surf);border:1px solid var(--line);border-radius:6px;padding:7px 9px}
.kpis b{display:block;font-size:13pt;color:var(--acc)}
.kpis span{font-size:8.3pt;color:var(--mut)}
.qa dt{font-weight:600;margin-top:6px;break-after:avoid}
.qa dd{break-before:avoid}
.qa dd{margin:2px 0 6px 0;color:var(--mut)}
.small{font-size:8.8pt;color:var(--mut)}
.resp{display:grid;grid-template-columns:1fr 1fr;gap:10px;align-items:start;margin-top:6px}
.resp>.box{grid-column:1/-1}
.resp figure img{max-width:100%}
.resp figure{margin:4px 0}
h3.rt{margin-top:14px}
"""

def page(title, body, tema):
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>{CSS}@page{{background:{'#12161C' if tema == 'oscuro' else '#FFFFFF'}}}</style></head><body class="{tema}">{body}</body></html>"""

def fig(src, cap, cls=""):
    return f'<figure class="{cls}"><img src="capturas/{src}"><figcaption>{cap}</figcaption></figure>'

def box(t, txt, cls=""):
    return f'<div class="box {cls}"><b class="t">{t}</b>{txt}</div>'

# ---------------------------------------------------------------- GUÍA DE INSTALACIÓN
GUIA = f"""
<div class="cover"><div class="kicker">Proyecto BI · Olist · Guía de instalación</div>
<h1>Cómo instalar el proyecto en tu PC</h1>
<div class="sub">Del repositorio clonado al dashboard, el reporte y la minería funcionando</div>
<div class="meta">Equipo: {' · '.join(EQUIPO)} · {FECHA}</div></div>

<div class="flow"><div><b>9 CSV</b>datos/</div><span>→</span><div><b>OlistDB</b>datos crudos</div><span>→</span>
<div><b>ETL</b>Python + SSIS</div><span>→</span><div><b>OlistDW</b>modelo estrella</div><span>→</span>
<div><b>Consumo</b>Tabular · SSRS · Power BI · Minería</div></div>

{box("Orden importante", "Sigue los pasos en orden: <b>bases → ETL → minería → Power BI</b>. La página Minería de Power BI lee tablas que crea el notebook; si actualizas Power BI antes de correr la minería, verás un error en esas tablas.", "ojo")}

<h2>1. Qué necesitas instalar</h2>
<table><tr><th>Programa</th><th>Para qué</th><th>¿Obligatorio?</th></tr>
<tr><td>Git</td><td>Clonar el repositorio</td><td>Sí (o descarga el ZIP desde GitHub)</td></tr>
<tr><td>SQL Server (Developer o Express) con autenticación de Windows</td><td>Bases OlistDB y OlistDW</td><td>Sí</td></tr>
<tr><td>SQL Server Management Studio (SSMS)</td><td>Ver las bases y tablas</td><td>Recomendado</td></tr>
<tr><td>ODBC Driver 18 for SQL Server</td><td>Conexión de Python con SQL Server</td><td>Sí</td></tr>
<tr><td>Python 3.12 o superior (x64)</td><td>ETL y minería de datos</td><td>Sí</td></tr>
<tr><td>Power BI Desktop</td><td>Dashboard de 8 páginas</td><td>Sí</td></tr>
<tr><td>Visual Studio Community 2026 + extensiones <i>Integration Services</i>, <i>Analysis Services</i> y <i>Reporting Services Projects</i></td><td>Paquete SSIS, modelo Tabular y reporte SSRS</td><td>Solo para esas partes</td></tr>
<tr><td>Microsoft OLE DB Driver 18 for SQL Server</td><td>Ejecutar el paquete SSIS</td><td>Solo para SSIS</td></tr>
<tr><td>SQL Server Analysis Services en modo Tabular</td><td>Desplegar el modelo Tabular</td><td>Solo para Tabular</td></tr></table>
<p class="small">Saber el nombre de tu servidor SQL: en SSMS es lo que escribes en "Server name". Lo más común es <code>localhost</code> (instancia predeterminada) o <code>localhost\\SQLEXPRESS</code>.</p>

<h2>2. Clonar el repositorio</h2>
<p>Abre PowerShell en una carpeta corta (por ejemplo <code>C:\\BI</code>) y ejecuta:</p>
<pre>git clone https://github.com/Mayllecode/INTELIGENCIA-DE-NEGOCIOS.git
cd INTELIGENCIA-DE-NEGOCIOS</pre>
<p>Todos los comandos de esta guía se ejecutan <b>desde esa carpeta raíz</b> (donde están <code>Olist.ps1</code> y <code>reconstruir.py</code>).</p>
<table><tr><th>Carpeta</th><th>Contenido</th></tr>
<tr><td><code>datos/</code></td><td>Los 9 CSV originales de Olist (Kaggle)</td></tr>
<tr><td><code>etl_python/</code></td><td>ETL en Python: valida los CSV y los carga a OlistDB</td></tr>
<tr><td><code>visual_studio/</code></td><td><code>ETL_OlistBI</code> (SSIS), <code>OlistTabular</code>, <code>OlistCubo</code> y <code>OlistReportes</code> (SSRS)</td></tr>
<tr><td><code>mineria/</code></td><td>Notebook de minería de datos (clasificación, segmentación, asociación)</td></tr>
<tr><td><code>powerbi/</code></td><td>Dashboard en formato proyecto (<code>.pbip</code>)</td></tr>
<tr><td><code>plantillas/</code>, <code>sql/</code></td><td>Archivos que ajustan el servidor y permisos</td></tr>
<tr><td><code>documentacion/</code></td><td>Informe, capturas, esta guía y el guion</td></tr></table>

<h2>3. Configurar y crear las bases</h2>
<ol class="steps">
<li>Crea el entorno de Python del ETL e instala su dependencia (cambia <code>3.12</code> por tu versión si es otra):
<pre>py -3.12 -m venv .\\etl_python\\.venv
& .\\etl_python\\.venv\\Scripts\\python.exe -m pip install -r .\\etl_python\\requirements.txt</pre></li>
<li>Configura el proyecto con <b>tu</b> servidor. Esto ajusta las conexiones de Python, SSIS, Tabular, cubo, Power BI y el reporte SSRS:
<pre>& .\\etl_python\\.venv\\Scripts\\python.exe .\\reconstruir.py configurar --servidor 'localhost'</pre>
Si tu servidor es <code>localhost\\SQLEXPRESS</code>, escribe ese nombre entre las comillas.</li>
<li>Crea <b>OlistDB</b> y <b>OlistDW</b> y carga los 9 CSV originales (tarda 1–2 minutos):
<pre>& .\\etl_python\\.venv\\Scripts\\python.exe .\\reconstruir.py crear-bases --servidor 'localhost'</pre></li>
</ol>
{box("¿Tienes Python 3.14?", "Puedes usar el atajo <code>.\\Olist.ps1 -Accion Configurar -Servidor 'localhost'</code> y luego <code>.\\Olist.ps1 -Accion CrearBases -Servidor 'localhost'</code>. Si PowerShell no deja ejecutar scripts, usa los comandos de arriba, que hacen lo mismo.")}
{fig("paso3.png", "Resultado esperado de <code>crear-bases</code>: las 9 tablas originales cargadas en OlistDB.", "m")}

<h2>4. Cargar el Data Warehouse (ETL)</h2>
<p>Elige <b>una</b> de las dos rutas; ambas construyen el mismo OlistDW.</p>
<h3>Ruta A — Con SSIS (Visual Studio)</h3>
<ol class="steps"><li>Abre <code>visual_studio\\ETL_OlistBI\\ETL_OlistBI.sln</code> en Visual Studio Community.</li>
<li>Abre el paquete <code>ETL_OlistBI.dtsx.dtsx</code> y pulsa <b>Iniciar</b>. La primera tarea llama a Python; después SSIS carga las dimensiones y <code>Fact_Ventas</code>.</li></ol>
<div class="grid2">{fig("ssis_diseno.png", "Flujo de control del paquete SSIS.")}{fig("ssis_ok.png", "Ejecución correcta: todas las tareas en verde.")}</div>
<h3>Ruta B — Sin Visual Studio</h3>
<pre>& .\\etl_python\\.venv\\Scripts\\python.exe .\\reconstruir.py cargar --servidor 'localhost'</pre>
<h3>Verificar la carga</h3>
<pre>& .\\etl_python\\.venv\\Scripts\\python.exe .\\reconstruir.py verificar --servidor 'localhost'</pre>
{box("Control esperado", "<b>112.650</b> ítems · <b>98.666</b> pedidos · <b>R$ 13.591.643,70</b> en ventas de productos · <b>0</b> duplicados. Si ves estos números, el DW quedó bien.", "ok")}
{fig("paso5.png", "Verificación y tablas del modelo estrella en OlistDW.", "m")}
{fig("ssms_final.png", "Las dos bases vistas desde SSMS.", "m")}

<h2>5. Minería de datos</h2>
<ol class="steps">
<li>Crea el entorno de minería (es distinto al del ETL) e instala las librerías (pandas, scikit-learn, mlxtend, matplotlib, jupyter):
<pre>py -3.12 -m venv .\\mineria\\.venv
& .\\mineria\\.venv\\Scripts\\python.exe -m pip install -r .\\mineria\\requirements.txt</pre></li>
<li>Ejecuta el notebook completo (tarda unos 2 minutos). Lee OlistDB, entrena los modelos y crea en OlistDW las tablas <code>Mineria_RiesgoPedido</code>, <code>Mineria_SegmentoCliente</code>, <code>Mineria_Reglas</code> y <code>Mineria_Metricas</code>:
<pre>cd mineria
& .\\.venv\\Scripts\\jupyter nbconvert --to notebook --execute --inplace Mineria_Olist.ipynb
cd ..</pre></li>
<li>Para verlo paso a paso, abre <code>mineria\\Mineria_Olist.ipynb</code> en VS Code, elige el kernel <code>mineria\\.venv</code> y pulsa <b>Run All</b>.</li></ol>
{fig("mineria_notebook.png", "Inicio del notebook: técnicas, preguntas de negocio y conexión al servidor configurado.", "m")}

<h2>6. Power BI</h2>
<ol class="steps">
<li>Abre <code>powerbi\\Dashboard_Olist_Final.pbip</code> con Power BI Desktop (las carpetas <code>.Report</code> y <code>.SemanticModel</code> deben quedar al lado).</li>
<li>Pulsa <b>Inicio → Actualizar</b>. Si pide credenciales, elige <b>Windows</b> → "Usar mis credenciales actuales".</li>
<li>Navega con los botones de arriba. En Power BI Desktop se usa <b>Ctrl + clic</b> sobre el botón.</li></ol>
{fig("pbi_1_resumen.png", "Página Resumen con la paleta corporativa del dashboard.")}
{fig("pbi_8_mineria.png", "Página 8, Minería: resultados del notebook dentro del dashboard.")}

<h2>7. Reporting Services (SSRS)</h2>
<ol class="steps">
<li>Instala la extensión <b>Microsoft Reporting Services Projects</b> (archivo <code>Microsoft.DataTools.ReportingServices.vsix</code> o desde Extensiones → Administrar extensiones) y reinicia Visual Studio.</li>
<li>Abre <code>visual_studio\\OlistReportes\\OlistReportes.slnx</code>.</li>
<li>Abre <b>Informes → RPT_VentasPorAnioCategoria.rdl</b> y pulsa la pestaña <b>Preview</b>. El parámetro <b>Año</b> trae todos los años marcados; puedes elegir solo uno y pulsar <b>Ver informe</b>.</li></ol>
<div class="grid2">{fig("ssrs_diseno.png", "Diseño: grupos Año → Categoría.")}{fig("ssrs_preview_total.png", "Última página: Total general = R$ 13.591.643,70 (cuadra con el control).")}</div>

<h2>8. Analysis Services Tabular (opcional)</h2>
<p>Abre <code>visual_studio\\OlistTabular\\OlistTabular.sln</code> para revisar el modelo. Para desplegarlo necesitas una instancia SSAS en modo Tabular; en este equipo se desplegó con <code>visual_studio\\OlistTabular\\desplegar_tabular.ps1</code>. La cuenta de servicio de SSAS necesita lectura en OlistDW (<code>sql\\Permisos-SSAS.sql</code>).</p>
{fig("paso7.png", "Despliegue y consultas DAX del modelo OlistTabular.", "m")}

<h2>9. Problemas frecuentes</h2>
<table><tr><th>Síntoma</th><th>Solución</th></tr>
<tr><td>"La cadena de certificación fue emitida por una entidad en la que no se confía" (SSL)</td><td>Es el certificado local de SQL Server. En conexiones manuales activa <b>Trust Server Certificate</b> (en Visual Studio: <i>Advanced…</i> → <code>TrustServerCertificate = True</code>; en <code>sqlcmd</code> agrega <code>-C</code>). El proyecto ya lo trae configurado.</td></tr>
<tr><td>En Visual Studio no aparece la plantilla de Reporting Services</td><td>Si VS está en español se llama <b>"Proyecto de servidor de informes"</b>: busca <i>informes</i>. Si no sale, cierra VS y ejecuta <code>devenv /updateconfiguration</code>.</td></tr>
<tr><td>"No se puede conectar con el origen de datos" en SSRS</td><td>Abre <code>DS_OlistDW.rds</code> → pestaña <b>Credenciales</b> → "Usar autenticación de Windows". Revisa que el servidor sea el tuyo.</td></tr>
<tr><td><code>crear-bases</code> se detiene porque las bases ya existen</td><td>Es una protección para no borrar nada. Usa otra instancia o elimina OlistDB/OlistDW a mano si de verdad quieres empezar de cero.</td></tr>
<tr><td>Power BI marca error en tablas <code>Mineria_*</code></td><td>Falta correr el notebook (paso 5). Ejecútalo y vuelve a Actualizar.</td></tr>
<tr><td>Power BI no conecta</td><td>Revisa que hayas corrido <code>configurar</code> con tu servidor antes de abrir el <code>.pbip</code>.</td></tr></table>
<p class="small">Datos: Brazilian E-Commerce Public Dataset by Olist (Kaggle), licencia en <code>datos/FUENTE.txt</code>.</p>
"""

# ---------------------------------------------------------------- GUION
def parte(n, nombre, titulo, mins, muestra, dice, cifras, preguntas, extra="", paso=""):
    li = "".join(f"<li>{m}</li>" for m in muestra)
    ps = "".join(f"<p>{p}</p>" for p in dice)
    qa = "".join(f"<dt>{q}</dt><dd>{a}</dd>" for q, a in preguntas)
    i = extra.find("<figure")
    aviso, extra = (extra[:i], extra[i:]) if i > 0 else ("", extra)  # los avisos van antes de las preguntas
    return f"""<section class="part"><h2>Parte {n} · {titulo}</h2>
<div class="who"><div class="n">{n}</div><div><b>{nombre}</b><div class="x">≈ {mins} minutos</div></div></div>
<h3>Qué vas a mostrar</h3><ul>{li}</ul>
<h3>Qué decir</h3><div class="say">{ps}</div>
<h3>Cifras que debes saber</h3><div class="kpis">{cifras}</div>
{aviso}<h3>Si te preguntan…</h3><dl class="qa">{qa}</dl>
{f'<p class="small"><b>Pase:</b> {paso}</p>' if paso else ''}
<h3 class="rt">Capturas de respaldo (si algo falla en vivo)</h3><div class="resp">{extra}</div></section>"""

k = lambda v, t: f"<div><b>{v}</b><span>{t}</span></div>"

GUION = f"""
<div class="cover"><div class="kicker">Proyecto BI · Olist · Guion de exposición</div>
<h1>Qué expone cada integrante</h1>
<div class="sub">Qué mostrar, qué decir, las cifras clave y las preguntas probables</div>
<div class="meta">{FECHA}</div></div>

<h2>Orden de la exposición</h2>
<table><tr><th>#</th><th>Integrante</th><th>Parte</th><th>Muestra en vivo</th><th>Tiempo</th></tr>
<tr><td>1</td><td>Guillermo Ramos</td><td>Negocio y datos (CSV → OlistDB)</td><td>Carpeta de CSV y SSMS</td><td>≈ 3 min</td></tr>
<tr><td>2</td><td>David Piñarreta</td><td>Modelo estrella y ETL (OlistDW + SSIS)</td><td>Paquete SSIS y SSMS</td><td>≈ 4 min</td></tr>
<tr><td>3</td><td>Christian Guevara</td><td>Tabular y Reporting Services</td><td>Visual Studio: reporte en Preview</td><td>≈ 4 min</td></tr>
<tr><td>4</td><td>David Brenis</td><td>Dashboard de Power BI</td><td>Power BI Desktop</td><td>≈ 4 min</td></tr>
<tr><td>5</td><td>Fran Maylle</td><td>Minería de datos y cierre</td><td>Notebook y página Minería</td><td>≈ 5 min</td></tr></table>
<p class="small">Las partes 1 a 4 se asignaron al azar; la minería la expone Fran. Los tiempos son una propuesta (≈ 20 min + preguntas): ajústenlos al tiempo que les dé el profesor.</p>

<div class="flow"><div><b>1 · Datos</b>9 CSV → OlistDB</div><span>→</span><div><b>2 · DW + ETL</b>Python + SSIS → OlistDW</div><span>→</span>
<div><b>3 · Modelos y reportes</b>Tabular · SSRS</div><span>→</span><div><b>4 · Dashboard</b>Power BI</div><span>→</span><div><b>5 · Minería</b>Python → Power BI</div></div>

<h3>Antes de empezar (checklist)</h3>
<ul>
<li>SQL Server encendido y SSMS abierto con <b>OlistDB</b> y <b>OlistDW</b> expandidas.</li>
<li>Power BI abierto en la página <b>Resumen</b>, ya actualizado. <b>No pulsar Actualizar durante la expo.</b></li>
<li>Visual Studio con el paquete SSIS abierto (pestaña <i>Flujo de control</i>) y otra ventana con <code>OlistReportes.slnx</code> y el reporte en <b>Preview</b>.</li>
<li>VS Code con <code>mineria/Mineria_Olist.ipynb</code> abierto (ya ejecutado; no volver a correrlo en vivo).</li>
<li>Este PDF y el informe abiertos por si algo falla: todas las capturas están aquí como respaldo.</li>
</ul>
{box("Mensaje central del proyecto", "Construimos el ciclo completo de BI sobre datos reales de un e-commerce brasileño: desde 9 archivos CSV hasta un dashboard, un reporte formal y modelos de minería que ayudan a decidir. Todas las cifras cuadran entre sí: <b>112.650 ítems, 98.666 pedidos y R$ 13.591.643,70</b> en ventas de productos.")}

{parte(1, "Guillermo Ramos", "Negocio y datos", 3,
 ["La carpeta <code>datos/</code> con los 9 CSV (captura abajo).",
  "SSMS: base <b>OlistDB</b> → Tablas → clic derecho en <code>olist_orders_dataset</code> → <i>Seleccionar las primeras 1000 filas</i>."],
 ["Buenos días. Nuestro proyecto trabaja con <b>Olist</b>, un marketplace brasileño que conecta pequeñas tiendas con grandes portales de venta. Usamos su dataset público: pedidos reales y anonimizados entre <b>2016 y 2018</b>.",
  "La pregunta de negocio es simple: <b>¿cómo le va a Olist en ventas, logística, satisfacción de clientes y vendedores, y qué debería mejorar?</b>",
  "Los datos vienen en <b>9 archivos CSV</b>: clientes, pedidos, ítems de cada pedido, pagos, reseñas, productos, vendedores, geolocalización y la traducción de categorías.",
  "El primer paso fue cargarlos tal cual a una base de SQL Server llamada <b>OlistDB</b>. Es nuestra zona de datos crudos: no se modifica nada, solo se valida que todo llegue completo. Por ejemplo, aquí están los 99.441 pedidos y los 112.650 ítems.",
  "Con los datos ya en SQL Server, mi compañero David les explica cómo los ordenamos para analizarlos."],
 k("9", "archivos CSV") + k("99.441", "pedidos en el CSV") + k("112.650", "ítems de pedido") + k("2016–2018", "periodo"),
 [("¿Por qué dos bases (OlistDB y OlistDW)?", "OlistDB guarda los datos crudos tal como llegan; OlistDW tiene el modelo ya preparado para análisis. Si algo falla en el ETL, siempre podemos recargar desde OlistDB sin tocar los CSV."),
  ("¿Los datos son reales?", "Sí, son pedidos reales publicados por Olist en Kaggle, con los nombres de clientes y tiendas anonimizados."),
  ("¿Usan las 9 tablas?", "Se cargan las 9. La de geolocalización (1 millón de filas) no entra al modelo de análisis porque para nuestras preguntas basta con el estado y la ciudad.")],
 fig("csv.png", "Respaldo: los 9 CSV originales.", "m") + fig("paso3.png", "Respaldo: carga de las 9 tablas en OlistDB.", "m"),
 "“Con los datos ya en SQL Server, David les explica cómo los ordenamos para analizarlos.”")}

{parte(2, "David Piñarreta", "Modelo estrella y ETL", 4,
 ["Visual Studio: paquete <code>ETL_OlistBI</code>, pestaña <i>Flujo de control</i>.",
  "SSMS: base <b>OlistDW</b> → tablas <code>Fact_Ventas</code> y las 4 <code>Dim_</code>."],
 ["Para analizar rápido diseñamos un <b>modelo estrella</b> en la base <b>OlistDW</b>. En el centro está la tabla de hechos <b>Fact_Ventas</b>, con una fila por cada producto vendido: 112.650 filas con precio, flete, pago y la reseña.",
  "Alrededor están las cuatro dimensiones que responden <i>quién, qué, cuándo y dónde</i>: <b>Cliente</b>, <b>Producto</b>, <b>Tiempo</b> y <b>Vendedor</b>.",
  "Para llenarlo hicimos un <b>ETL</b> en dos partes. Primero, un script de <b>Python</b> valida los CSV: revisa columnas y tipos y corrige los montos a centavos exactos. Después, el paquete de <b>SSIS</b> en Visual Studio carga las dimensiones y la tabla de hechos.",
  "Al final, un control verifica que todo cuadre: <b>112.650 ítems, 98.666 pedidos, R$ 13.591.643,70 y cero duplicados</b>. Esos mismos números van a aparecer en el reporte y en el dashboard.",
  "Con el Data Warehouse listo, Christian les muestra las dos primeras formas de consumirlo."],
 k("112.650", "filas en Fact_Ventas") + k("98.666", "pedidos con ítems") + k("R$ 13,59 mill.", "ventas de productos") + k("0", "duplicados"),
 [("¿Por qué el grano es el ítem y no el pedido?", "Porque un pedido puede tener varios productos de distintas categorías y vendedores; al nivel ítem no se pierde ese detalle y luego se puede sumar por pedido."),
  ("¿Por qué Python y SSIS?", "Python hace la validación y limpieza, que es más fácil de programar; SSIS orquesta la carga al DW, que es lo que vimos en clase. También hay una ruta solo con Python que produce exactamente el mismo DW."),
  ("¿Por qué 98.666 pedidos y no 99.441?", "Hay 775 pedidos sin ítems: 603 marcados como 'no disponibles' y 164 cancelados, entre otros. No tienen ventas, así que no entran a la tabla de hechos.")],
 fig("ssis_diseno.png", "Respaldo: flujo del paquete SSIS.", "m") + fig("paso5.png", "Respaldo: verificación y filas del modelo estrella.", "m"),
 "“Con el Data Warehouse listo, Christian les muestra las dos primeras formas de consumirlo.”")}

{parte(3, "Christian Guevara", "Tabular y Reporting Services", 4,
 ["Captura del despliegue del modelo Tabular (abajo).",
  "Visual Studio: <code>OlistReportes</code> → <code>RPT_VentasPorAnioCategoria.rdl</code> en <b>Preview</b>. Cambia el parámetro Año a solo <b>2018</b> y pulsa <i>Ver informe</i>; luego vuelve a marcar todos y ve a la última página."],
 ["Sobre el Data Warehouse construimos un <b>modelo Tabular</b> en Analysis Services. Es una capa semántica en memoria: define relaciones y medidas una sola vez para que cualquier herramienta (Excel, Power BI) las reutilice. Lo desplegamos en el servidor y procesamos las 5 tablas.",
  "La segunda forma de consumo es un <b>reporte formal con Reporting Services</b>. A diferencia del dashboard, que es para explorar, este reporte es para <b>imprimir o enviar</b>: tamaño A4 horizontal, numeración de páginas y fecha de generación.",
  "Muestra las ventas por <b>año y categoría</b>, con subtotal por año y total general. Tiene un <b>parámetro Año</b>: si elijo solo 2018, el reporte se recalcula al instante.",
  "En la última página, el total general da <b>R$ 13.591.643,70 y 112.650 ítems</b>, exactamente el control del ETL. Así comprobamos que el reporte lee bien el Data Warehouse.",
  "Ahora David les muestra el dashboard interactivo."],
 k("R$ 15,85 mill.", "Total Pagado (Tabular)") + k("6", "páginas del reporte SSRS") + k("R$ 120,65", "precio medio por ítem") + k("4,03", "reseña media"),
 [("¿Qué diferencia hay entre el reporte SSRS y Power BI?", "SSRS hace reportes paginados con formato fijo para imprimir o exportar a PDF y Excel; Power BI es para explorar con filtros e interacciones."),
  ("¿El reporte está publicado en un servidor?", "Lo mostramos desde Visual Studio porque en el equipo no está instalado el servidor web de Reporting Services; el proyecto está listo para desplegarse en uno."),
  ("¿Por qué Tabular si ya tienen Power BI?", "Porque centraliza las medidas en el servidor: varios reportes y usuarios usan la misma definición de 'ventas'."),
  ("¿Qué diferencia hay entre 'Total Pagado' y 'Ventas netas'?", "Ventas netas (R$ 13,59 mill.) es solo el precio de los productos. Total Pagado (R$ 15,85 mill.) es lo que pagaron los clientes, incluido el flete; se calcula contando el pago una sola vez por pedido, porque en la tabla de hechos ese pago se repite en cada ítem.")],
 fig("paso7.png", "Respaldo: despliegue y consultas DAX del Tabular.", "m")
 + fig("ssrs_preview.png", "Respaldo: primera página del reporte SSRS.", "m"),
 "“Ahora David les muestra el dashboard interactivo.”")}

{parte(4, "David Brenis", "Dashboard de Power BI", 4,
 ["Power BI Desktop. Recorrido sugerido: <b>Resumen → Productos → Geografía → Satisfacción → Hallazgos</b>. Para cambiar de página usa <b>Ctrl + clic</b> en los botones de arriba.",
  "Si da tiempo, filtra Año = 2018 en el panel izquierdo para mostrar que los filtros se comparten entre páginas."],
 ["El dashboard tiene <b>8 páginas</b> conectadas al Data Warehouse y una paleta sobria pensada para presentarse a una empresa. A la izquierda hay filtros que se comparten entre páginas.",
  "En el <b>Resumen</b> se ve el tamaño del negocio: <b>R$ 14 millones</b> en ventas de productos, <b>99 mil pedidos</b>, un ticket medio de <b>R$ 138</b> y <b>77,5 %</b> de clientes satisfechos. Las ventas crecen hasta 2018; la caída del último mes se debe a que el dataset se corta ahí, no a una crisis.",
  "En <b>Productos</b> aplicamos Pareto: <b>17 de 72 categorías generan el 79,6 %</b> de las ventas. Esas son las que hay que cuidar.",
  "En <b>Geografía</b>: <b>São Paulo concentra el 38 %</b> de las ventas y el flete representa el <b>16,6 %</b> de lo vendido, mucho más en los estados del norte y noreste.",
  "En <b>Satisfacción</b>: el <b>14,2 %</b> de los pedidos con reseña tiene 1 o 2 estrellas. Y en <b>Hallazgos</b> resumimos tres recomendaciones: diversificar mercados fuera de São Paulo, mejorar el servicio en las categorías peor calificadas y priorizar las categorías A.",
  "La pregunta que queda es <i>¿por qué</i> hay clientes insatisfechos y qué tipos de clientes tenemos. Eso lo responde Fran con minería de datos."],
 k("R$ 14 mill.", "ventas de productos") + k("77,5 %", "satisfechos (4–5 ★)") + k("38 %", "ventas en São Paulo") + k("17 de 72", "categorías = 79,6 % de ventas"),
 [("¿Por qué 'R$ 14 mill.' si el control dice 13,59?", "Es el mismo número redondeado por el formato de la tarjeta: R$ 13.591.643,70."),
  ("¿Import o DirectQuery?", "Import: el volumen (≈ 113 mil filas) cabe de sobra en memoria y las páginas responden al instante."),
  ("¿Qué significa la clase ABC?", "Ordena las categorías por ventas: A son las que suman hasta el 80 %, B hasta el 95 % y C el resto.")],
 fig("pbi_1_resumen.png", "Respaldo: Resumen ejecutivo.") + fig("pbi_7_hallazgos.png", "Respaldo: Hallazgos y recomendaciones."),
 "“La pregunta que queda es por qué hay clientes insatisfechos… eso lo responde Fran con minería de datos.”")}

{parte(5, "Fran Maylle", "Minería de datos y cierre", 5,
 ["VS Code: <code>mineria/Mineria_Olist.ipynb</code> (ya ejecutado). Baja hasta el gráfico <i>Mala reseña según puntualidad</i> y el árbol de decisión.",
  "Power BI: página <b>Minería</b> (Ctrl + clic en el botón Minería)."],
 ["El dashboard nos dice <b>qué pasó</b>; la minería nos ayuda a <b>anticipar qué va a pasar y decidir qué hacer</b>. Aplicamos las tres técnicas del curso en Python, leyendo directamente de SQL Server.",
  "<b>Clasificación.</b> Quisimos predecir si un pedido va a terminar con mala reseña. Usamos 95.824 pedidos entregados: con el 80 % entrenamos un árbol de decisión y un Random Forest, y con el 20 % que el modelo nunca vio comprobamos que acierta el <b>84,6 %</b>. La variable que más pesa es el <b>retraso en la entrega</b>: los pedidos que llegan tarde tienen mala reseña el <b>62 %</b> de las veces, contra el <b>9 %</b> de los que llegan a tiempo. El modelo da a cada pedido una probabilidad: en el grupo de <b>riesgo alto</b>, el 66 % realmente terminó mal, contra el 6 % en riesgo bajo.",
  "<b>Segmentación.</b> Con K-means y las variables RFM (hace cuánto compró, cuántas veces y cuánto gastó) salieron 4 grupos. El hallazgo fuerte: solo el <b>3 %</b> de los clientes vuelve a comprar. El resto son clientes recientes de gasto alto, recientes de gasto bajo e inactivos de más de un año.",
  "<b>Asociación.</b> Con Apriori vimos dos cosas. Primero, la compra cruzada es casi nula: solo el <b>0,75 %</b> de los pedidos mezcla categorías, así que hay una oportunidad de 'comprados juntos'. Segundo, la regla <i>llegó tarde → mala reseña</i> tiene un <b>lift de 4,9</b>: ocurre casi 5 veces más que en un pedido cualquiera.",
  "Los resultados se guardan en tablas de OlistDW y Power BI los muestra en la página <b>Minería</b>, así que el negocio los ve en el mismo dashboard.",
  "<b>Cierre.</b> En resumen, construimos el ciclo completo de BI: datos crudos, Data Warehouse, ETL, modelo Tabular, reporte formal, dashboard y minería, y todas las cifras cuadran entre sí. Nuestra recomendación principal para Olist es <b>cuidar la puntualidad de las entregas</b> y crear <b>programas de segunda compra</b>. Muchas gracias; quedamos atentos a sus preguntas."],
 k("84,6 %", "acierto (Random Forest)") + k("62 % vs 9 %", "mala reseña: tarde vs a tiempo") + k("3 %", "clientes recurrentes") + k("4,9", "lift tarde → mala reseña"),
 [("¿Por qué el recall es ~50 % si el acierto es 85 %?", "Porque solo el 12,8 % de los pedidos tiene mala reseña (clases desbalanceadas). Por eso usamos <i>class_weight='balanced'</i> y miramos también ROC-AUC (0,75) y no solo el acierto."),
  ("¿Por qué k = 4?", "Por el método del codo y la silueta; además, 4 grupos se pueden explicar fácilmente al negocio."),
  ("¿La asociación prueba que el retraso causa la mala reseña?", "No: las reglas muestran que ocurren juntas, no causalidad. Pero el patrón es muy fuerte y coincide con la clasificación."),
  ("¿Dónde se entrenó?", "En Python (scikit-learn y mlxtend) en la misma laptop; el notebook está en el repositorio y se puede volver a ejecutar.")],
 fig("mineria_clas_puntualidad.png", "Respaldo: mala reseña según puntualidad.", "s")
 + fig("mineria_clas_arbol.png", "Respaldo: árbol de decisión (2 niveles).", "m")
 + fig("pbi_8_mineria.png", "Respaldo: página Minería en Power BI."))}
"""

for nombre, cuerpo, titulo in [("Guia_Instalacion_Olist", GUIA, "Guía de instalación Olist"),
                               ("Guion_Exposicion_Olist", GUION, "Guion de exposición Olist")]:
    for tema in ("claro",):  # una sola versión: fondo blanco con detalles oscuros
        h = DOC / f"_{nombre}.html"
        h.write_text(page(titulo, cuerpo, tema), encoding="utf-8")
        pdf = DOC / f"{nombre}.pdf"
        perfil = pathlib.Path(tempfile.mkdtemp(prefix="edge_pdf_"))  # perfil aparte: no choca con Edge abierto
        subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={perfil}",
                        f"--print-to-pdf={pdf}", h.as_uri()], check=True, capture_output=True, timeout=180)
        shutil.rmtree(perfil, ignore_errors=True)
        h.unlink()
        print("PDF:", pdf.name)
