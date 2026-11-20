param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('Configurar','CrearBases','CargarOriginales','Cargar','Verificar')][string]$Accion,
    [string]$Servidor = 'localhost\SQLEXPRESS'
)
$ErrorActionPreference = 'Stop'
$olistVenv = Join-Path $PSScriptRoot 'etl_python\.venv'
$olistPython = Join-Path $olistVenv 'Scripts\python.exe'
function Invoke-OlistPython {
    & $olistPython @args
    if ($LASTEXITCODE -ne 0) { throw "Python terminó con código $LASTEXITCODE. Revisa el mensaje anterior." }
}
if ($Accion -eq 'Configurar') {
    if (-not (Test-Path -LiteralPath $olistPython)) {
        if (Get-Command py -ErrorAction SilentlyContinue) { & py -3.14 -m venv $olistVenv }
        else { & python -m venv $olistVenv }
        if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear el entorno. Instala Python 3.14 y vuelve a intentar.' }
    }
    Invoke-OlistPython -m pip install -r (Join-Path $PSScriptRoot 'etl_python\requirements.txt')
} elseif (-not (Test-Path -LiteralPath $olistPython)) {
    throw 'Primero ejecuta Olist.ps1 -Accion Configurar.'
}
$olistActions = @{ Configurar='configurar'; CrearBases='crear-bases'; CargarOriginales='cargar-originales'; Cargar='cargar'; Verificar='verificar' }
Invoke-OlistPython (Join-Path $PSScriptRoot 'reconstruir.py') $olistActions[$Accion] --servidor $Servidor
