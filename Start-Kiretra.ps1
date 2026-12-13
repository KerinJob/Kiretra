param([switch]$Setup)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Push-Location $PSScriptRoot
try {
    $py = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if ($Setup) {
        if (!(Test-Path $py)) { py -3.11 -m venv .venv }
        & $py -m pip install -r backend/requirements.txt
        npm.cmd --prefix frontend ci
        npm.cmd --prefix frontend run build
        & $py backend/vision_check.py --preparar-ejemplo
    }
    if (!(Test-Path 'frontend/dist/index.html')) { throw 'Ejecuta primero con -Setup' }
    Set-Location backend
    & $py local_db.py start
    & $py -m alembic upgrade head
    & $py -m uvicorn main:app --host 127.0.0.1 --port 8000
} finally {
    Pop-Location
}
