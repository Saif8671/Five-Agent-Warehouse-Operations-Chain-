# Warehouse Fulfilment Chain — Windows PowerShell Run & Test Script
param(
    [ValidateSet("test", "run", "serve", "ui")]
    [string]$Action = "test"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

switch ($Action) {
    "test" {
        python -m pytest
    }
    "run" {
        $env:LOG_LEVEL = "WARNING"
        python -m orchestration.run --all
    }
    "serve" {
        uvicorn orchestration.api:app --port 8100
    }
    "ui" {
        python -m ui.server
    }
}
