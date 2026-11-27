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

# ---------------------------------------------------------------- MANUAL DE DEMOSTRACIÓN
code = lambda s: "<pre>" + html.escape(s.strip("\n")) + "</pre>"
def tabla(cab, filas, anchos=None):
    ths = "".join(f'<th{f" style=\"width:{a}\"" if anchos else ""}>{c}</th>' for c, a in zip(cab, anchos or [None] * len(cab)))
    return "<table><tr>" + ths + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas) + "</table>"
def resultado(txt):
    return f'<div class="box ok"><b class="t">Resultado esperado</b>{txt}</div>'

MANUAL = f"""
<div class="cover"><div class="kicker">Proyecto BI · Olist · Manual de demostración</div>
<h1>Cómo mostrar cada parte del proyecto</h1>
<div class="sub">Dónde hacer clic, qué consultar y qué decir: bases de datos, ETL con sus columnas, Tabular, Reporting Services, Power BI y minería</div>
<div class="meta">Equipo: {' · '.join(EQUIPO)} · {FECHA}</div></div>

{box("Cómo practicar con este manual", "Sigue las secciones en orden con tu PC al lado. Todas las consultas están listas en <code>documentacion/consultas_demo.sql</code>, numeradas igual que aquí (Consulta 1, 2, 3…): ábrelo en SSMS, selecciona una consulta y pulsa <b>F5</b>. Debajo de cada consulta está el resultado que debe salir; si te sale igual, la base está bien.")}

<h2>1. Mapa: qué se muestra y con qué programa</h2>
<div class="flow"><div><b>9 CSV</b>carpeta datos/</div><span>→</span><div><b>Python</b>etl.py valida</div><span>→</span>
<div><b>OlistDB</b>dbo + etl_python</div><span>→</span><div><b>SSIS</b>7 tareas</div><span>→</span><div><b>OlistDW</b>estrella</div><span>→</span>
<div><b>Consumo</b>Tabular · SSRS · Power BI · Minería</div></div>
{tabla(["Qué quiere ver el profesor", "Programa", "Dónde está"],
 [["Las bases de datos, tablas y columnas", "SSMS (Management Studio)", "Servidor <code>localhost</code> → OlistDB y OlistDW"],
  ["La limpieza y validación de los CSV", "Explorador de archivos + navegador", "<code>etl_python/etl.py</code> y <code>etl_python/salidas/…/auditoria.html</code>"],
  ["El ETL, sus tareas y el mapeo de columnas", "Visual Studio", "<code>visual_studio/ETL_OlistBI/ETL_OlistBI.sln</code>"],
  ["El modelo Tabular y sus medidas", "Visual Studio y SSMS (Analysis Services)", "<code>visual_studio/OlistTabular/OlistTabular.sln</code>"],
  ["El reporte formal", "Visual Studio", "<code>visual_studio/OlistReportes/OlistReportes.slnx</code>"],
  ["El dashboard y su modelo", "Power BI Desktop", "<code>powerbi/Dashboard_Olist_Final.pbip</code>"],
  ["La minería de datos", "VS Code (o el navegador)", "<code>mineria/Mineria_Olist.ipynb</code>"]], ["38%", "24%", "38%"])}

<h2>2. Conectarse en SSMS</h2>
<ol class="steps">
<li>Abre <b>SQL Server Management Studio 21</b>. En la ventana <i>Conectar al servidor</i>: <b>Tipo de servidor</b> = Motor de base de datos; <b>Nombre del servidor</b> = <code>localhost</code>; <b>Autenticación</b> = Autenticación de Windows.</li>
<li>En <b>Cifrado</b> deja <i>Obligatorio</i> y marca <b>Confiar en el certificado del servidor</b> (Trust server certificate). Sin eso sale el error de "cadena de certificación no confiable".</li>
<li>Pulsa <b>Conectar</b>. A la izquierda, en el <b>Explorador de objetos</b>, abre <b>Bases de datos</b>: ahí están <b>OlistDB</b> y <b>OlistDW</b>.</li>
<li>Para ver las columnas de una tabla: <b>Bases de datos → OlistDW → Tablas → dbo.Fact_Ventas → Columnas</b>. En <b>Claves</b> están la clave primaria (PK) y las foráneas (FK).</li>
<li>Para ver datos: clic derecho en la tabla → <b>Seleccionar las primeras 1000 filas</b>.</li>
<li>Para las consultas del manual: <b>Archivo → Abrir → Archivo</b> → <code>documentacion\\consultas_demo.sql</code>.</li></ol>
{fig("ssms_final.png", "Las dos bases del proyecto en el Explorador de objetos de SSMS.", "m")}
<h3>Consulta 1 · Las bases del proyecto</h3>
{resultado("Dos filas: <b>OlistDB</b> y <b>OlistDW</b>, creadas el 06/11/2026.")}

<h2>3. OlistDB: los datos crudos y los datos limpios</h2>
<p>OlistDB tiene <b>dos esquemas</b> con las mismas 9 tablas: <code>dbo</code> guarda los CSV <b>tal como llegan</b> (nunca se modifican) y <code>etl_python</code> guarda la versión que el ETL de Python ya <b>validó y limpió</b>. SSIS lee siempre de <code>etl_python</code>.</p>
{tabla(["Tabla (CSV)", "Qué guarda", "Filas dbo", "Filas etl_python", "Clave natural"],
 [["olist_customers_dataset", "Clientes: ciudad y estado", "99.441", "99.441", "customer_id"],
  ["olist_orders_dataset", "Pedidos: estado y 5 fechas (compra, aprobación, envío, entrega, entrega estimada)", "99.441", "99.441", "order_id"],
  ["olist_order_items_dataset", "Ítems de cada pedido: producto, vendedor, precio y flete", "112.650", "112.650", "order_id + order_item_id"],
  ["olist_order_payments_dataset", "Pagos: tipo, cuotas y valor", "103.886", "103.886", "order_id + payment_sequential"],
  ["olist_order_reviews_dataset", "Reseñas: puntaje 1–5 y comentario", "99.224", "99.224", "review_id + order_id"],
  ["olist_products_dataset", "Productos: categoría, peso y medidas", "32.951", "32.951", "product_id"],
  ["olist_sellers_dataset", "Vendedores: ciudad y estado", "3.095", "3.095", "seller_id"],
  ["product_category_name_translation", "Categoría en portugués → inglés", "71", "71", "product_category_name"],
  ["olist_geolocation_dataset", "Coordenadas por código postal", "1.000.163", "<b>738.332</b>", "— (sin clave)"]], ["30%", "33%", "11%", "13%", "13%"])}
<h3>Qué cambió la limpieza de Python</h3>
<ul>
<li><b>Geolocalización:</b> se eliminaron <b>261.831 filas repetidas exactas</b> (1.000.163 → 738.332).</li>
<li><b>Montos</b> (<code>price</code>, <code>freight_value</code>, <code>payment_value</code>): pasan de <code>float</code> (decimal aproximado) a <code>decimal(18,2)</code>, centavos exactos.</li>
<li><b>Códigos postales</b> se guardan como número (por ejemplo, 05351 → 5351): 23.995 celdas en clientes y 1.027 en vendedores.</li>
<li>No se inventan datos: los nulos legítimos (por ejemplo, la fecha de entrega de un pedido cancelado) se conservan.</li></ul>
<h3>Consulta 2 · Tablas por esquema y sus filas</h3>
{resultado("19 filas: cada tabla aparece dos veces (dbo y etl_python) con las cifras de la tabla de arriba, más <code>dbo.OlistPaqueteInfo</code> (1 fila de control).")}
<h3>Consulta 3 · Columnas de una tabla original</h3>
{resultado("Las 7 columnas de <code>olist_order_items_dataset</code>: order_id, order_item_id, product_id, seller_id, shipping_limit_date, price (float), freight_value (float).")}
<h3>Consulta 4 · Efecto de la limpieza</h3>
{resultado("<code>dbo (crudo)</code> = 1.000.163 · <code>etl_python (limpio)</code> = 738.332.")}

<h2>4. OlistDW: el modelo estrella, tabla por tabla</h2>
<p>Cada dimensión tiene una <b>clave sustituta</b> (<code>…_key</code>, entero autonumérico IDENTITY) y conserva la <b>clave natural</b> de Olist (<code>customer_id</code>, <code>product_id</code>…). La tabla de hechos se une a las dimensiones por las claves sustitutas: son enteros, más rápidos que los textos de 32 caracteres.</p>
<h3>Fact_Ventas · una fila por ítem vendido (112.650)</h3>
{tabla(["Columna", "Tipo", "Rol", "De dónde sale"],
 [["venta_key", "int IDENTITY", "Clave primaria", "La genera SQL Server (1, 2, 3…)"],
  ["tiempo_key", "int", "FK → Dim_Tiempo", "Fecha de compra del pedido"],
  ["cliente_key", "int", "FK → Dim_Cliente", "customer_id del pedido"],
  ["producto_key", "int", "FK → Dim_Producto", "product_id del ítem"],
  ["vendedor_key", "int", "FK → Dim_Vendedor", "seller_id del ítem"],
  ["order_id", "nvarchar(50)", "Dimensión degenerada", "Identificador del pedido (para contar pedidos)"],
  ["order_item_id", "int", "Dimensión degenerada", "Número del ítem dentro del pedido (1, 2, 3…)"],
  ["precio", "decimal(10,2)", "Medida", "price del ítem → <b>Ventas netas</b>"],
  ["flete", "decimal(10,2)", "Medida", "freight_value del ítem"],
  ["valor_pago", "decimal(10,2)", "Medida (del pedido)", "Suma de los pagos del pedido; se repite en cada ítem"],
  ["review_score", "int", "Medida", "Peor reseña del pedido (1–5); vacía en 942 ítems sin reseña"]], ["19%", "17%", "22%", "42%"])}
<h3>Las 4 dimensiones</h3>
{tabla(["Dimensión", "Filas", "Columnas"],
 [["Dim_Cliente", "99.441", "<b>cliente_key</b> (PK) · customer_id · customer_city · customer_state"],
  ["Dim_Producto", "32.951", "<b>producto_key</b> (PK) · product_id · categoria (portugués) · categoria_en (inglés) · peso_g · largo_cm · alto_cm · ancho_cm"],
  ["Dim_Tiempo", "774", "<b>tiempo_key</b> (PK) · fecha · anio · mes · dia · trimestre · nombre_mes — un día por fila, del 04/09/2016 al 17/10/2018"],
  ["Dim_Vendedor", "3.095", "<b>vendedor_key</b> (PK) · seller_id · seller_city · seller_state"]], ["18%", "10%", "72%"])}
<h3>Consulta 5 · Tablas del DW y sus filas</h3>
{resultado("Fact_Ventas 112.650 · Dim_Cliente 99.441 · Dim_Producto 32.951 · Dim_Tiempo 774 · Dim_Vendedor 3.095 · las 4 tablas Mineria_* · OlistPaqueteInfo 1.")}
<h3>Consulta 6 · Columnas de Fact_Ventas</h3>
{resultado("Las 11 columnas de la tabla de arriba, con precio, flete y valor_pago como <code>decimal(10,2)</code>.")}
<h3>Consulta 7 · Las claves foráneas (la "estrella")</h3>
{resultado("4 filas: Fact_Ventas.cliente_key → Dim_Cliente, producto_key → Dim_Producto, tiempo_key → Dim_Tiempo y vendedor_key → Dim_Vendedor. Es la prueba de que el modelo es una estrella.")}
<h3>Consulta 8 · Un hecho con sus 4 dimensiones</h3>
{resultado("5 ítems con su fecha, estado del cliente, categoría, estado del vendedor, precio, flete y reseña. Sirve para explicar que con 4 JOIN se responde quién, qué, cuándo y dónde.")}
<h3>Consulta 9 · Control de calidad</h3>
{resultado("<b>112.650 ítems · 98.666 pedidos · 13.591.643,70 en ventas netas · 0 duplicados.</b> Es la cifra que cuadra en el reporte SSRS, en el Tabular y en Power BI.")}
<h3>Consulta 10 · Ventas por año</h3>
{resultado("2016: 370 ítems, 312 pedidos, 49.785,92 · 2017: 50.864 ítems, 44.579 pedidos, 6.155.806,98 · 2018: 61.416 ítems, 53.775 pedidos, 7.386.050,80.")}
<h3>Consulta 11 · Por qué valor_pago no se suma directo</h3>
{resultado("Suma directa = 20.308.134,71 (incorrecta, el pago se repite por ítem) · Total pagado contando cada pedido una vez = <b>15.846.280,17</b>.")}

<h2>5. El ETL, paso a paso</h2>
<h3>5.1 Primera parte: Python valida y limpia (etl_python/etl.py)</h3>
<p>El script lee los 9 CSV y, <b>antes de cargar nada</b>, revisa cada celda. Si encuentra un error, bloquea la carga y lo anota en <code>incidencias.csv</code>.</p>
{tabla(["Regla", "Ejemplo"],
 [["Columnas exactas de cada CSV", "Si un CSV trae una columna de más o de menos, se detiene"],
  ["Identificadores válidos", "customer_id, order_id, product_id… deben ser 32 caracteres hexadecimales"],
  ["Valores permitidos", "Estado de Brasil (SP, RJ…), estado del pedido (delivered, canceled…), reseña entre 1 y 5"],
  ["Números", "Enteros sin decimales, montos no negativos y con 2 decimales como máximo, latitud y longitud en rango"],
  ["Fechas", "Formato válido y sin zona horaria"],
  ["Duplicados", "Filas repetidas exactas se eliminan; misma clave con datos distintos = error"],
  ["Integridad entre tablas", "Todo pedido apunta a un cliente que existe; todo ítem, a un pedido, producto y vendedor que existen"],
  ["Sin inventar datos", "No se rellenan importes, fechas ni reseñas faltantes"]], ["32%", "68%"])}
<p><b>Dónde se ve:</b> cada ejecución deja una carpeta en <code>etl_python/salidas/&lt;fecha-hora&gt;/</code> con <code>auditoria.html</code> (ábrelo en el navegador), <code>auditoria.json</code>, <code>incidencias.csv</code> y <code>pipeline.log</code>. Resultado de la última ejecución:</p>
{tabla(["Tabla", "Filas leídas", "Filas cargadas", "Duplicados eliminados", "Rechazadas"],
 [["olist_geolocation_dataset", "1.000.163", "738.332", "261.831", "0"],
  ["Las otras 8 tablas", "igual que el CSV", "igual que el CSV", "0", "0"]], ["34%", "16%", "16%", "20%", "14%"])}
{fig("auditoria_rec.png", "Auditoría del ETL de Python: filas, duplicados y reglas aplicadas.", "m")}

<h3>5.2 Segunda parte: el paquete SSIS (7 tareas)</h3>
<ol class="steps"><li>Abre <code>visual_studio\\ETL_OlistBI\\ETL_OlistBI.sln</code> en Visual Studio Community.</li>
<li>En el Explorador de soluciones: <b>Paquetes SSIS → ETL_OlistBI.dtsx.dtsx</b> (doble clic). Se abre la pestaña <b>Flujo de control</b>.</li></ol>
{fig("demo_ssis_flujo_control.png", "Flujo de control: las 7 tareas y su orden (flechas verdes = se ejecuta si la anterior terminó bien).")}
{tabla(["#", "Tarea", "Tipo", "Qué hace"],
 [["1", "Python - Preparar y cargar OlistDB", "Ejecutar proceso", "Corre <code>etl.py ejecutar</code>: valida los CSV y carga OlistDB.etl_python"],
  ["2", "Limpiar OlistDW", "Ejecutar SQL", "Comprueba que la base es la del proyecto, vacía las 5 tablas y reinicia los contadores IDENTITY"],
  ["3", "Cargar Dim_Tiempo", "Flujo de datos", "Genera un día por fila entre la primera y la última compra"],
  ["4", "Cargar Dim_Cliente", "Flujo de datos", "Copia los clientes limpios"],
  ["5", "Cargar Dim_Producto", "Flujo de datos", "Une productos con la traducción de categorías"],
  ["6", "Cargar Dim_Vendedor", "Flujo de datos", "Copia los vendedores limpios"],
  ["7", "Cargar Fact_Ventas", "Flujo de datos", "Une ítems, pedidos, pagos y reseñas y busca las claves de las 4 dimensiones"]], ["5%", "33%", "16%", "46%"])}
<p><b>¿Por qué "Limpiar" antes de cargar?</b> Para que el ETL se pueda correr las veces que sea y siempre deje el mismo resultado, sin duplicar filas. Su SQL es:</p>
{code("""
-- 1. Seguridad: solo trabaja sobre el OlistDW de este proyecto
IF NOT EXISTS (SELECT 1 FROM dbo.OlistPaqueteInfo WHERE marca = 'OlistReproducible-v1') THROW 51121, N'OlistDW no pertenece a este paquete.', 1;
-- 2. Vacía primero los hechos y luego las dimensiones (por las claves foráneas)
DELETE FROM Fact_Ventas; DELETE FROM Dim_Tiempo; DELETE FROM Dim_Cliente; DELETE FROM Dim_Producto; DELETE FROM Dim_Vendedor;
-- 3. Las claves autonuméricas vuelven a empezar en 1
DBCC CHECKIDENT ('Dim_Tiempo', RESEED, 0);  -- (igual para las otras 4 tablas)
""")}

<h3>5.3 Cómo mostrar las columnas dentro del ETL</h3>
<ol class="steps">
<li>En el Flujo de control, <b>doble clic en "Cargar Fact_Ventas"</b>: se abre la pestaña <b>Flujo de datos</b> con dos cajas, <i>Origen de OLE DB</i> y <i>Destino de OLE DB</i>. Si no se ven, usa el botón de ajustar vista (abajo a la derecha).</li>
<li><b>Doble clic en "Origen de OLE DB"</b>: muestra la conexión (<code>localhost.OlistDW</code>), el modo <i>Comando SQL</i> y la consulta. Pulsa <b>Vista previa…</b> para ver filas reales.</li>
<li>En ese mismo editor, a la izquierda, <b>Columnas</b>: las columnas que salen de la consulta.</li>
<li>Pulsa <b>Cancelar</b> (no Aceptar, para no cambiar nada) y haz <b>doble clic en "Destino de OLE DB"</b>: tabla <code>[dbo].[Fact_Ventas]</code> en modo <i>Carga rápida</i>, con <i>Bloqueo de tabla</i> y <i>Comprobar restricciones</i>.</li>
<li>A la izquierda, <b>Asignaciones</b>: el mapeo de cada columna de entrada a su columna de destino. Cierra con <b>Cancelar</b>.</li></ol>
<div class="grid2">{fig("demo_ssis_flujo_datos.png", "Paso 1: flujo de datos de Cargar Fact_Ventas.")}{fig("demo_ssis_origen_sql.png", "Paso 2: la consulta SQL del origen.")}</div>
<div class="grid2">{fig("demo_ssis_origen_columnas.png", "Paso 3: columnas que salen del origen.")}{fig("demo_ssis_asignaciones.png", "Paso 5: asignaciones. <code>venta_key</code> = &lt;omitir&gt; porque la genera SQL Server.")}</div>

<h3>5.4 El mapeo de columnas, tabla por tabla</h3>
<p>Los datos de origen siempre vienen de <code>OlistDB.etl_python</code>; el destino es <code>OlistDW.dbo</code>. En todas las dimensiones, la clave <code>…_key</code> queda como &lt;omitir&gt; porque es IDENTITY.</p>
{tabla(["Destino (OlistDW)", "Origen (OlistDB.etl_python)", "Transformación"],
 [["<b>Dim_Cliente</b>.customer_id · customer_city · customer_state", "olist_customers_dataset: las mismas 3 columnas", "Copia directa (customer_unique_id y el código postal no se usan)"],
  ["<b>Dim_Vendedor</b>.seller_id · seller_city · seller_state", "olist_sellers_dataset: las mismas 3 columnas", "Copia directa"],
  ["<b>Dim_Producto</b>.product_id", "olist_products_dataset.product_id", "Directa"],
  ["Dim_Producto.categoria / categoria_en", "product_category_name / product_category_name_english", "LEFT JOIN con la tabla de traducción (si no hay traducción, queda vacía)"],
  ["Dim_Producto.peso_g · largo_cm · alto_cm · ancho_cm", "product_weight_g · product_length_cm · product_height_cm · product_width_cm", "Se renombran al español"],
  ["<b>Dim_Tiempo</b>.fecha", "MIN y MAX de olist_orders_dataset.order_purchase_timestamp", "Consulta recursiva que genera todos los días entre ambas fechas (sin huecos)"],
  ["Dim_Tiempo.anio · mes · dia · trimestre · nombre_mes", "Calculadas desde fecha", "YEAR, MONTH, DAY, DATEPART(QUARTER), DATENAME(MONTH)"]], ["34%", "34%", "32%"])}
<h3>Fact_Ventas: de dónde sale cada columna</h3>
{tabla(["Columna destino", "Origen", "Cómo se obtiene"],
 [["tiempo_key", "olist_orders_dataset.order_purchase_timestamp", "Se convierte a fecha y se busca en Dim_Tiempo (JOIN por fecha)"],
  ["cliente_key", "olist_orders_dataset.customer_id", "Se busca en Dim_Cliente (JOIN por customer_id)"],
  ["producto_key", "olist_order_items_dataset.product_id", "Se busca en Dim_Producto"],
  ["vendedor_key", "olist_order_items_dataset.seller_id", "Se busca en Dim_Vendedor"],
  ["order_id · order_item_id", "olist_order_items_dataset", "Directo"],
  ["precio · flete", "price · freight_value", "CAST a decimal(10,2)"],
  ["valor_pago", "olist_order_payments_dataset.payment_value", "SUM por pedido (un pedido puede pagarse en partes); LEFT JOIN"],
  ["review_score", "olist_order_reviews_dataset.review_score", "MIN por pedido (si hay varias reseñas, la peor); LEFT JOIN"]], ["20%", "38%", "42%"])}
{code("""
SELECT dt.tiempo_key, dc.cliente_key, dp.producto_key, dv.vendedor_key,
       oi.order_id, oi.order_item_id,
       CAST(oi.price AS decimal(10,2)) AS precio,
       CAST(oi.freight_value AS decimal(10,2)) AS flete,
       CAST(pay.total_pago AS decimal(10,2)) AS valor_pago,
       rev.review_score
