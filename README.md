<p align="center"><img src="docs/images/logo.png" width="104" alt="快捷键映射中心图标"></p>
<h1 align="center">AhkKeyMapper | 快捷键映射中心</h1>
<p align="center">把繁琐的脚本交给后台，把顺手的按键留给自己。</p>
<p align="center">Windows 可视化按键与鼠标重映射 · AutoHotkey v2 驱动 · Zotero 阅读器标注预设 · 单按／双击／长按 · 多软件独立方案</p>
<p align="center"><strong>作者：<a href="https://github.com/Kerwin0126">kerwin</a></strong><br>@ KUST (Kunming University of Science and Technology)<br><a href="mailto:kerwin126@foxmail.com">kerwin126@foxmail.com</a></p>
<p align="center"><a href="https://github.com/Kerwin0126/AhkKeyMapper/releases">下载安装包</a> · <a href="docs/DEPLOYMENT.md">源码部署 / 打包教程</a> · <a href="https://github.com/Kerwin0126/AhkKeyMapper/issues">反馈问题</a> · <a href="LICENSE">非商业署名许可</a></p>

> [!IMPORTANT]
> **本项目采用附带非商业限制的源码公开许可，不是 OSI 定义的开源软件。** 允许非商业学习、使用、修改和分享；须保留作者署名、许可和修改说明，禁止冒认原创、换壳销售及未经授权的商业利用。完整条款见 [LICENSE](LICENSE)。第三方组件继续适用各自许可，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

**快捷键映射中心（AhkKeyMapper）** 是一款面向 Windows 桌面端的可视化按键与鼠标重映射管理工具。针对 **Zotero 桌面端 PDF 阅读器无法在界面内自定义标注快捷键** 等高频痛点设计，同时支持为任意软件（如 Acrobat、Word、Obsidian、浏览器、开发工具等）建立按窗口自动生效的独立快捷键方案——无需每次手写 AutoHotkey 脚本，点选或录制即可实时热更新生效。

---

## 界面预览

> 下图截自真实运行的桌面程序界面，进程列表使用隔离演示数据，不包含个人隐私文件与外部缓存。

<p align="center">
  <img src="docs/images/overview-light.png" width="100%" alt="快捷键映射中心主界面（浅色模式）" />
</p>
<p align="center"><sub>主界面浅色模式：多软件方案边栏、Zotero 彩色标注快捷芯片与立体键帽规则卡片</sub></p>

<table>
  <tr>
    <td align="center" width="50%"><img src="docs/images/overview-dark.png" alt="深色模式" /><br /><sub>一键切换深色外观主题</sub></td>
    <td align="center" width="50%"><img src="docs/images/rule-editor.png" alt="规则录制与双击配置" /><br /><sub>硬件级按键／鼠标录制与双击防菜单拦截配置</sub></td>
  </tr>
  <tr>
    <td align="center" width="50%"><img src="docs/images/app-picker.png" alt="运行中软件选择" /><br /><sub>从正在运行的窗口程序一键绑定进程名</sub></td>
    <td align="center" width="50%"><img src="docs/images/script-preview.png" alt="脚本代码预览" /><br /><sub>实时查看与导出标准 AutoHotkey v2 脚本</sub></td>
  </tr>
</table>

---

## 它能做什么

### 1. 硬件级按键与鼠标动作录制（无视数字锁与输入法）

录制框直接基于底层物理按键位置（`KeyboardEvent.code`）识别按键，不受中文输入法候选框干扰：
- **小键盘智能兼容**：例如将 **小键盘 `. / Del`** 映射为 `Alt + 5`，自动同时覆盖 `NumpadDot`（数字锁开启）与 `NumpadDel`（数字锁关闭），告别按了没反应的困扰。
- **鼠标全动作捕获**：在录制框内直接点击 **鼠标右键、鼠标中键、后退侧键、前进侧键** 或滚动 **滚轮** 即可完成捕获，也支持下方分类下拉列表点选。

