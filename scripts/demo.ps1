param([int]$Seed = 42)
Set-Location (Split-Path $PSScriptRoot -Parent)
python -m lab demo --seed $Seed
