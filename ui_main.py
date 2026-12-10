# -*- coding: utf-8 -*-
"""
现代化桌面主窗口 (PySide6 + QWebEngineView + QWebChannel)
提供全中文卡片式交互界面，底层无缝桥接 AutoHotkey v2 脚本生成与进程控制
"""

from __future__ import annotations
import json
import os
from pathlib import Path

from PySide6.QtCore import Qt, QObject, Slot, QUrl
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QLinearGradient, QFont
from PySide6.QtWidgets import QApplication, QMainWindow, QFileDialog
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebChannel import QWebChannel

from models import (
    AppConfig,
    ZOTERO_PRESETS,
    COMMON_ACTION_PRESETS,
    MOUSE_KEYS,
    NUMPAD_KEYS,
    SPECIAL_KEYS,
    FUNCTION_KEYS,
    ALPHANUM_KEYS,
    ALL_KEY_LABELS,
    KEYCAP_TEXT,
    get_resource_dir,
)
from ahk_generator import generate_ahk_script
from ahk_runner import (
    load_config,
    save_config_and_scripts,
    export_profile_script,
    get_running_script_pids,
    start_or_reload_ahk,
    stop_ahk_script,
    list_running_window_apps,
    is_autostart_enabled,
    set_autostart_enabled,
)


def create_app_icon() -> QIcon:
    """绘制高分辨率现代渐变圆角应用图标"""
    pix = QPixmap(128, 128)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    grad = QLinearGradient(0, 0, 128, 128)
    grad.setColorAt(0.0, QColor("#4F46E5"))
    grad.setColorAt(1.0, QColor("#7C3AED"))
    p.setBrush(grad)
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(8, 8, 112, 112, 28, 28)

    p.setPen(QColor("#FFFFFF"))
    font = QFont("Microsoft YaHei UI", 52, QFont.Weight.Bold)
    p.setFont(font)
    p.drawText(pix.rect(), Qt.AlignmentFlag.AlignCenter, "键")
    p.end()
    return QIcon(pix)


