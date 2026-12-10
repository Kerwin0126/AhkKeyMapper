# -*- coding: utf-8 -*-
"""
AutoHotkey v2 脚本生成器
将图形化配置的 AppConfig / AppProfile 编译为标准、可读性强的 AutoHotkey v2 (.ahk) 脚本
"""

from __future__ import annotations
from datetime import datetime
from typing import List, Tuple, Set
import re

from models import (
    AppConfig,
    AppProfile,
    KeyRule,
    MOUSE_KEYS,
    COMPOSITE_KEY_EXPANSION,
    MODIFIER_AHK_PREFIX,
)

MOUSE_CLICK_NAMES = {
    "LButton": "Left",
    "RButton": "Right",
    "MButton": "Middle",
    "XButton1": "X1",
    "XButton2": "X2",
}

WHEEL_KEYS = {"WheelUp", "WheelDown", "WheelLeft", "WheelRight"}


def _escape_ahk_string(s: str) -> str:
    """转义 AHK v2 双引号字符串中的特殊字符"""
    return s.replace("`", "``").replace('"', '`"')


def _mods_to_ahk(mods: List[str]) -> str:
    order = ["Ctrl", "Alt", "Shift", "Win"]
    return "".join(MODIFIER_AHK_PREFIX[m] for m in order if m in mods)


def _normalize_send_key(key: str) -> str:
    if key in COMPOSITE_KEY_EXPANSION:
        key = COMPOSITE_KEY_EXPANSION[key][0]
    if len(key) == 1 and key.isalpha():
        key = key.lower()
    return key


def build_target_send_stmt(rule: KeyRule) -> str:
    """生成目标动作的 AHK v2 Send 语句"""
    if rule.target_type == "raw_send":
        escaped = _escape_ahk_string(rule.raw_send.strip())
        return f'Send("{escaped}")'

    key = _normalize_send_key(rule.target_key.strip())
    if not key:
        return "; (未配置目标按键)"
    mod_prefix = _mods_to_ahk(rule.target_mods)
    escaped_key = _escape_ahk_string(key)
    return f'Send("{mod_prefix}{{{escaped_key}}}")'


def _build_single_replay_lines(mod_prefix: str, key: str) -> Tuple[str, List[str]]:
    """
    返回 (单击回放语句, 按住拖拽回放语句列表)
    用于双击/长按拦截原按键后，在未达到双击/长按条件时恢复原有单次按键或拖拽行为
    """
    if key in MOUSE_CLICK_NAMES and not mod_prefix:
        btn = MOUSE_CLICK_NAMES[key]
        tap_stmt = f'Click("{btn}")'
        hold_stmts = [
            f'Click("{btn} Down")',
            f'KeyWait("{key}")',
            f'Click("{btn} Up")',
        ]
        return tap_stmt, hold_stmts

    norm_key = _normalize_send_key(key)
    escaped_key = _escape_ahk_string(norm_key)
    tap_stmt = f'Send("{mod_prefix}{{{escaped_key}}}")'
    hold_stmts = [
        f'Send("{mod_prefix}{{{escaped_key} Down}}")',
        f'KeyWait("{key}")',
        f'Send("{{{escaped_key} Up}}")',
    ]
    return tap_stmt, hold_stmts