### 2. 单按、双击与长按三种触发方式

不仅支持普通的一对一改键，还针对高频单手阅读批注场景内置了双击与长按状态机：
- **双击鼠标右键不弹菜单**：开启「拦截原单次点击」后，快速双击鼠标右键直接触发目标快捷键（如 Zotero 画方框 `Alt + 5`），不会闪出烦人的右键上下文菜单抢走焦点；而**正常单击右键**与**按住右键拖拽**依然完整保留。
- **长按触发**：可自由设定毫秒级长按阈值（如长按侧键 `350ms` 切换橡皮擦，短按保持原后退功能）。

### 3. Zotero 阅读器标注工具开箱即用

内置 Zotero 桌面端 PDF 阅读器顶部工具栏全部 8 项标注快捷键预设，主界面点击彩色标签即可一键绑定：

| Zotero PDF 阅读器工具 | Windows 默认快捷键 | 推荐改键示例 |
| --- | --- | --- |
| 高亮标注 | `Alt + 1` | `小键盘 1` 或 `鼠标后退侧键` |
| 下划线标注 | `Alt + 2` | `小键盘 2` |
| 便签注释 | `Alt + 3` | `小键盘 3` |
| 添加文字 | `Alt + 4` | `小键盘 4` |
| 画方框 / 选择区域 | `Alt + 5` | `小键盘 . / Del` 或 `双击鼠标右键`（默认内置） |
| 自由画笔 | `Alt + 6` | `小键盘 6` |
| 橡皮擦 | `Alt + 7` | `小键盘 7` 或 `长按侧键` |
| 恢复鼠标箭头（退出工具） | `Esc` 或 `S` | `鼠标中键` 或 `后退侧键` |

### 4. 多软件独立方案，切窗口自动切换

- **指定软件窗口生效**：通过 `#HotIf WinActive("ahk_exe ...")` 精准隔离作用域。例如在 Zotero 内双击右键是「画方框选区」，切回浏览器或资源管理器时右键完全不受影响。
- **全局方案协同**：自动将特定软件方案排在全局方案之前，特定软件优先级始终高于全局规则。
- **独立脚本输出**：生成的 `.ahk` 脚本附带清晰中文注释与 `A_MenuMaskKey` 防菜单闪烁处理，可随时导出在无管理器环境下独立双击运行。
- **安全防呆机制**：默认内置 `Ctrl + Alt + F12` 全局紧急暂停／恢复热键，并在拦截鼠标左键单击前弹出安全确认提示。

---

## 普通用户：安装即可使用