class BackendBridge(QObject):
    """供前端现代界面通过 QWebChannel 调用的 Python 后端桥接对象"""

    def __init__(self, window: "MainWindow"):
        super().__init__(window)
        self.win = window
        self.config: AppConfig = load_config()

    def _active_script_path(self) -> Path:
        return Path(self.config.script_dir) / (self.config.active_script_name or "ActiveRemap.ahk")

    @Slot(result=str)
    def getInitialPayload(self) -> str:
        script_text, _ = generate_ahk_script(self.config)
        pids = get_running_script_pids(self._active_script_path())
        key_groups = [
            {"title": "鼠标动作与滚轮", "items": list(MOUSE_KEYS.items())},
            {"title": "小键盘按键", "items": list(NUMPAD_KEYS.items())},
            {"title": "常用功能与符号键", "items": list(SPECIAL_KEYS.items())},
            {"title": "F1 ~ F24 功能键", "items": list(FUNCTION_KEYS.items())},
            {"title": "数字与字母键", "items": list(ALPHANUM_KEYS.items())},
        ]
        payload = {
            "config": self.config.to_dict(),
            "running": len(pids) > 0,
            "autostart": is_autostart_enabled(),
            "zotero_presets": ZOTERO_PRESETS,
            "common_presets": COMMON_ACTION_PRESETS,
            "key_groups": key_groups,
            "labels": ALL_KEY_LABELS,
            "keycaps": KEYCAP_TEXT,
            "script_preview": script_text,
        }
        return json.dumps(payload, ensure_ascii=False)

    @Slot(result=str)
    def getRunningStatus(self) -> str:
        pids = get_running_script_pids(self._active_script_path())
        return json.dumps(
            {
                "running": len(pids) > 0,
                "autostart": is_autostart_enabled(),
            },
            ensure_ascii=False,
        )

    @Slot(str, result=str)
    def saveConfigJson(self, cfg_json: str) -> str:
        data = json.loads(cfg_json)
        self.config = AppConfig.from_dict(data)
        if not self.config.ahk_exe_path:
            self.config = load_config()
        save_config_and_scripts(self.config)
        script_text, warnings = generate_ahk_script(self.config)
        return json.dumps(
            {"ok": True, "script_preview": script_text, "warnings": warnings},
            ensure_ascii=False,
        )

    @Slot(str, result=str)
    def saveAndApply(self, cfg_json: str) -> str:
        data = json.loads(cfg_json)
        prev_ahk = self.config.ahk_exe_path
        self.config = AppConfig.from_dict(data)
        if not self.config.ahk_exe_path:
            self.config.ahk_exe_path = prev_ahk
        script_path, warnings = save_config_and_scripts(self.config)
        script_text, _ = generate_ahk_script(self.config)
        ok, msg = start_or_reload_ahk(self.config.ahk_exe_path, script_path)
        return json.dumps(
            {
                "ok": ok,
                "message": msg,
                "warnings": warnings,
                "script_preview": script_text,
            },
            ensure_ascii=False,
        )

    @Slot(result=str)
    def stopMapping(self) -> str:
        _, killed = stop_ahk_script(self._active_script_path())
        msg = "已停止后台快捷键映射" if killed > 0 else "当前没有正在运行的映射进程"
        return json.dumps({"ok": True, "message": msg}, ensure_ascii=False)

    @Slot(bool, result=str)
    def setAutostart(self, enabled: bool) -> str:
        script_path, _ = save_config_and_scripts(self.config)
        ok, msg = set_autostart_enabled(enabled, self.config.ahk_exe_path, script_path)
        return json.dumps({"ok": ok, "message": msg}, ensure_ascii=False)

    @Slot()
    def openScriptDir(self) -> None:
        folder = Path(self.config.script_dir)
        folder.mkdir(parents=True, exist_ok=True)
        os.startfile(str(folder))

    @Slot(str)
    def copyToClipboard(self, text: str) -> None:
        cb = QApplication.clipboard()
        if cb is not None:
            cb.setText(text)

    @Slot(result=str)
    def listRunningApps(self) -> str:
        apps = list_running_window_apps()
        return json.dumps(apps, ensure_ascii=False)

    @Slot(result=str)
    def browseExeFile(self) -> str:
        path, _ = QFileDialog.getOpenFileName(
            self.win,
            "选择目标软件程序",
            r"C:\Program Files",
            "应用程序 (*.exe)",
        )
        return os.path.basename(path) if path else ""

    @Slot(str, result=str)
    def getScriptPreview(self, cfg_json: str) -> str:
        cfg = AppConfig.from_dict(json.loads(cfg_json))
        code, _ = generate_ahk_script(cfg)
        return code

    @Slot(int, result=str)
    def exportProfile(self, profile_idx: int) -> str:
        if not (0 <= profile_idx < len(self.config.profiles)):
            return json.dumps({"ok": False, "message": "未选择有效方案"}, ensure_ascii=False)
        prof = self.config.profiles[profile_idx]
        default_path = str(Path(self.config.script_dir) / f"{prof.name}.ahk")
        path, _ = QFileDialog.getSaveFileName(
            self.win,
            "导出独立映射脚本",
            default_path,
            "AutoHotkey 脚本 (*.ahk)",
        )
        if not path:
            return json.dumps({"ok": False, "message": ""}, ensure_ascii=False)
        export_profile_script(self.config, prof, Path(path))
        return json.dumps({"ok": True, "message": f"已导出至 {path}"}, ensure_ascii=False)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("快捷键映射中心")
        self.setWindowIcon(create_app_icon())
        self.resize(1160, 780)
        self.setMinimumSize(920, 620)

        self.view = QWebEngineView(self)
        self.view.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.view.page().setBackgroundColor(QColor("#F3F5F9"))

        self.channel = QWebChannel(self.view.page())
        self.bridge = BackendBridge(self)
        self.channel.registerObject("backend", self.bridge)
        self.view.page().setWebChannel(self.channel)

        html_path = get_resource_dir() / "web_ui.html"
        self.view.load(QUrl.fromLocalFile(str(html_path)))
        self.setCentralWidget(self.view)
