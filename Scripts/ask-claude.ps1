<#
  Starts Claude Code in this Unreal project with a request from a prompt file.

  Usage (from any PowerShell window):
    & C:\Workspaces\shooter\Scripts\ask-claude.ps1                       # runs prompts\basic-shooter.md
    & C:\Workspaces\shooter\Scripts\ask-claude.ps1 my-other-request      # runs prompts\my-other-request.md

  Keep the Unreal editor open first: Claude reaches it through the unreal-mcp server.
  Claude starts in its normal mode, so it asks before making changes. Answer it in this window.
#>
param(
    [string]$PromptName = "basic-shooter"
)

$ErrorActionPreference = "Stop"
$projectDir = Split-Path -Parent $PSScriptRoot
$promptFile = Join-Path $PSScriptRoot "prompts\$PromptName.md"

if (-not (Test-Path $promptFile)) {
    Write-Host "No prompt file found at $promptFile" -ForegroundColor Red
    Write-Host "Available prompts:"
    Get-ChildItem (Join-Path $PSScriptRoot "prompts") -Filter *.md | ForEach-Object { "  " + $_.BaseName }
    exit 1
}

if (-not (Get-Process -Name "UnrealEditor*" -ErrorAction SilentlyContinue)) {
    Write-Host "The Unreal editor isn't running. Open the shooter project first, then run this again." -ForegroundColor Yellow
    exit 1
}

$prompt = Get-Content -Raw $promptFile
Set-Location $projectDir
Write-Host "Starting Claude in $projectDir with prompt '$PromptName'..." -ForegroundColor Cyan
claude --permission-mode default $prompt
