# -*- coding: utf-8 -*-
"""
AutoHotkey v2 进程管理、配置文件读写、脚本语法检查、运行中软件窗口枚举、开机自启管理
"""

from __future__ import annotations
import ctypes
from ctypes import wintypes
import json
import os
import re
import shutil
import subprocess
import winreg
from pathlib import Path
from typing import List, Tuple, Optional

from models import (
    AppConfig,
    AppProfile,
    create_default_config,
    get_default_script_dir,
    get_resource_dir,
    get_app_root_dir,
)
from ahk_generator import generate_ahk_script


DEFAULT_SCRIPT_DIR = Path(get_default_script_dir())
CONFIG_FILENAME = "keymap_config.json"


def find_autohotkey_exe() -> str:
    """自动查找系统中安装的或安装包随附的 AutoHotkey v2 可执行文件路径"""
    candidates: List[Path] = [
        get_app_root_dir() / "vendor" / "AutoHotkey" / "AutoHotkey64.exe",
        get_resource_dir() / "vendor" / "AutoHotkey" / "AutoHotkey64.exe",
    ]

    # 1. 注册表查找
    for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for subkey in (r"Software\AutoHotkey", r"Software\WOW6432Node\AutoHotkey"):
            try:
                with winreg.OpenKey(root, subkey) as k:
                    install_dir, _ = winreg.QueryValueEx(k, "InstallDir")
                    if install_dir:
                        base = Path(install_dir)
                        candidates.extend([
                            base / "v2" / "AutoHotkey64.exe",
                            base / "v2" / "AutoHotkey32.exe",
                            base / "AutoHotkey64.exe",
                            base / "AutoHotkey.exe",
                        ])
            except OSError:
                pass

    # 2. 常见默认安装路径
    local_app = os.environ.get("LOCALAPPDATA", "")
    prog_files = os.environ.get("ProgramFiles", r"C:\Program Files")
    if local_app:
        candidates.append(Path(local_app) / "Programs" / "AutoHotkey" / "v2" / "AutoHotkey64.exe")
        candidates.append(Path(local_app) / "Programs" / "AutoHotkey" / "AutoHotkey64.exe")
    candidates.append(Path(prog_files) / "AutoHotkey" / "v2" / "AutoHotkey64.exe")
    candidates.append(Path(prog_files) / "AutoHotkey" / "AutoHotkey64.exe")

    for p in candidates:
        if p.is_file():
            return str(p)

    # 3. PATH 环境变量
    for cmd in ("AutoHotkey64", "AutoHotkey"):
        found = shutil.which(cmd)
        if found:
            return found

    return ""


def load_config(script_dir: Path = DEFAULT_SCRIPT_DIR) -> AppConfig:
    """从 D:\\Code\\AutoHotkey\\keymap_config.json 加载配置；不存在则生成默认 Zotero 配置"""
    script_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = script_dir / CONFIG_FILENAME
    detected_ahk = find_autohotkey_exe()

    if cfg_path.is_file():
        try:
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
            cfg = AppConfig.from_dict(data)
            if not cfg.ahk_exe_path or not Path(cfg.ahk_exe_path).is_file():
                cfg.ahk_exe_path = detected_ahk
            return cfg
        except Exception:
            pass

    cfg = create_default_config(ahk_exe_path=detected_ahk)
    save_config_and_scripts(cfg)
    return cfg


def _sanitize_filename(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*]+', "_", name.strip())
    return cleaned or "Profile"


