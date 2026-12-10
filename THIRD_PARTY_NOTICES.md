# 第三方组件与许可

原创部分作者：**Kerwin**。根目录非商业许可仅适用于本项目有权按该许可授权的原创部分，不改变第三方代码的版权、许可和署名。

## Qt / PySide6 / Shiboken

应用界面使用 PySide6 6.12.0、Shiboken6 6.12.0 和 Qt 6.12.0，选择可用的 LGPLv3（及 Qt WebEngine 内含 Chromium 第三方组件对应许可）路径。实际应用包含 Qt Core、Gui、Widgets、WebChannel、WebEngineCore、WebEngineWidgets。

- [Qt for Python 许可](https://doc.qt.io/qtforpython-6/licenses.html)
- [Qt LGPL 义务](https://www.qt.io/development/open-source-lgpl-obligations)
- 对应源码：[PySide / Shiboken](https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.12.0-src/pyside-setup-everywhere-src-6.12.0.tar.xz)、[Qt Base](https://download.qt.io/official_releases/qt/6.12/6.12.0/submodules/qtbase-everywhere-src-6.12.0.tar.xz)、[Qt WebEngine](https://download.qt.io/official_releases/qt/6.12/6.12.0/submodules/qtwebengine-everywhere-src-6.12.0.tar.xz)。
- 构建入口：[Qt](https://doc.qt.io/qt-6/build-sources.html)、[Qt for Python](https://doc.qt.io/qtforpython-6/building_from_source/index.html)。

发行包的动态库目录（`_internal`）保持独立，允许按上游许可修改、替换 LGPL 库，并为调试这些修改进行必要的逆向工程；没有阻止库替换的完整性校验。非商业限制不覆盖第三方库本身的上游权利。

## AutoHotkey v2 独立脚本解释器

快捷键与鼠标钩子的底层执行调用 [AutoHotkey v2](https://github.com/AutoHotkey/AutoHotkey)（采用 GNU General Public License v2.0）。

- 本项目**不静态或动态链接** AutoHotkey 代码，仅通过独立子进程调用外部 `AutoHotkey64.exe` 执行纯文本 `.ahk` 脚本，及使用 `/validate` 参数校验语法。
- 若安装包随附独立的 `vendor/AutoHotkey/AutoHotkey64.exe` 可执行文件，该独立程序适用 GPLv2 许可，随附其上游许可证副本，对应上游完整源代码可自官方仓库获取：<https://github.com/AutoHotkey/AutoHotkey/releases/tag/v2.0.33>。用户可随时替换或改用系统自行安装的 AutoHotkey v2。

## Python 与运行依赖

本机二进制使用 Python 3.14.7，遵循 Python Software Foundation 及附带许可。

[Python 许可](https://docs.python.org/3/license.html) · [OpenSSL 许可](https://openssl-library.org/source/license/)。

## 构建及安装工具

PyInstaller 按其 GPL 和 bootloader 分发例外使用；该例外允许生成采用其他许可的程序。[说明](https://pyinstaller.org/en/stable/license.html)。

安装程序使用 Inno Setup 构建。[项目主页](https://jrsoftware.org/isinfo.php)。简体中文安装向导翻译来自 Inno Setup 社区的 `ChineseSimplified.isl`（维护者 Zhenghan Yang / Kira），保留原译者信息。

Microsoft Visual C++ 运行库按其可再发行条款运行，适用 Microsoft 许可。[分发说明](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files)。

## 内容及边界

Windows 字体由系统提供，本仓库不分发商业字体文件。Zotero 等第三方软件名称仅用于说明窗口进程适配（`ahk_exe zotero.exe`），不代表相关软件官方背书。

免费发布不等于免除第三方许可义务。许可咨询：<kerwin126@foxmail.com>。
