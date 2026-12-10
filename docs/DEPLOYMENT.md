# 源码部署、构建与安装包打包教程

本文档说明如何在 Windows 10 / 11 x64 环境下从源码运行 **AhkKeyMapper | 快捷键映射中心**，以及如何通过 `PyInstaller` 和 `Inno Setup 6` 构建独立可执行程序（`快捷键映射中心.exe`）与单文件安装向导（`AhkKeyMapper-Setup-1.0.0-x64.exe`）。

---

## 1. 环境准备

- **操作系统**：Windows 10 / 11 x64
- **Python**：建议 Python 3.11 ～ 3.14
- **AutoHotkey v2**：建议安装 AutoHotkey v2.0+（用于运行与语法校验 `.ahk` 脚本；打包脚本也会自动将本机 `AutoHotkey64.exe` 随附至 `vendor/AutoHotkey/`，使最终安装包在未装 AutoHotkey 的电脑上也能开箱即用）
- **Inno Setup 6**（仅构建 `Setup.exe` 安装包时需要）：可通过 `winget install JRSoftware.InnoSetup` 安装

---

## 2. 从源码直接运行

在 PowerShell 中执行：

```powershell
git clone https://github.com/Kerwin0126/AhkKeyMapper.git
cd AhkKeyMapper
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

---

## 3. 打包独立可执行程序 (`快捷键映射中心.exe`)

运行项目根目录下的 `build_exe.ps1`：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\build_exe.ps1
```

构建完成后，输出目录位于 `dist\AhkKeyMapper\`：
- `快捷键映射中心.exe`：图形界面主程序（无控制台黑框）
- `_internal\`：Python、PySide6 / Qt WebEngine 运行库与前端静态资源
- `vendor\AutoHotkey\AutoHotkey64.exe`：随附的独立 AutoHotkey v2 解释器及 GPLv2 许可证说明

> [!IMPORTANT]
> 若直接分发解压版（绿色版），须完整保留 `快捷键映射中心.exe`、`_internal` 及 `vendor` 整个目录，不能单独只拷贝 `.exe` 启动文件。

---

## 4. 构建 Windows 安装向导 (`AhkKeyMapper-Setup-1.0.0-x64.exe`)

在已执行完 `build_exe.ps1`（或直接运行一键脚本）后执行：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\build_installer.ps1
```

构建完成后，单文件安装包将输出至：

```text
dist\installer\AhkKeyMapper-Setup-1.0.0-x64.exe
```

安装向导支持：
- 自定义安装目录
- 可选创建**桌面快捷方式**与**开始菜单快捷方式**
- 完整卸载清理（`unins000.exe`）
