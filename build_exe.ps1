#Requires -Version 5.1
$ErrorActionPreference = "Stop"

Set-Location -Path $PSScriptRoot
Write-Host "=== [1/3] 正在清理历史构建目录 ===" -ForegroundColor Cyan
if (Test-Path ".\build") { Remove-Item ".\build" -Recurse -Force }
if (Test-Path ".\dist\快捷键映射中心") { Remove-Item ".\dist\快捷键映射中心" -Recurse -Force }

$pyExe = if (Test-Path ".\.venv\Scripts\python.exe") { ".\.venv\Scripts\python.exe" } else { "python" }

Write-Host "=== [2/3] 正在通过 PyInstaller 构建独立可执行程序 ===" -ForegroundColor Cyan
& $pyExe -m PyInstaller `
    --noconfirm `
    --clean `
    --onedir `
    --windowed `
    --name "快捷键映射中心" `
    --icon "app.ico" `
    --add-data "web_ui.html;." `
    --add-data "app.ico;." `
    --exclude-module "PySide6.QtPdf" `
    --exclude-module "PySide6.QtPdfWidgets" `
    --exclude-module "PySide6.QtQuick" `
    --exclude-module "PySide6.QtQml" `
    --exclude-module "PySide6.Qt3DCore" `
    --exclude-module "PySide6.QtMultimedia" `
    --exclude-module "tkinter" `
    "main.py"

if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller 构建失败，退出码: $LASTEXITCODE"
}

$distAppDir = Join-Path $PSScriptRoot "dist\快捷键映射中心"

Write-Host "=== [3/3] 正在附带许可证文档与独立 AutoHotkey v2 解释器 ===" -ForegroundColor Cyan
foreach ($doc in @("LICENSE", "README.md", "THIRD_PARTY_NOTICES.md")) {
    if (Test-Path $doc) {
        Copy-Item $doc -Destination $distAppDir -Force
    }
}

# 查找本机 AutoHotkey64.exe 与其 GPLv2 许可文件一并随附，实现目标电脑零依赖安装运行
$ahkCandidates = @(
    "$env:LOCALAPPDATA\Programs\AutoHotkey\v2\AutoHotkey64.exe",
    "C:\Program Files\AutoHotkey\v2\AutoHotkey64.exe"
)
$ahkExe = $ahkCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if ($ahkExe) {
    $vendorDir = Join-Path $distAppDir "vendor\AutoHotkey"
    New-Item -ItemType Directory -Force -Path $vendorDir | Out-Null
    Copy-Item $ahkExe -Destination (Join-Path $vendorDir "AutoHotkey64.exe") -Force
    $ahkRoot = Split-Path (Split-Path $ahkExe -Parent) -Parent
    $ahkLic = Join-Path $ahkRoot "license.txt"
    if (Test-Path $ahkLic) {
        Copy-Item $ahkLic -Destination (Join-Path $vendorDir "license.txt") -Force
    }
    Write-Host "已附带独立 AutoHotkey v2 引擎: $ahkExe" -ForegroundColor Green
}

Write-Host "可执行程序构建完成: $distAppDir\快捷键映射中心.exe" -ForegroundColor Green
