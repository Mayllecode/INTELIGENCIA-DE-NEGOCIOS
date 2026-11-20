param([ValidateSet('Validar', 'Cargar')][string]$Modo = 'Cargar')
$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$script = Join-Path $PSScriptRoot 'etl.py'
$config = Join-Path $PSScriptRoot 'config.json'
$action = if ($Modo -eq 'Validar') { 'validar' } else { 'ejecutar' }
& $python $script $action --config $config
if ($LASTEXITCODE -ne 0) { throw "El ETL terminó con código $LASTEXITCODE. Revisa salidas y los mensajes de SSIS." }
Write-Output 'Paso Python finalizado. Para reconstruir el DW, ejecuta el paquete integrado desde Visual Studio.'