def build_rule_ahk_blocks(
    rule: KeyRule, used_hotkeys: Set[str]
) -> Tuple[List[str], List[str]]:
    """
    为单条规则生成 AHK v2 代码行列表，并检测同一作用域内的热键冲突。
    返回: (ahk_lines, conflict_warnings)
    """
    lines: List[str] = []
    warnings: List[str] = []

    if not rule.enabled or not rule.source_key:
        return lines, warnings

    if rule.target_type == "shortcut" and not rule.target_key:
        return lines, warnings
    if rule.target_type == "raw_send" and not rule.raw_send.strip():
        return lines, warnings

    expanded_keys = COMPOSITE_KEY_EXPANSION.get(rule.source_key, [rule.source_key])
    mod_prefix = _mods_to_ahk(rule.source_mods)
    send_stmt = build_target_send_stmt(rule)

    title = rule.name.strip() or f"{rule.source_display()} -> {rule.target_display()}"
    lines.append(f"; 规则: {title}")

    valid_keys: List[str] = []
    for k in expanded_keys:
        hk_id = f"{mod_prefix}{k}".lower()
        if hk_id in used_hotkeys:
            msg = f"热键冲突已跳过: {mod_prefix}{k} (规则「{title}」与同方案内前面的规则重复)"
            warnings.append(msg)
            lines.append(f"; [警告] {msg}")
        else:
            used_hotkeys.add(hk_id)
            valid_keys.append(k)

    if not valid_keys:
        lines.append("")
        return lines, warnings

    # 1. 单按 / 单击触发
    if rule.trigger_mode == "single":
        for k in valid_keys:
            hook = "" if k in MOUSE_KEYS else "$"
            lines.append(f"{hook}{mod_prefix}{k}::")
        lines.append("{")
        lines.append(f"    {send_stmt}")
        lines.append("}")
        lines.append("")
        return lines, warnings

    # 2. 双击 / 连按两次触发
    if rule.trigger_mode == "double":
        ms = max(80, min(1500, int(rule.interval_ms or 250)))
        sec_str = f"{ms / 1000.0:.3f}".rstrip("0").rstrip(".")
        hold_sec_str = f"{max(ms, 250) / 1000.0:.3f}".rstrip("0").rstrip(".")

        for k in valid_keys:
            # 滚轮没有按键抬起状态，或者用户关闭了拦截原单击 -> 使用 ~ 透传模式
            if k in WHEEL_KEYS or not rule.suppress_original:
                lines.append(f"~{mod_prefix}{k}::")
                lines.append("{")
                lines.append(f"    if (A_PriorHotkey = A_ThisHotkey && A_TimeSincePriorHotkey < {ms}) {{")
                if k not in WHEEL_KEYS:
                    lines.append(f'        KeyWait("{k}")')
                lines.append(f"        {send_stmt}")
                lines.append("    }")
                lines.append("}")
                lines.append("")
            else:
                hook = "" if k in MOUSE_KEYS else "$"
                tap_stmt, hold_stmts = _build_single_replay_lines(mod_prefix, k)
                lines.append(f"{hook}{mod_prefix}{k}::")
                lines.append("{")
                lines.append(f'    if KeyWait("{k}", "T{hold_sec_str}") {{')
                lines.append(f'        if KeyWait("{k}", "D T{sec_str}") {{')
                lines.append(f'            KeyWait("{k}")')
                lines.append(f"            {send_stmt}")
                lines.append("            return")
                lines.append("        }")
                lines.append(f"        {tap_stmt}")
                lines.append("    } else {")
                for hs in hold_stmts:
                    lines.append(f"        {hs}")
                lines.append("    }")
                lines.append("}")
                lines.append("")
        return lines, warnings

    # 3. 长按触发
    if rule.trigger_mode == "hold":
        ms = max(120, min(3000, int(rule.interval_ms or 350)))
        sec_str = f"{ms / 1000.0:.3f}".rstrip("0").rstrip(".")

        for k in valid_keys:
            if k in WHEEL_KEYS:
                # 滚轮不支持长按，降级为单次触发
                lines.append(f"{mod_prefix}{k}::")
                lines.append("{")
                lines.append(f"    {send_stmt}")
                lines.append("}")
                lines.append("")
            elif not rule.suppress_original:
                lines.append(f"~{mod_prefix}{k}::")
                lines.append("{")
                lines.append(f'    if !KeyWait("{k}", "T{sec_str}") {{')
                lines.append(f"        {send_stmt}")
                lines.append(f'        KeyWait("{k}")')
                lines.append("    }")
                lines.append("}")
                lines.append("")
            else:
                hook = "" if k in MOUSE_KEYS else "$"
                tap_stmt, _ = _build_single_replay_lines(mod_prefix, k)
                lines.append(f"{hook}{mod_prefix}{k}::")
                lines.append("{")
                lines.append(f'    if !KeyWait("{k}", "T{sec_str}") {{')
                lines.append(f"        {send_stmt}")
                lines.append(f'        KeyWait("{k}")')
                lines.append("    } else {")
                lines.append(f"        {tap_stmt}")
                lines.append("    }")
                lines.append("}")
                lines.append("")
        return lines, warnings

    return lines, warnings