FROM OlistDB.etl_python.olist_order_items_dataset oi
INNER JOIN OlistDB.etl_python.olist_orders_dataset o ON oi.order_id = o.order_id
INNER JOIN Dim_Tiempo   dt ON dt.fecha = CAST(o.order_purchase_timestamp AS DATE)
INNER JOIN Dim_Cliente  dc ON dc.customer_id = o.customer_id
INNER JOIN Dim_Producto dp ON dp.product_id  = oi.product_id
INNER JOIN Dim_Vendedor dv ON dv.seller_id   = oi.seller_id
LEFT JOIN (SELECT order_id, SUM(payment_value) AS total_pago
           FROM OlistDB.etl_python.olist_order_payments_dataset GROUP BY order_id) pay ON pay.order_id = oi.order_id
LEFT JOIN (SELECT order_id, MIN(review_score) AS review_score
           FROM OlistDB.etl_python.olist_order_reviews_dataset GROUP BY order_id) rev ON rev.order_id = oi.order_id;
""")}
<p class="small">¿Por qué INNER JOIN con las dimensiones y LEFT JOIN con pagos y reseñas? Todo ítem debe tener fecha, cliente, producto y vendedor; en cambio, hay pedidos sin reseña (942 ítems) y no queremos perder esas ventas.</p>
<h3>5.5 La misma carga sin Visual Studio</h3>
<p><code>reconstruir.py cargar</code> llama al mismo Python y ejecuta <b>las mismas 5 consultas del paquete</b> en una sola transacción. Sirve si en una PC no abre SSIS; el DW queda idéntico. Para comprobarlo: <code>reconstruir.py verificar</code> → 112.650 ítems, 98.666 pedidos, R$ 13.591.643,70, 0 duplicados.</p>

<h2>6. Modelo Tabular (Analysis Services)</h2>
<ol class="steps">
<li>En Visual Studio abre <code>visual_studio\\OlistTabular\\OlistTabular.sln</code> → doble clic en <b>Model.bim</b>. Con el botón de <i>Vista de diagrama</i> se ven las 5 tablas y sus 4 relaciones (cada dimensión → Fact_Ventas, uno a muchos).</li>
<li>Las medidas están al pie de la tabla Fact_Ventas: <b>Total Pagado</b> y <b>Cantidad Pedidos</b>.</li>
<li>Para mostrar el modelo desplegado: en SSMS, <b>Conectar → Analysis Services</b>, servidor <code>localhost</code>. En <b>Bases de datos</b> aparece <b>OlistTabular</b>; clic derecho → <b>Nueva consulta → DAX</b>.</li></ol>
{tabla(["Medida", "Fórmula DAX", "Valor"],
 [["Total Pagado", "<code>SUMX(VALUES(Fact_Ventas[order_id]), CALCULATE(MAX(Fact_Ventas[valor_pago])))</code>", "R$ 15.846.280,17"],
  ["Cantidad Pedidos", "<code>DISTINCTCOUNT(Fact_Ventas[order_id])</code>", "98.666"]], ["22%", "56%", "22%"])}
{code("""
EVALUATE ROW("Total Pagado", [Total Pagado], "Pedidos", [Cantidad Pedidos], "Ventas netas", SUM(Fact_Ventas[precio]))
""")}
{resultado("Total Pagado = 15.846.280,17 · Pedidos = 98.666 · Ventas netas = 13.591.643,70.")}
<div class="grid2">{fig("tabular_diagrama.png", "Diagrama del modelo Tabular.")}{fig("paso7.png", "Despliegue y consultas DAX.")}</div>

<h2>7. Reporte de Reporting Services</h2>
<ol class="steps">
<li>Abre <code>visual_studio\\OlistReportes\\OlistReportes.slnx</code> → <b>Informes → RPT_VentasPorAnioCategoria.rdl</b>.</li>
<li>Panel <b>Datos de informe</b> (izquierda): <b>Orígenes de datos → DS_OlistDW</b> (conexión a OlistDW con seguridad integrada) y <b>Conjuntos de datos</b>: <code>DQ_VentasAnioCategoria</code> (ventas por año y categoría) y <code>DQ_Anios</code> (lista de años para el filtro).</li>
<li>Abajo, <b>Grupos de filas</b>: <i>Anio</i> → <i>Categoria</i>; por eso hay subtotal por año y total general.</li>
<li>Pestaña <b>Preview</b>: el parámetro <b>Año</b> trae todos los años marcados; elige solo 2018 y pulsa <b>Ver informe</b>.</li></ol>
{code("""
SELECT t.anio AS Anio, ISNULL(p.categoria_en, 'sin_categoria') AS Categoria,
       COUNT(*) AS Items, SUM(f.precio) AS VentasNetas,
       SUM(CAST(f.review_score AS float)) AS ResenaSuma, COUNT(f.review_score) AS ResenaN
