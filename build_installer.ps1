#Requires -Version 5.1
$ErrorActionPreference = "Stop"

Set-Location -Path $PSScriptRoot

if (-not (Test-Path ".\dist\快捷键映射中心\快捷键映射中心.exe")) {
    Write-Host "未检测到已打包的 exe，先自动执行 build_exe.ps1..." -ForegroundColor Yellow
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\build_exe.ps1"
}

$isccCandidates = @(
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
    "C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
    "C:\Program Files\Inno Setup 6\ISCC.exe"
)
$iscc = $isccCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $iscc) {
    $cmd = Get-Command ISCC -ErrorAction SilentlyContinue
    if ($cmd) { $iscc = $cmd.Source }
}
if (-not $iscc) {
    throw "未找到 Inno Setup 6 编译器 (ISCC.exe)，请先执行 winget install JRSoftware.InnoSetup"
}

Write-Host "=== 正在使用 Inno Setup 编译简体中文安装包 ===" -ForegroundColor Cyan
& $iscc ".\installer.iss"
if ($LASTEXITCODE -ne 0) {
    throw "Inno Setup 编译失败，退出码: $LASTEXITCODE"
}

$outSetup = Get-ChildItem ".\dist\installer\AhkKeyMapper-Setup-*.exe" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
Write-Host "安装包构建成功: $($outSetup.FullName) ($([math]::Round($outSetup.Length / 1MB, 2)) MB)" -ForegroundColor Green