def _build_hotif_directive(profile: AppProfile) -> str:
    """根据方案的作用域生成 #HotIf 指令"""
    if profile.scope_type == "global":
        return "#HotIf"
    raw = profile.exe_names.strip()
    if not raw:
        return "#HotIf"
    exes = [e.strip() for e in re.split(r"[;,，；\s]+", raw) if e.strip()]
    if not exes:
        return "#HotIf"
    conds = []
    for exe in exes:
        escaped = _escape_ahk_string(exe)
        conds.append(f'WinActive("ahk_exe {escaped}")')
    return "#HotIf " + " || ".join(conds)


def generate_ahk_script(
    config: AppConfig, only_profile: AppProfile | None = None
) -> Tuple[str, List[str]]:
    """
    生成完整的 AutoHotkey v2 脚本内容。
    若传入 only_profile，则仅导出该单个方案的独立脚本；否则编译所有已启用的方案。
    返回: (script_text, conflict_warnings)
    """
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    warnings: List[str] = []

    header = [
        "#Requires AutoHotkey v2.0",
        "#SingleInstance Force",
        'SendMode("Input")',
        "InstallKeybdHook()",
        "InstallMouseHook()",
        'A_MenuMaskKey := "vkE8"  ; 防止 Alt/Win 映射触发多余的菜单栏闪烁',
        "",
        "; ====================================================================",
        "; 由 AhkKeyMapper | 快捷键映射中心 自动生成",
        f"; 生成时间: {now_str}",
        f"; 脚本目录: {config.script_dir}",
        "; 提示: 此脚本可脱离管理器直接双击独立运行",
        "; ====================================================================",
        "",
        'A_IconTip := "快捷键映射器 (运行中)"',
        "",
    ]

    if config.emergency_suspend_hotkey:
        header.extend([
            "; 紧急暂停/恢复所有快捷键映射: Ctrl + Alt + F12",
            "#SuspendExempt",
            "^!F12::",
            "{",
            "    Suspend(-1)",
            '    state := A_IsSuspended ? "已暂停" : "已恢复运行"',
            '    TrayTip("快捷键映射器 " . state, "按 Ctrl+Alt+F12 可随时切换", 1)',
            '    A_IconTip := "快捷键映射器 (" . state . ")"',
            "}",
            "#SuspendExempt False",
            "",
        ])

    if only_profile is not None:
        profiles_to_render = [only_profile]
    else:
        # 特定程序 (#HotIf WinActive) 优先排在前面，全局方案 (#HotIf) 排在后面，确保特定软件覆盖全局热键
        enabled_profiles = [p for p in config.profiles if p.enabled]
        exe_profiles = [p for p in enabled_profiles if p.scope_type != "global" and p.exe_names.strip()]
        global_profiles = [p for p in enabled_profiles if p not in exe_profiles]
        profiles_to_render = exe_profiles + global_profiles

    body: List[str] = []
    scope_hotkey_tracker: dict[str, Set[str]] = {}

    for prof in profiles_to_render:
        active_rules = [r for r in prof.rules if r.enabled and r.source_key]
        if not active_rules:
            continue

        directive = _build_hotif_directive(prof)
        used_set = scope_hotkey_tracker.setdefault(directive.lower(), set())

        body.append(f"; -------------------- 方案: {prof.name} ({prof.scope_display()}) --------------------")
        body.append(directive)
        body.append("")

        for rule in active_rules:
            r_lines, r_warns = build_rule_ahk_blocks(rule, used_set)
            body.extend(r_lines)
            warnings.extend(r_warns)

    if body:
        body.append("#HotIf")
        body.append("")
    else:
        body.append("; 当前没有已启用的映射规则")
        body.append("")

    return "\n".join(header + body), warnings