FROM dbo.Fact_Ventas f
JOIN dbo.Dim_Tiempo t   ON t.tiempo_key = f.tiempo_key
JOIN dbo.Dim_Producto p ON p.producto_key = f.producto_key
WHERE t.anio IN (@Anio)
GROUP BY t.anio, ISNULL(p.categoria_en, 'sin_categoria')
""")}
<p class="small">La reseña media se calcula como ResenaSuma / ResenaN y no como el promedio de promedios, para que el subtotal por año y el total general sean exactos.</p>
<div class="grid2">{fig("ssrs_diseno.png", "Vista Diseño con los grupos Año → Categoría.")}{fig("ssrs_preview_total.png", "Preview, última página: total general = R$ 13.591.643,70.")}</div>

<h2>8. Power BI: el modelo detrás del dashboard</h2>
<ol class="steps">
<li>Abre <code>powerbi\\Dashboard_Olist_Final.pbip</code>. A la izquierda hay tres vistas: <b>Informe</b> (las 8 páginas), <b>Tabla</b> (los datos) y <b>Modelo</b> (las relaciones).</li>
<li>En <b>Modelo</b> se ve la misma estrella: las 4 dimensiones unidas a Fact_Ventas por sus claves, de uno a muchos. Las tablas <code>Mineria_*</code> no tienen relaciones: las usa solo la página Minería.</li>
<li>En el panel <b>Datos</b>, la tabla <b>_Medidas</b> agrupa las <b>61 medidas DAX</b> en carpetas (Ventas, Pedidos, Satisfacción, etc.). Clic en una medida para ver su fórmula en la barra superior.</li>
<li>Para navegar entre páginas en Power BI Desktop: <b>Ctrl + clic</b> en los botones del menú.</li></ol>
{tabla(["Medida", "Fórmula DAX"],
 [["Ventas Netas", "<code>SUM(Fact_Ventas[precio])</code>"],
  ["Pedidos", "<code>DISTINCTCOUNT(Fact_Ventas[order_id])</code>"],
  ["Ticket Promedio", "<code>DIVIDE([Ventas Netas], [Pedidos])</code>"],
  ["% Satisfacción", "<code>DIVIDE([Pedidos Satisfechos (4-5)], [Pedidos con Reseña])</code>"],
  ["Total Pagado (por pedido)", "<code>SUMX(VALUES(Fact_Ventas[order_id]), CALCULATE(MAX(Fact_Ventas[valor_pago])))</code>"]], ["30%", "70%"])}
{fig("pbi_1_resumen.png", "Página Resumen: R$ 14 mill. (= 13.591.643,70 redondeado), 99 mil pedidos, ticket R$ 138, 77,5 % satisfechos.")}

<h2>9. Minería de datos</h2>
<ol class="steps">
<li>Abre <code>mineria\\Mineria_Olist.ipynb</code> en VS Code (ya está ejecutado; no hace falta volver a correrlo). Sus secciones: 0 conexión, 1 clasificación, 2 segmentación, 3 asociación, 4 guardar resultados, 5 conclusiones.</li>
<li>Lee de <b>OlistDB</b> y escribe 4 tablas en <b>OlistDW</b>, que se ven en SSMS como cualquier otra tabla.</li></ol>
{tabla(["Tabla", "Filas", "Columnas principales"],
 [["Mineria_RiesgoPedido", "95.824", "order_id · dias_entrega · dias_retraso · llego_tarde · review · mala_resena · <b>prob_mala_resena</b> · <b>riesgo</b> (Bajo/Medio/Alto)"],
  ["Mineria_SegmentoCliente", "93.358", "cliente · estado · recencia · frecuencia · monto · <b>segmento</b>"],
  ["Mineria_Reglas", "48", "tipo · antecedente · consecuente · soporte · confianza · lift"],
  ["Mineria_Metricas", "10", "modelo · metrica (Accuracy, Precisión, Recall, F1, ROC-AUC) · valor"]], ["28%", "10%", "62%"])}
<h3>Consulta 12 · Resultados de la minería</h3>
{resultado("Riesgo: Bajo 71.600 pedidos (5,8 % mala reseña real) · Medio 16.939 (19,9 %) · Alto 7.285 (65,7 %). Segmentos: Recientes gasto alto 32.408 · Recientes gasto bajo 31.025 · Inactivos 27.124 · Recurrentes 2.801. Reglas: la más fuerte termina en <i>mala reseña</i> con lift ≈ 5,2.")}

<h2>10. Preguntas técnicas que puede hacer el profesor</h2>
<dl class="qa">
<dt>¿Por qué dos bases de datos?</dt><dd>OlistDB es el área de datos crudos y limpios (staging); OlistDW es el modelo para análisis. Si el DW se daña, se reconstruye desde OlistDB sin tocar los CSV.</dd>
<dt>¿Qué es una clave sustituta y por qué no usar customer_id?</dt><dd>Es un entero autonumérico propio del DW (<code>cliente_key</code>). Es más liviano que un texto de 32 caracteres, hace los JOIN más rápidos y no depende del sistema de origen.</dd>
<dt>¿Cuál es el grano de la tabla de hechos?</dt><dd>Un ítem de pedido. Un pedido con 3 productos genera 3 filas; así no se pierde el detalle de producto y vendedor.</dd>
<dt>¿Qué pasa si ejecuto el ETL dos veces?</dt><dd>Queda igual: la tarea <i>Limpiar OlistDW</i> vacía las tablas y reinicia las claves antes de cargar (carga completa idempotente).</dd>
<dt>¿Por qué se cargan primero las dimensiones?</dt><dd>Porque la tabla de hechos necesita sus claves: el origen de Fact_Ventas hace JOIN con las 4 dimensiones ya cargadas.</dd>
<dt>¿Por qué Dim_Tiempo se genera y no se saca de los pedidos?</dt><dd>Para tener un calendario continuo, sin días faltantes (774 días). Así los gráficos por fecha no tienen huecos aunque algún día no haya ventas.</dd>
<dt>¿Cómo garantizan la calidad de los datos?</dt><dd>Con las reglas de Python (tipos, rangos, claves, duplicados, integridad entre tablas), la auditoría por ejecución y el control final: 112.650 ítems, 98.666 pedidos, R$ 13.591.643,70 y 0 duplicados.</dd>
<dt>¿Por qué 98.666 pedidos y no 99.441?</dt><dd>775 pedidos no tienen ítems (603 "no disponibles" y 164 cancelados, entre otros): sin productos no hay venta que registrar.</dd>
<dt>¿Por qué valor_pago se repite?</dt><dd>Porque es un dato del pedido y la tabla está al nivel de ítem. Por eso las medidas lo cuentan una vez por pedido (Total Pagado = R$ 15,85 mill.).</dd>
<dt>¿Por qué LEFT JOIN con pagos y reseñas?</dt><dd>Para no perder ventas de pedidos sin reseña (942 ítems) o sin pago registrado.</dd>
<dt>¿Qué hace "Carga rápida" en el destino?</dt><dd>Inserta por lotes en vez de fila por fila. Con <i>Bloqueo de tabla</i> es más rápido y con <i>Comprobar restricciones</i> respeta las claves foráneas.</dd>
</dl>

<h2>11. Plan de práctica</h2>
<table><tr><th style="width:6%">✓</th><th>Ejercicio</th><th style="width:16%">Tiempo</th></tr>
<tr><td>☐</td><td>Conectarte en SSMS (con <i>Confiar en el certificado</i>) y abrir las Columnas y Claves de Fact_Ventas</td><td>3 min</td></tr>
<tr><td>☐</td><td>Ejecutar las consultas 1 a 11 y comparar con los resultados esperados</td><td>8 min</td></tr>
<tr><td>☐</td><td>Abrir el paquete SSIS y recorrer los pasos de la sección 5.3 sin pulsar Aceptar</td><td>5 min</td></tr>
<tr><td>☐</td><td>Explicar en voz alta el mapeo de Fact_Ventas (sección 5.4) mirando la pantalla de Asignaciones</td><td>3 min</td></tr>
<tr><td>☐</td><td>Abrir el reporte SSRS, filtrar por 2018 y llegar al total general</td><td>3 min</td></tr>
<tr><td>☐</td><td>En Power BI: vista Modelo, una medida y Ctrl + clic por las 8 páginas</td><td>4 min</td></tr>
<tr><td>☐</td><td>Responder en voz alta 3 preguntas de la sección 10 sin mirar</td><td>3 min</td></tr></table>
"""

