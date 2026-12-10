# -*- coding: utf-8 -*-
"""
数据模型、纯中文按键名称表与默认预设（含 Zotero 阅读器全套标注预设）
"""

from __future__ import annotations
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import List, Dict, Any
import os
import sys
import uuid


def get_resource_dir() -> Path:
    """获取静态资源目录（兼容 PyInstaller 打包后的 _internal 目录与源码运行）"""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(getattr(sys, "_MEIPASS"))
    return Path(__file__).resolve().parent


def get_app_root_dir() -> Path:
    """获取应用程序根目录"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def get_default_script_dir() -> str:
    """若本机存在 D:\\Code 目录则默认使用 D:\\Code\\AutoHotkey；否则使用用户应用数据目录或本地可写目录"""
    preferred = Path(r"D:\Code\AutoHotkey")
    if preferred.exists() or Path(r"D:\Code").exists():
        return str(preferred)
    app_root = get_app_root_dir()
    if not getattr(sys, "frozen", False) and os.access(str(app_root), os.W_OK):
        return str(app_root / "scripts")
    local_app = os.environ.get("LOCALAPPDATA", "")
    if local_app:
        return str(Path(local_app) / "AhkKeyMapper" / "scripts")
    return str(app_root / "scripts")


# Zotero PDF 阅读器标注工具预设列表（纯中文展示）
ZOTERO_PRESETS: List[Dict[str, Any]] = [
    {
        "label": "Zotero · 高亮标注",
        "short": "高亮标注",
        "color": "#F59E0B",
        "target_mods": ["Alt"],
        "target_key": "1",
        "comment": "Zotero 高亮标注",
    },
    {
        "label": "Zotero · 下划线标注",
        "short": "下划线",
        "color": "#10B981",
        "target_mods": ["Alt"],
        "target_key": "2",
        "comment": "Zotero 下划线标注",
    },
    {
        "label": "Zotero · 便签注释",
        "short": "便签注释",
        "color": "#F97316",
        "target_mods": ["Alt"],
        "target_key": "3",
        "comment": "Zotero 便签注释",
    },
    {
        "label": "Zotero · 添加文字",
        "short": "添加文字",
        "color": "#3B82F6",
        "target_mods": ["Alt"],
        "target_key": "4",
        "comment": "Zotero 添加文字",
    },
    {
        "label": "Zotero · 画方框 / 选区",
        "short": "画方框 / 选区",
        "color": "#6366F1",
        "target_mods": ["Alt"],
        "target_key": "5",
        "comment": "Zotero 画方框 / 选区",
    },
    {
        "label": "Zotero · 自由画笔",
        "short": "自由画笔",
        "color": "#EC4899",
        "target_mods": ["Alt"],
        "target_key": "6",
        "comment": "Zotero 自由画笔",
    },
    {
        "label": "Zotero · 橡皮擦",
        "short": "橡皮擦",
        "color": "#64748B",
        "target_mods": ["Alt"],
        "target_key": "7",
        "comment": "Zotero 橡皮擦",
    },
    {
        "label": "Zotero · 恢复鼠标箭头 (退出工具)",
        "short": "恢复箭头",
        "color": "#0EA5E9",
        "target_mods": [],
        "target_key": "Esc",
        "comment": "Zotero 恢复鼠标箭头",
    },
]

# 通用快捷动作预设（方便其他软件使用）
COMMON_ACTION_PRESETS: List[Dict[str, Any]] = [
    *ZOTERO_PRESETS,
    {"label": "通用 · 复制", "target_mods": ["Ctrl"], "target_key": "c", "comment": "复制"},
    {"label": "通用 · 粘贴", "target_mods": ["Ctrl"], "target_key": "v", "comment": "粘贴"},
    {"label": "通用 · 撤销", "target_mods": ["Ctrl"], "target_key": "z", "comment": "撤销"},
    {"label": "通用 · 重做", "target_mods": ["Ctrl"], "target_key": "y", "comment": "重做"},
    {"label": "通用 · 保存", "target_mods": ["Ctrl"], "target_key": "s", "comment": "保存"},
    {"label": "通用 · 关闭当前标签页", "target_mods": ["Ctrl"], "target_key": "w", "comment": "关闭标签页"},
    {"label": "通用 · 查找内容", "target_mods": ["Ctrl"], "target_key": "f", "comment": "查找"},
    {"label": "通用 · 系统区域截图", "target_mods": ["Win", "Shift"], "target_key": "s", "comment": "系统区域截图"},
]

# 鼠标按键表（纯中文显示）
MOUSE_KEYS: Dict[str, str] = {
    "RButton": "鼠标右键",
    "MButton": "鼠标中键",
    "XButton1": "鼠标后退侧键",
    "XButton2": "鼠标前进侧键",
    "LButton": "鼠标左键",
    "WheelUp": "滚轮向上",
    "WheelDown": "滚轮向下",
    "WheelLeft": "滚轮向左",
    "WheelRight": "滚轮向右",
}

# 小键盘按键表（纯中文显示）
NUMPAD_KEYS: Dict[str, str] = {
    "NumpadDotOrDel": "小键盘 . / Del（无视数字锁）",
    "NumpadDot": "小键盘 .（数字锁开启）",
    "NumpadDel": "小键盘 Del（数字锁关闭）",
    "Numpad0OrIns": "小键盘 0 / Ins（无视数字锁）",
    "Numpad0": "小键盘 0",
    "Numpad1": "小键盘 1",
    "Numpad2": "小键盘 2",
    "Numpad3": "小键盘 3",
    "Numpad4": "小键盘 4",
    "Numpad5": "小键盘 5",
    "Numpad6": "小键盘 6",
    "Numpad7": "小键盘 7",
    "Numpad8": "小键盘 8",
    "Numpad9": "小键盘 9",
    "NumpadAdd": "小键盘 +",
    "NumpadSub": "小键盘 -",
    "NumpadMult": "小键盘 *",
    "NumpadDiv": "小键盘 /",
    "NumpadEnter": "小键盘回车",
}

# 常用特殊按键表（纯中文显示）
SPECIAL_KEYS: Dict[str, str] = {
    "Esc": "Esc 退出键",
    "Tab": "Tab 制表键",
    "CapsLock": "大写锁定键",
    "Space": "空格键",
    "Enter": "回车键",
    "Backspace": "退格键",
    "Delete": "删除键 Delete",
    "Insert": "插入键 Insert",
    "Home": "行首键 Home",
    "End": "行尾键 End",
    "PgUp": "上一页 PageUp",
    "PgDn": "下一页 PageDown",
    "Up": "方向键 ↑",
    "Down": "方向键 ↓",
    "Left": "方向键 ←",
    "Right": "方向键 →",
    "`": "波浪号键 ~",
    "-": "减号键 -",
    "=": "等号键 =",
    "[": "左中括号 [",
    "]": "右中括号 ]",
    "\\": "反斜杠 \\",
    ";": "分号键 ;",
    "'": "单引号键 '",
    ",": "逗号键 ,",
    ".": "句号键 .",
    "/": "斜杠键 /",
}

FUNCTION_KEYS: Dict[str, str] = {f"F{i}": f"F{i}" for i in range(1, 25)}
ALPHANUM_KEYS: Dict[str, str] = {
    **{str(i): f"数字 {i}" for i in range(0, 10)},
    **{chr(c): f"字母 {chr(c).upper()}" for c in range(ord("a"), ord("z") + 1)},
}

# 键帽上展示的精简文字
KEYCAP_TEXT: Dict[str, str] = {
    **MOUSE_KEYS,
    "NumpadDotOrDel": "小键盘 . / Del",
    "NumpadDot": "小键盘 .",
    "NumpadDel": "小键盘 Del",
    "Numpad0OrIns": "小键盘 0 / Ins",
    "Numpad0": "小键盘 0",
    "Numpad1": "小键盘 1",
    "Numpad2": "小键盘 2",
    "Numpad3": "小键盘 3",
    "Numpad4": "小键盘 4",
    "Numpad5": "小键盘 5",
    "Numpad6": "小键盘 6",
    "Numpad7": "小键盘 7",
    "Numpad8": "小键盘 8",
    "Numpad9": "小键盘 9",
    "NumpadAdd": "小键盘 +",
    "NumpadSub": "小键盘 -",
    "NumpadMult": "小键盘 *",
    "NumpadDiv": "小键盘 /",
    "NumpadEnter": "小键盘回车",
    "Esc": "Esc",
    "Tab": "Tab",
    "CapsLock": "大写锁定",
    "Space": "空格",
    "Enter": "回车",
    "Backspace": "退格",
    "Delete": "Delete",
    "Insert": "Insert",
    "Home": "Home",
    "End": "End",
    "PgUp": "PageUp",
    "PgDn": "PageDown",
    "Up": "↑",
    "Down": "↓",
    "Left": "←",
    "Right": "→",
    **{f"F{i}": f"F{i}" for i in range(1, 25)},
    **{str(i): str(i) for i in range(0, 10)},
    **{chr(c): chr(c).upper() for c in range(ord("a"), ord("z") + 1)},
}

# 忽略 NumLock 的虚拟键展开映射
COMPOSITE_KEY_EXPANSION: Dict[str, List[str]] = {
    "NumpadDotOrDel": ["NumpadDot", "NumpadDel"],
    "Numpad0OrIns": ["Numpad0", "NumpadIns"],
    "Numpad1OrEnd": ["Numpad1", "NumpadEnd"],
    "Numpad2OrDown": ["Numpad2", "NumpadDown"],
    "Numpad3OrPgDn": ["Numpad3", "NumpadPgDn"],
    "Numpad4OrLeft": ["Numpad4", "NumpadLeft"],
    "Numpad5OrClear": ["Numpad5", "NumpadClear"],
    "Numpad6OrRight": ["Numpad6", "NumpadRight"],
    "Numpad7OrHome": ["Numpad7", "NumpadHome"],
    "Numpad8OrUp": ["Numpad8", "NumpadUp"],
    "Numpad9OrPgUp": ["Numpad9", "NumpadPgUp"],
}

ALL_KEY_LABELS: Dict[str, str] = {
    **MOUSE_KEYS,
    **NUMPAD_KEYS,
    **SPECIAL_KEYS,
    **FUNCTION_KEYS,
    **ALPHANUM_KEYS,
    "NumpadIns": "小键盘 Ins（数字锁关）",
    "NumpadEnd": "小键盘 End（数字锁关）",
    "NumpadDown": "小键盘 ↓（数字锁关）",
    "NumpadPgDn": "小键盘 PgDn（数字锁关）",
    "NumpadLeft": "小键盘 ←（数字锁关）",
    "NumpadClear": "小键盘 Clear（数字锁关）",
    "NumpadRight": "小键盘 →（数字锁关）",
    "NumpadHome": "小键盘 Home（数字锁关）",
    "NumpadUp": "小键盘 ↑（数字锁关）",
    "NumpadPgUp": "小键盘 PgUp（数字锁关）",
}

MODIFIER_AHK_PREFIX: Dict[str, str] = {
    "Ctrl": "^",
    "Alt": "!",
    "Shift": "+",
    "Win": "#",
}

TRIGGER_MODE_LABELS: Dict[str, str] = {
    "single": "单按 / 单击",
    "double": "双击触发",
    "hold": "长按触发",
}


def format_key_combo(mods: List[str], key: str, trigger_mode: str = "single") -> str:
    """将修饰键+按键格式化为易读纯中文文本"""
    if not key:
        return "未设置"
    cap = KEYCAP_TEXT.get(key, ALL_KEY_LABELS.get(key, key))
    parts = list(mods) + [cap]
    combo = " + ".join(parts)
    if trigger_mode == "double":
        return f"双击 {combo}"
    elif trigger_mode == "hold":
        return f"长按 {combo}"
    return combo


@dataclass
class KeyRule:
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    enabled: bool = True
    name: str = ""
    source_mods: List[str] = field(default_factory=list)
    source_key: str = ""
    trigger_mode: str = "single"            # "single" | "double" | "hold"
    interval_ms: int = 230
    suppress_original: bool = True
    target_type: str = "shortcut"           # "shortcut" | "raw_send"
    target_mods: List[str] = field(default_factory=list)
    target_key: str = ""
    raw_send: str = ""

    def source_display(self) -> str:
        return format_key_combo(self.source_mods, self.source_key, self.trigger_mode)

    def target_display(self) -> str:
        if self.target_type == "raw_send":
            return f"自定义发送: {self.raw_send}"
        return format_key_combo(self.target_mods, self.target_key, "single")

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "KeyRule":
        return KeyRule(
            id=d.get("id") or uuid.uuid4().hex[:8],
            enabled=bool(d.get("enabled", True)),
            name=str(d.get("name", "")),
            source_mods=list(d.get("source_mods", [])),
            source_key=str(d.get("source_key", "")),
            trigger_mode=str(d.get("trigger_mode", "single")),
            interval_ms=int(d.get("interval_ms", 230)),
            suppress_original=bool(d.get("suppress_original", True)),
            target_type=str(d.get("target_type", "shortcut")),
            target_mods=list(d.get("target_mods", [])),
            target_key=str(d.get("target_key", "")),
            raw_send=str(d.get("raw_send", "")),
        )


@dataclass
class AppProfile:
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    name: str = "新建软件方案"
    enabled: bool = True
    scope_type: str = "exe"
    exe_names: str = "zotero.exe"
    rules: List[KeyRule] = field(default_factory=list)

    def scope_display(self) -> str:
        if self.scope_type == "global":
            return "全局所有软件生效"
        return f"仅限 {self.exe_names}"

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "AppProfile":
        return AppProfile(
            id=d.get("id") or uuid.uuid4().hex[:8],
            name=str(d.get("name", "未命名方案")),
            enabled=bool(d.get("enabled", True)),
            scope_type=str(d.get("scope_type", "exe")),
            exe_names=str(d.get("exe_names", "")),
            rules=[KeyRule.from_dict(r) for r in d.get("rules", [])],
        )


@dataclass
class AppConfig:
    ahk_exe_path: str = ""
    script_dir: str = field(default_factory=get_default_script_dir)
    active_script_name: str = "ActiveRemap.ahk"
    emergency_suspend_hotkey: bool = True
    profiles: List[AppProfile] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "AppConfig":
        return AppConfig(
            ahk_exe_path=str(d.get("ahk_exe_path", "")),
            script_dir=str(d.get("script_dir") or get_default_script_dir()),
            active_script_name=str(d.get("active_script_name", "ActiveRemap.ahk")),
            emergency_suspend_hotkey=bool(d.get("emergency_suspend_hotkey", True)),
            profiles=[AppProfile.from_dict(p) for p in d.get("profiles", [])],
        )


def create_default_config(ahk_exe_path: str = "") -> AppConfig:
    """创建初始默认配置：内置纯中文 Zotero 阅读器方案及示例规则"""
    zotero_rules = [
        KeyRule(
            enabled=True,
            name="画方框 / 选择区域",
            source_mods=[],
            source_key="NumpadDotOrDel",
            trigger_mode="single",
            interval_ms=230,
            suppress_original=True,
            target_type="shortcut",
            target_mods=["Alt"],
            target_key="5",
        ),
        KeyRule(
            enabled=True,
            name="画方框 / 选择区域（双击右键）",
            source_mods=[],
            source_key="RButton",
            trigger_mode="double",
            interval_ms=230,
            suppress_original=True,
            target_type="shortcut",
            target_mods=["Alt"],
            target_key="5",
        ),
        KeyRule(
            enabled=False,
            name="高亮标注",
            source_mods=[],
            source_key="Numpad1",
            trigger_mode="single",
            target_type="shortcut",
            target_mods=["Alt"],
            target_key="1",
        ),
        KeyRule(
            enabled=False,
            name="下划线标注",
            source_mods=[],
            source_key="Numpad2",
            trigger_mode="single",
            target_type="shortcut",
            target_mods=["Alt"],
            target_key="2",
        ),
        KeyRule(
            enabled=False,
            name="便签注释",
            source_mods=[],
            source_key="Numpad3",
            trigger_mode="single",
            target_type="shortcut",
            target_mods=["Alt"],
            target_key="3",
        ),
        KeyRule(
            enabled=False,
            name="添加文字",
            source_mods=[],
            source_key="Numpad4",
            trigger_mode="single",
            target_type="shortcut",
            target_mods=["Alt"],
            target_key="4",
        ),
        KeyRule(
            enabled=False,
            name="自由画笔",
            source_mods=[],
            source_key="Numpad6",
            trigger_mode="single",
            target_type="shortcut",
            target_mods=["Alt"],
            target_key="6",
        ),
        KeyRule(
            enabled=False,
            name="橡皮擦",
            source_mods=[],
            source_key="Numpad7",
            trigger_mode="single",
            target_type="shortcut",
            target_mods=["Alt"],
            target_key="7",
        ),
        KeyRule(
            enabled=False,
            name="恢复鼠标箭头",
            source_mods=[],
            source_key="XButton1",
            trigger_mode="single",
            target_type="shortcut",
            target_mods=[],
            target_key="Esc",
        ),
    ]

    zotero_profile = AppProfile(
        name="Zotero 阅读器",
        enabled=True,
        scope_type="exe",
        exe_names="zotero.exe",
        rules=zotero_rules,
    )

    global_profile = AppProfile(
        name="全局通用快捷键",
        enabled=False,
        scope_type="global",
        exe_names="",
        rules=[],
    )

    return AppConfig(
        ahk_exe_path=ahk_exe_path,
        script_dir=get_default_script_dir(),
        active_script_name="ActiveRemap.ahk",
        emergency_suspend_hotkey=True,
        profiles=[zotero_profile, global_profile],
    )
