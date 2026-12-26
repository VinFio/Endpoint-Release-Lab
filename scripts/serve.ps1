param([int]$Port = 8765)
Set-Location (Split-Path $PSScriptRoot -Parent)
python -m lab serve --port $Port
