# Finish setup after Windows reboot (WSL + Docker Desktop)
$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot
Set-Location $ProjectRoot

$env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
$env:PYTHONIOENCODING = "utf-8"

Write-Host "Starting Docker Desktop..."
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe" -ErrorAction SilentlyContinue
& "C:\Program Files\Docker\Docker\resources\bin\docker.exe" desktop start 2>$null

$docker = "C:\Program Files\Docker\Docker\resources\bin\docker.exe"
for ($i = 1; $i -le 60; $i++) {
    $status = (& $docker desktop status 2>&1 | Out-String)
    if ($status -match "Status\s+running") {
        Write-Host "Docker engine is ready."
        break
    }
    if ($i -eq 60) {
        Write-Error "Docker Desktop is stuck starting. Open Docker Desktop, wait for 'Engine running', or use Troubleshoot > Reset to factory defaults."
        exit 1
    }
    Write-Host "Waiting for Docker engine ($i/60)... status: starting"
    Start-Sleep -Seconds 10
}

Write-Host "Starting FalkorDB and Qdrant..."
& $docker compose up -d

.\venv\Scripts\Activate.ps1
Write-Host "Ingesting sample documents..."
python main.py ingest source_documents/

Write-Host "Setup complete. Try: python main.py stats"
