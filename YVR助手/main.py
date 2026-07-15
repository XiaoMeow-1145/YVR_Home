#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YVR 助手 - Android Device Manager
一款美观实用的 Android 设备管理工具

功能:
  - 设备信息查看
  - APK 安装
  - 文件管理
  - Root 管理
  - VR 投屏
  - ADB 命令执行
"""

import sys
import os

# 确保模块路径正确
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import YVRAssistant


def main():
    app = YVRAssistant()
    app.run()


if __name__ == "__main__":
    main()