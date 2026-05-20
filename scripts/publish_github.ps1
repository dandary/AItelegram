# Публикация на GitHub (после: gh auth login)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

$desc = "Telegram AI-ассистент для Центр Красок #1: RAG + Cerebras, без команд"
gh repo create AItelegram --public --description $desc --source=. --remote=origin --push

Write-Host "Готово:" (gh repo view --web 2>$null; gh repo view --json url -q .url)
