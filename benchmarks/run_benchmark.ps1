# High-Scale Performance Load Test Benchmark Runner (Locust)
param (
    [int]$Users = 100,
    [int]$SpawnRate = 25,
    [string]$RunTime = "30s",
    [string]$Host = "http://localhost:8000"
)

Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "🚀 Running High-Scale Load Benchmark with Locust..." -ForegroundColor Yellow
Write-Host "Target Host : $Host"
Write-Host "Users       : $Users"
Write-Host "Spawn Rate  : $SpawnRate users/sec"
Write-Host "Run Time    : $RunTime"
Write-Host "=================================================================" -ForegroundColor Cyan

Set-Location (Join-Path $PSScriptRoot "..\backend")
uv run locust -f ..\benchmarks\locustfile.py --headless -u $Users -r $SpawnRate --run-time $RunTime --host $Host --html ..\benchmarks\report.html --csv ..\benchmarks\benchmark_results

Write-Host "=================================================================" -ForegroundColor Green
Write-Host "✅ Benchmark Complete! View full report at: benchmarks/report.html" -ForegroundColor Green
Write-Host "=================================================================" -ForegroundColor Green