def save_config_and_scripts(cfg: AppConfig) -> Tuple[Path, List[str]]:
    """
    保存 JSON 配置文件，并在 D:\\Code\\AutoHotkey 下生成主脚本 ActiveRemap.ahk
    以及各方案独立脚本（存放在 D:\\Code\\AutoHotkey\\Profiles 下方便单独查看或分享）。
    返回: (active_ahk_path, conflict_warnings)
    """
    script_dir = Path(cfg.script_dir or str(DEFAULT_SCRIPT_DIR))
    script_dir.mkdir(parents=True, exist_ok=True)

    # 保存 JSON 配置
    cfg_path = script_dir / CONFIG_FILENAME
    cfg_path.write_text(
        json.dumps(cfg.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # 生成主合并脚本 (UTF-8 with BOM，确保 AHK v2 中文提示永不乱码)
    script_text, warnings = generate_ahk_script(cfg)
    active_path = script_dir / (cfg.active_script_name or "ActiveRemap.ahk")
    active_path.write_text(script_text, encoding="utf-8-sig")

    # 同步生成各方案独立脚本到 Profiles 子目录
    profiles_dir = script_dir / "Profiles"
    profiles_dir.mkdir(parents=True, exist_ok=True)
    for prof in cfg.profiles:
        p_text, _ = generate_ahk_script(cfg, only_profile=prof)
        p_file = profiles_dir / f"{_sanitize_filename(prof.name)}.ahk"
        p_file.write_text(p_text, encoding="utf-8-sig")

    return active_path, warnings


def export_profile_script(cfg: AppConfig, profile: AppProfile, dest_path: Path) -> List[str]:
    """将指定方案导出为单独的 .ahk 文件"""
    script_text, warnings = generate_ahk_script(cfg, only_profile=profile)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    dest_path.write_text(script_text, encoding="utf-8-sig")
    return warnings


def validate_ahk_script(ahk_exe: str, script_path: Path) -> Tuple[bool, str]:
    """
    使用 AutoHotkey64.exe /ErrorStdOut=UTF-8 /validate 对脚本进行静态语法校验（不实际驻留运行）
    返回: (is_valid, error_message)
    """
    if not ahk_exe or not Path(ahk_exe).is_file():
        return False, "未找到 AutoHotkey64.exe，请先检查 AutoHotkey 安装路径。"
    if not script_path.is_file():
        return False, f"脚本文件不存在: {script_path}"

    try:
        proc = subprocess.run(
            [ahk_exe, "/ErrorStdOut=UTF-8", "/validate", str(script_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=6,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if proc.returncode != 0:
            err = (proc.stderr or proc.stdout or f"语法校验未通过 (退出码 {proc.returncode})").strip()
            return False, err
        return True, ""
    except Exception as e:
        return False, str(e)


def get_running_script_pids(script_path: Path) -> List[int]:
    """查询当前正在运行指定 .ahk 脚本的 AutoHotkey 进程 PID 列表"""
    target_name = script_path.name.lower()
    ps_cmd = (
        "Get-CimInstance Win32_Process -Filter \"Name LIKE 'AutoHotkey%'\" "
        "| Select-Object ProcessId, CommandLine | ConvertTo-Json -Compress"
    )
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        out = res.stdout.strip()
        if not out:
            return []
        data = json.loads(out)
        if isinstance(data, dict):
            data = [data]
        pids = []
        for item in data:
            cmdline = str(item.get("CommandLine") or "").lower()
            pid = item.get("ProcessId")
            if pid and target_name in cmdline and "/validate" not in cmdline:
                pids.append(int(pid))
        return pids
    except Exception:
        return []


def start_or_reload_ahk(ahk_exe: str, script_path: Path) -> Tuple[bool, str]:
    """校验语法后启动或热重载 AutoHotkey 脚本（#SingleInstance Force 自动替换旧实例）"""
    ok, err = validate_ahk_script(ahk_exe, script_path)
    if not ok:
        return False, f"AutoHotkey 脚本语法校验未通过：\n{err}"

    try:
        subprocess.Popen(
            [ahk_exe, str(script_path)],
            cwd=str(script_path.parent),
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        return True, "快捷键映射脚本已启动并生效！"
    except Exception as e:
        return False, f"启动 AutoHotkey 失败：{e}"


def stop_ahk_script(script_path: Path) -> Tuple[bool, int]:
    """停止指定 .ahk 脚本对应的 AutoHotkey 进程。返回 (success, killed_count)"""
    pids = get_running_script_pids(script_path)
    killed = 0
    for pid in pids:
        try:
            subprocess.run(
                ["taskkill", "/PID", str(pid), "/F"],
                capture_output=True,
                timeout=4,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            killed += 1
        except Exception:
            pass
    return True, killed


def list_running_window_apps() -> List[Tuple[str, str]]:
    """
    使用 Win32 API 极速枚举当前所有运行中的用户应用程序（优先带窗口标题，同时覆盖最小化/托盘中的用户程序）。
    返回: [(exe_name, description_or_window_title), ...] 按带窗口优先 + exe_name 排序
    """
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.QueryFullProcessImageNameW.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.LPWSTR,
        ctypes.POINTER(wintypes.DWORD),
    ]
    kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL

    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    excluded = {
        "explorer.exe",
        "applicationframehost.exe",
        "textinputhost.exe",
        "conhost.exe",
        "cmd.exe",
        "powershell.exe",
        "pwsh.exe",
        "autohotkey64.exe",
        "autohotkey32.exe",
        "autohotkeyux.exe",
    }

    window_titles: dict[str, str] = {}

    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def enum_cb(hwnd: int, _lparam: int) -> bool:
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()
        if not title:
            return True

        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not pid.value:
            return True

        hproc = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
        if hproc:
            try:
                path_buf = ctypes.create_unicode_buffer(1024)
                size = wintypes.DWORD(1024)
                if kernel32.QueryFullProcessImageNameW(hproc, 0, path_buf, ctypes.byref(size)):
                    exe_name = os.path.basename(path_buf.value)
                    if exe_name.lower() not in excluded and exe_name not in window_titles:
                        window_titles[exe_name] = title
            finally:
                kernel32.CloseHandle(hproc)
        return True

    user32.EnumWindows(WNDENUMPROC(enum_cb), 0)

    # 同时补充进程快照中的非系统目录用户程序（即使窗口最小化到托盘或处于其他虚拟桌面也能选到）
    TH32CS_SNAPPROCESS = 0x00000002

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.c_size_t),
            ("th32ModuleID", wintypes.DWORD),
            ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD),
            ("pcPriClassBase", wintypes.LONG),
            ("dwFlags", wintypes.DWORD),
            ("szExeFile", wintypes.WCHAR * 260),
        ]

    kernel32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
    kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    kernel32.Process32FirstW.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
    kernel32.Process32FirstW.restype = wintypes.BOOL
    kernel32.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
    kernel32.Process32NextW.restype = wintypes.BOOL

    user_procs: dict[str, str] = {}
    win_dir = os.environ.get("WINDIR", r"C:\Windows").lower()
    snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    if snap and snap != wintypes.HANDLE(-1).value:
        try:
            pe = PROCESSENTRY32W()
            pe.dwSize = ctypes.sizeof(PROCESSENTRY32W)
            has_item = kernel32.Process32FirstW(snap, ctypes.byref(pe))
            while has_item:
                exe_name = pe.szExeFile
                if exe_name and exe_name.lower() not in excluded and exe_name not in window_titles and exe_name not in user_procs:
                    hproc = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pe.th32ProcessID)
                    if hproc:
                        try:
                            path_buf = ctypes.create_unicode_buffer(1024)
                            size = wintypes.DWORD(1024)
                            if kernel32.QueryFullProcessImageNameW(hproc, 0, path_buf, ctypes.byref(size)):
                                full_path = path_buf.value
                                low_path = full_path.lower()
                                if not low_path.startswith(win_dir) and "windowsapps\\microsoft." not in low_path:
                                    user_procs[exe_name] = full_path
                        finally:
                            kernel32.CloseHandle(hproc)
                has_item = kernel32.Process32NextW(snap, ctypes.byref(pe))
        finally:
            kernel32.CloseHandle(snap)

    results: List[Tuple[str, str]] = []
    for exe, title in sorted(window_titles.items(), key=lambda x: x[0].lower()):
        results.append((exe, title))
    for exe, path in sorted(user_procs.items(), key=lambda x: x[0].lower()):
        results.append((exe, f"后台/运行中 ({path})"))
    return results


def get_startup_shortcut_path() -> Path:
    appdata = os.environ.get("APPDATA", "")
    return Path(appdata) / r"Microsoft\Windows\Start Menu\Programs\Startup\AhkKeyMapper_ActiveRemap.lnk"


def is_autostart_enabled() -> bool:
    return get_startup_shortcut_path().is_file()


def set_autostart_enabled(enabled: bool, ahk_exe: str, script_path: Path) -> Tuple[bool, str]:
    """设置或取消映射脚本开机自动启动（直接向系统启动目录写入/删除快捷方式）"""
    lnk = get_startup_shortcut_path()
    if not enabled:
        try:
            if lnk.exists():
                lnk.unlink()
            return True, "已取消开机自动启动。"
        except Exception as e:
            return False, f"取消开机自启失败：{e}"

    if not ahk_exe or not Path(ahk_exe).is_file():
        return False, "未找到 AutoHotkey64.exe，无法创建开机自启快捷方式。"

    ps_script = (
        f'$ws = New-Object -ComObject WScript.Shell; '
        f'$s = $ws.CreateShortcut("{lnk}"); '
        f'$s.TargetPath = "{ahk_exe}"; '
        f'$s.Arguments = \'"{script_path}"\'; '
        f'$s.WorkingDirectory = "{script_path.parent}"; '
        f'$s.Description = "AutoHotkey 快捷键映射脚本开机自启"; '
        f'$s.Save()'
    )
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=6,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if res.returncode == 0 and lnk.is_file():
            return True, "已开启开机自动运行映射脚本！"
        return False, f"创建快捷方式失败：{res.stderr}"
    except Exception as e:
        return False, str(e)
