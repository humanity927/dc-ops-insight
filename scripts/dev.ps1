$ErrorActionPreference = "Stop"

$python = "D:\A\python.exe"
$npm = "npm.cmd"
$root = Resolve-Path (Join-Path $PSScriptRoot "..")
$frontend = Join-Path $root "frontend"

Start-Process -WindowStyle Hidden -FilePath $python -ArgumentList "-m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000" -WorkingDirectory $root
Start-Sleep -Seconds 2
Start-Process -WindowStyle Hidden -FilePath $npm -ArgumentList "run dev -- --host 127.0.0.1 --port 5173" -WorkingDirectory $frontend
Start-Sleep -Seconds 4
Start-Process "http://127.0.0.1:5173"
