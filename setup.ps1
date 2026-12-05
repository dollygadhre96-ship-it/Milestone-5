$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $project '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) {
    py -3 -m venv (Join-Path $project '.venv')
}
& $python -m pip install -r (Join-Path $project 'requirements.txt')
if (-not (Test-Path (Join-Path $project '.env'))) {
    Copy-Item (Join-Path $project '.env.example') (Join-Path $project '.env')
}
Write-Host 'Setup complete. Add OPENAI_API_KEY to .env only if enabling a future LLM connector; the current classifier does not call it.'
Write-Host 'Start the app with: .\.venv\Scripts\python.exe server.py'
