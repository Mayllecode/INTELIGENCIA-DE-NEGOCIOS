param([string]$Servidor = 'localhost', [string]$Base = 'OlistTabular')
$ErrorActionPreference = 'Stop'
$ssms = 'C:\Program Files\Microsoft SQL Server\170\Setup Bootstrap\SQL2025\x64'
[void][Reflection.Assembly]::LoadFrom("$ssms\Microsoft.AnalysisServices.Core.dll")
[void][Reflection.Assembly]::LoadFrom("$ssms\Microsoft.AnalysisServices.Tabular.Json.dll"); [void][Reflection.Assembly]::LoadFrom("$ssms\Microsoft.AnalysisServices.Tabular.dll")
$asdb = 'C:\Users\USUARIO\Desktop\PROYECTO HERRERA\Olist_Equipo\Olist_Equipo\visual_studio\OlistTabular\OlistTabular\bin\Model.asdatabase'
$db = Get-Content $asdb -Raw -Encoding UTF8 | ConvertFrom-Json
$db.name = $Base
if ($db.PSObject.Properties['id']) { $db.id = $Base }
$tmsl = @{ createOrReplace = @{ object = @{ database = $Base }; database = $db } } | ConvertTo-Json -Depth 100 -Compress

$srv = New-Object Microsoft.AnalysisServices.Tabular.Server
$srv.Connect("Data Source=$Servidor")
"Conectado a $Servidor (version $($srv.Version), modo $($srv.ServerMode))"
$r = $srv.Execute($tmsl)
$err = $r | ForEach-Object { $_.Messages } | Where-Object { $_ -is [Microsoft.AnalysisServices.XmlaError] }
if ($err) { $err | ForEach-Object { "ERROR despliegue: $($_.Description)" }; exit 1 }
"Metadatos desplegados: base $Base"

$refresh = @{ refresh = @{ type = 'full'; objects = @(@{ database = $Base }) } } | ConvertTo-Json -Depth 10 -Compress
$t = Get-Date
$r = $srv.Execute($refresh)
$err = $r | ForEach-Object { $_.Messages } | Where-Object { $_ -is [Microsoft.AnalysisServices.XmlaError] }
if ($err) { $err | ForEach-Object { "ERROR procesamiento: $($_.Description)" }; exit 1 }
"Procesamiento completo en $([int]((Get-Date)-$t).TotalSeconds) s"

$srv.Refresh()
$d = $srv.Databases.FindByName($Base)
foreach ($tb in $d.Model.Tables) { "{0,-14} {1}" -f $tb.Name, ($tb.Partitions | ForEach-Object { $_.State }) -join ',' }
$srv.Disconnect()


