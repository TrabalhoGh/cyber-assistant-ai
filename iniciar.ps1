param([switch]$Postgres)

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (!(Test-Path -LiteralPath $python)) {
    py -m venv .venv
    if ($LASTEXITCODE) { throw 'Falha ao criar o ambiente Python.' }
    & $python -m pip install -r requirements.txt
    if ($LASTEXITCODE) { throw 'Falha ao instalar as dependencias.' }
}
if ($Postgres) {
    if (!(Test-Path .env)) { Copy-Item .env.example .env }
    docker compose up -d --wait db
    if ($LASTEXITCODE) { throw 'Falha ao iniciar PostgreSQL. Verifique o Docker Desktop.' }
} else {
    $env:DATABASE_URL = 'sqlite:///./cyber-assistant.sqlite'
}
& $python -m alembic upgrade head
if ($LASTEXITCODE) { throw 'Falha ao atualizar o banco de dados.' }
Write-Host 'Painel: http://127.0.0.1:8000/dashboard'
& $python -m uvicorn app.main:app --host 127.0.0.1
exit $LASTEXITCODE