# ---------------------------------------------------------------- GUION DE MINERÍA (para leer)
CSS_LEE = """<style>
.paso{break-inside:avoid;margin:18px 0 26px}
.paso h3{margin-top:0}
.accion{font-size:9.5pt;color:var(--mut);margin:2px 0 8px}
.accion b{color:var(--acc)}
.lee{font-size:13pt;line-height:1.65;background:var(--surf);border:1px solid var(--line);border-left:5px solid var(--acc2);border-radius:6px;padding:12px 16px;margin-top:8px}
.lee .et{display:block;font-size:8.5pt;letter-spacing:1.5px;text-transform:uppercase;color:var(--acc2);font-weight:700;margin-bottom:4px}
</style>"""

def paso(n, titulo, accion, img, texto, extra=""):
    figura = fig(img, "") if img else ""
    return f"""<div class="paso"><h3>Paso {n} · {titulo}</h3><p class="accion"><b>Qué haces:</b> {accion}</p>
{figura}{extra}<div class="lee"><span class="et">Lees</span>{texto}</div></div>"""

SSMS12 = tabla(["riesgo", "pedidos", "pct_mala_resena_real"],
               [["Bajo", "71.600", "0,058"], ["Medio", "16.939", "0,199"], ["Alto", "7.285", "0,657"]], ["30%", "30%", "40%"]) + \
         tabla(["segmento", "clientes", "gasto_medio"],
               [["Recientes, gasto alto", "32.408", "251,00"], ["Recientes, gasto bajo", "31.025", "44,42"],
                ["Inactivos (más de 1 año)", "27.124", "109,89"], ["Recurrentes", "2.801", "260,05"]], ["40%", "25%", "35%"]) + \
         '<p class="small">Resultado de la Consulta 12 de <code>consultas_demo.sql</code> en SSMS (las tres últimas consultas del archivo).</p>'

