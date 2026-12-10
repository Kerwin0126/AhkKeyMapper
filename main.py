# -*- coding: utf-8 -*-
"""
快捷键映射中心 - 程序入口
项目位置: D:\\Code\\Python\\AhkKeyMapper
脚本输出: D:\\Code\\AutoHotkey
"""

import ctypes
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("AhkKeyMapper.Center.1")
except Exception:
    pass

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QTranslator, QLibraryInfo
from ui_main import MainWindow


def main():
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("快捷键映射中心")
    app.setOrganizationName("AhkKeyMapper")

    # 加载 Qt 官方简体中文语言包（确保文件选择框等系统组件也是全中文）
    translator = QTranslator(app)
    trans_dir = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if translator.load("qtbase_zh_CN", trans_dir):
        app.installTranslator(translator)

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