1. 在 [GitHub Releases](https://github.com/Kerwin0126/AhkKeyMapper/releases) 下载 `AhkKeyMapper-Setup-1.0.0-x64.exe`。
2. 双击运行安装向导，按提示选择安装位置与桌面／开始菜单快捷方式。安装包已内置 Python 运行时、Qt 界面库及独立 AutoHotkey v2 引擎，**无需另外配置任何开发环境**。
3. 打开 **「快捷键映射中心」**，编辑或勾选所需软件方案后，点击右上角 **「🚀 立即应用生效」** 即可。
4. 如需电脑开机后自动在后台运行映射，打开左下角 **「开机自动生效映射」** 开关即可（开机直接由轻量化 AutoHotkey 引擎驻留，不占用图形界面内存）。

目标平台：**Windows 10 / 11 x64**。若使用绿色解压版，请完整保留 `快捷键映射中心.exe`、`_internal` 与 `vendor` 目录。

---

## 数据、本地存储与边界

- 所有映射方案配置（`keymap_config.json`）与自动生成的 `.ahk` 脚本均保存在本地磁盘，**不提供云同步，无任何联网行为或遥测统计**。
- 关闭「快捷键映射中心」设置窗口**不会**中断已经在后台启动的快捷键映射；如需停用映射，可点击界面内 **「⏹ 停止映射」**、按 `Ctrl + Alt + F12` 暂停，或在系统托盘退出 AutoHotkey 图标。

---

## 开发、部署与打包

完整说明见 **[源码部署与打包教程](docs/DEPLOYMENT.md)**。Windows PowerShell 快速流程：

```powershell
git clone https://github.com/Kerwin0126/AhkKeyMapper.git
cd AhkKeyMapper
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

构建独立 `快捷键映射中心.exe` 与 `Setup` 安装包：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\build_exe.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\build_installer.ps1
```

## 项目结构

```text
AhkKeyMapper/
├── main.py                      # 应用入口、高分屏缩放策略与简体中文语言包加载
├── ui_main.py                   # PySide6 主窗口与 QWebChannel 前后端通信桥接
├── web_ui.html                  # 纯中文卡片式前端界面（立体键帽、深浅主题、物理扫描码录制）
├── models.py                    # 数据模型、纯中文键名表与 Zotero 阅读器标注预设
├── ahk_generator.py             # AutoHotkey v2 代码编译器（单按／双击／长按状态机与冲突检测）
├── ahk_runner.py                # AHK 路径探测、/validate 静态语法校验、进程启停与窗口枚举
├── app.ico                      # 应用图标
├── build_exe.ps1                # PyInstaller 独立可执行程序打包脚本
├── installer.iss                # Inno Setup 6 安装向导配置脚本
├── build_installer.ps1          # 一键编译生成单文件 Setup 安装包脚本
├── docs/
│   ├── DEPLOYMENT.md            # 源码部署与打包教程
│   └── images/                  # README 实机界面演示截图
├── LICENSE                      # Kerwin 非商业署名许可 1.0
└── THIRD_PARTY_NOTICES.md       # 第三方组件与许可证声明
```

## 技术栈

| 类别 | 主要实现 |
| --- | --- |
| 桌面宿主与通信 | Python 3.14、PySide6 (Qt 6.12)、`QWebEngineView`、`QWebChannel` |
| 前端界面与录制 | 原生 HTML5 / CSS3 变量主题系统、拟物键帽组件、W3C `KeyboardEvent.code` 硬件扫描码捕获 |
| 按键钩子引擎 | AutoHotkey v2.0（`#HotIf` 窗口作用域、`KeyWait` 双击／长按状态机、`/validate` 静态校验） |
| 进程与系统集成 | Win32 `ctypes`（`EnumWindows`、`CreateToolhelp32Snapshot`、`QueryFullProcessImageNameW`） |
| 打包与分发 | PyInstaller 6 (`onedir`)、Inno Setup 6 单文件安装程序 |

---

## 开发协作

本项目部分代码实现、界面构建、打包脚本与文档整理由 AI 编程助手协助完成，最终功能设计、测试验证与发布内容由项目作者审阅并发布。

## 作者、许可与致谢

作者：[kerwin](https://github.com/Kerwin0126)  
@ KUST (Kunming University of Science and Technology)  
邮箱 **kerwin126@foxmail.com**。个人项目，学校信息仅为作者简介。

- 原创部分：[Kerwin 非商业署名许可 1.0](LICENSE)。修改版须标注来源与修改内容；换界面、改名字也不解除非商业限制。
- 第三方组件：[第三方组件与许可](THIRD_PARTY_NOTICES.md)。Qt / PySide6 / Shiboken、AutoHotkey v2、Python 及构建工具保持各自上游许可。
- [部署与打包教程](docs/DEPLOYMENT.md) · [问题反馈](https://github.com/Kerwin0126/AhkKeyMapper/issues)。

禁止商用不属于 [OSI 开源定义](https://opensource.org/osd)。免费发布也不免除 Qt / LGPL、AutoHotkey / GPL 等第三方组件各自的上游许可义务；对应版本源码入口与完整说明见第三方声明。