MINERIA = CSS_LEE + f"""
<div class="cover"><div class="kicker">Proyecto BI · Olist · Minería de datos</div>
<h1>Guion para mostrar la minería de datos</h1>
<div class="sub">Paso a paso: qué haces en pantalla y el texto exacto para leer</div>
<div class="meta">Fran Maylle · {FECHA}</div></div>

{box("Antes de empezar", "Deja abiertas tres ventanas: <b>VS Code</b> con <code>mineria/Mineria_Olist.ipynb</code> (ya ejecutado), <b>SSMS</b> con <code>documentacion/consultas_demo.sql</code> conectado a <code>localhost</code>, y <b>Power BI</b> en la página Minería. Si VS Code falla, abre <code>mineria/Mineria_Olist.html</code> en el navegador: se ve igual. Duración: unos 5 minutos.")}

{paso(1, "Presentar la minería", "Muestras el inicio del notebook, con la tabla de las tres técnicas.", "min_01_inicio.png",
 "Profesor, para la minería de datos usamos Python, leyendo directamente la base de datos de SQL Server. Aplicamos tres técnicas: <b>clasificación</b>, para predecir qué pedidos van a terminar con una mala reseña; <b>segmentación</b>, para agrupar a los clientes según cómo compran; y <b>asociación</b>, para ver qué cosas aparecen juntas. Al final, los resultados se guardan en el Data Warehouse y se ven en Power BI.")}

{paso(2, "Librerías y conexión", "Bajas a la sección <b>0. Conexión y librerías</b>.", "min_02_conexion.png",
 "Aquí cargamos las librerías: <b>pandas</b> y <b>pyodbc</b> para leer los datos de SQL Server, <b>scikit-learn</b> para entrenar los modelos, <b>mlxtend</b> para las reglas de asociación y <b>matplotlib</b> para los gráficos. La conexión usa el mismo servidor que configuramos para el ETL; por eso abajo dice “Conectado a localhost”.")}

{paso(3, "Preparar los datos", "Bajas a <b>1.1 Preparar los datos</b>: debajo de la consulta SQL está el resultado.", "min_03_datos.png",
 "Primero preparamos los datos. Con una consulta SQL armamos una fila por pedido, con datos como los días que tardó la entrega, cuántos días se retrasó, el flete, el precio y las cuotas. Tomamos solo los pedidos entregados que tienen reseña: son <b>95.824</b>, y de ellos el <b>12,8 %</b> tuvo una mala reseña, es decir, 1 o 2 estrellas.")}

{paso(4, "El retraso pesa mucho", "Bajas a <b>1.2</b> y señalas las dos barras.", "min_04_puntualidad.png",
 "Antes de entrenar cualquier modelo, ya se ve un patrón muy claro: de los pedidos que llegaron a tiempo, solo el <b>9 %</b> tuvo mala reseña; pero de los que llegaron tarde, el <b>62 %</b>.")}

{paso(5, "Entrenar y medir los modelos", "Bajas a <b>1.3</b> y señalas la fila de Random Forest.", "min_05_metricas.png",
 "Para entrenar, dividimos los pedidos: con el <b>80 %</b> el modelo aprende y con el <b>20 %</b> restante, que nunca vio, comprobamos qué tan bien funciona. Probamos dos modelos, un árbol de decisión y un Random Forest. El Random Forest fue el mejor: acierta el <b>84,6 %</b> de los casos y tiene un ROC-AUC de <b>0,75</b>, que mide qué tan bien separa los pedidos buenos de los malos. El recall está cerca del 50 % porque las malas reseñas son pocas, solo el 12,8 %; por eso balanceamos las clases al entrenar.")}

{paso(6, "Matrices de confusión", "Señalas las dos matrices.", "min_06_matrices.png",
 "Estas son las matrices de confusión de los dos modelos. En cada una se ve cuántos pedidos clasificó bien y en cuántos se equivocó, comparando lo que predijo el modelo con lo que realmente pasó.")}

{paso(7, "Qué variables pesan más", "Bajas a <b>1.4</b>: primero el gráfico de importancia y luego el árbol.", "min_07_importancia_arbol.png",
 "Aquí vemos qué variables pesan más. La más importante es <b>dias_retraso</b>, seguida de los días de entrega y de si el pedido llegó tarde. El árbol de decisión lo resume en una regla fácil de explicar: si el pedido se retrasa <b>más de un día y medio</b>, lo más probable es que termine con una mala reseña.")}

{paso(8, "Riesgo de cada pedido", "Bajas a <b>1.5</b> y señalas la tabla de riesgo.", "min_08_riesgo.png",
 "Con el modelo le damos a cada pedido una probabilidad de mala reseña y lo clasificamos en riesgo bajo, medio o alto. Y funciona: en el grupo de <b>riesgo alto</b>, el <b>66 %</b> de los pedidos realmente terminó con mala reseña, mientras que en riesgo bajo fue solo el <b>6 %</b>. Con esto, Olist podría darle prioridad a los envíos que están en riesgo.")}

{paso(9, "Segmentación: elegir los grupos", "Bajas a <b>2. Segmentación</b> y señalas los dos gráficos.", "min_09_codo.png",
 "La segunda técnica es la segmentación. Para cada cliente calculamos tres valores, lo que se conoce como <b>RFM</b>: hace cuántos días compró por última vez, cuántas veces compró y cuánto gastó. Son <b>93.358</b> clientes y solo el <b>3 %</b> compró más de una vez. Para elegir el número de grupos usamos el método del codo y la silueta, y elegimos <b>cuatro</b>.")}

{paso(10, "Los cuatro segmentos", "Señalas la tabla de perfiles y el gráfico de colores.", "min_10_segmentos.png",
 "Estos son los cuatro grupos que encontró K-means: los <b>recurrentes</b>, que son solo el <b>3 %</b>; los <b>recientes de gasto alto</b>, el <b>34,7 %</b>; los <b>recientes de gasto bajo</b>, el <b>33,2 %</b>; y los <b>inactivos</b>, que no compran hace más de un año, el <b>29,1 %</b>. La conclusión es que casi nadie vuelve a comprar, así que la gran oportunidad está en lograr la segunda compra.")}

{paso(11, "Asociación: qué se compra junto", "Bajas a <b>3. Asociación</b>.", "min_11_canasta.png",
 "La tercera técnica es la asociación, con el algoritmo <b>Apriori</b>. Primero buscamos qué categorías se compran juntas, pero solo el <b>0,75 %</b> de los pedidos tiene productos de más de una categoría, así que casi no hay compra cruzada. En esos pocos casos sí hay patrones: por ejemplo, quien compra <i>home_confort</i>, en el <b>86 %</b> de los casos también lleva <i>bed_bath_table</i>.")}

{paso(12, "Reglas sobre la mala reseña", "Bajas a la segunda tabla de reglas y señalas la fila <i>llegó tarde → mala reseña</i>.", "min_12_reglas.png",
 "Después aplicamos Apriori a las características del pedido. La regla <b>“llegó tarde → mala reseña”</b> tiene una confianza de <b>62,5 %</b> y un lift de <b>4,9</b>: cuando un pedido llega tarde, la mala reseña es casi cinco veces más probable que en un pedido cualquiera. Y si además la entrega pasa de 20 días, el lift sube a más de 5. Esto confirma lo que vimos en la clasificación.")}

{paso(13, "Resultados guardados en SQL Server", "Señalas la sección <b>4</b>; luego cambias a <b>SSMS</b>, seleccionas la Consulta 12 y pulsas <b>F5</b>.", "min_13_guardar.png",
 "Al final, el notebook guarda los resultados en cuatro tablas del Data Warehouse: el riesgo de cada pedido, el segmento de cada cliente, las reglas y las métricas de los modelos. Aquí en SQL Server se ven como cualquier otra tabla: los pedidos por nivel de riesgo y los clientes por segmento.", SSMS12)}

{paso(14, "La minería en Power BI", "Cambias a <b>Power BI</b> y haces <b>Ctrl + clic</b> en el botón Minería.", "pbi_8_mineria.png",
 "Y así lo ve el negocio, dentro del mismo dashboard: el acierto del modelo, los <b>7.285</b> pedidos en riesgo alto, el <b>3 %</b> de clientes recurrentes, los segmentos y las reglas de asociación.")}

{paso(15, "Cierre", "Vuelves al notebook, sección <b>5. Conclusiones</b>.", "min_14_conclusiones.png",
 "En resumen, la minería nos dejó dos conclusiones claras: el <b>retraso en la entrega</b> es lo que más daña la satisfacción del cliente, y <b>casi ningún cliente vuelve a comprar</b>. Por eso recomendamos priorizar los pedidos con riesgo alto y crear campañas para la segunda compra. Eso es todo, profesor.")}

<h2>Si el profesor pregunta</h2>
<dl class="qa">
<dt>¿Dónde entrenaron los modelos?</dt><dd>“En Python, con scikit-learn y mlxtend, en esta misma laptop. El notebook está en el repositorio y se puede volver a ejecutar; siempre da los mismos resultados.”</dd>
<dt>¿Eso prueba que el retraso causa la mala reseña?</dt><dd>“No prueba la causa; muestra que van juntas. Pero el mismo patrón aparece en la clasificación y en las reglas de asociación, así que es una señal muy fuerte.”</dd>
<dt>¿Por qué cuatro grupos?</dt><dd>“Por el método del codo y la silueta, y porque con cuatro grupos se puede explicar fácil al negocio qué hacer con cada uno.”</dd>
<dt>¿Por qué el recall es bajo si el acierto es alto?</dt><dd>“Porque solo el 12,8 % de los pedidos tiene mala reseña. Un modelo podría acertar mucho diciendo siempre ‘buena reseña’; por eso balanceamos las clases y miramos también el ROC-AUC, que es 0,75.”</dd>
<dt>¿Qué es el lift?</dt><dd>“Cuántas veces más probable es el consecuente cuando se cumple el antecedente. Lift 1 significa que no hay relación; 4,9 significa casi cinco veces más.”</dd>
</dl>
"""

for nombre, cuerpo, titulo in [("Guion_Mineria_Olist", MINERIA, "Guion de minería Olist"),
                               ("Guia_Instalacion_Olist", GUIA, "Guía de instalación Olist"),
                               ("Guion_Exposicion_Olist", GUION, "Guion de exposición Olist"),
                               ("Manual_Demostracion_Olist", MANUAL, "Manual de demostración Olist")]:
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
