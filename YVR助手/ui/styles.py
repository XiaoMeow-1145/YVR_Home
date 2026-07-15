"""UI 样式配置 - YVR 助手"""

# 主题色
COLORS = {
    "bg_dark": "#0f0f1a",
    "bg_sidebar": "#111122",
    "bg_card": "#1a1a2e",
    "bg_card_hover": "#222240",
    "bg_input": "#15152a",
    "bg_header": "#0d0d18",

    "accent": "#7c3aed",
    "accent_light": "#a78bfa",
    "accent_dark": "#5b21b6",
    "accent_hover": "#8b5cf6",

    "success": "#10b981",
    "success_bg": "rgba(16, 185, 129, 0.1)",
    "warning": "#f59e0b",
    "warning_bg": "rgba(245, 158, 11, 0.1)",
    "error": "#ef4444",
    "error_bg": "rgba(239, 68, 68, 0.1)",
    "info": "#3b82f6",
    "info_bg": "rgba(59, 130, 246, 0.1)",

    "text_primary": "#e8e8f0",
    "text_secondary": "#9090a8",
    "text_muted": "#606078",
    "text_white": "#ffffff",

    "border": "#2a2a40",
    "border_light": "#3a3a55",
    "divider": "#1e1e35",

    "sidebar_active": "#7c3aed",
    "sidebar_active_bg": "rgba(124, 58, 237, 0.15)",
    "sidebar_hover": "rgba(124, 58, 237, 0.08)",
    "sidebar_text": "#b0b0c0",
    "sidebar_text_active": "#e8e8f0",

    "status_connected": "#10b981",
    "status_disconnected": "#ef4444",
    "status_busy": "#f59e0b",
}

# 字体配置
FONTS = {
    "title": ("Microsoft YaHei UI", 22, "bold"),
    "subtitle": ("Microsoft YaHei UI", 16, "bold"),
    "heading": ("Microsoft YaHei UI", 14, "bold"),
    "body": ("Microsoft YaHei UI", 12),
    "body_small": ("Microsoft YaHei UI", 11),
    "caption": ("Microsoft YaHei UI", 10),
    "mono": ("Consolas", 11),
    "nav": ("Microsoft YaHei UI", 13),
    "nav_active": ("Microsoft YaHei UI", 13, "bold"),
    "button": ("Microsoft YaHei UI", 12),
    "stat_value": ("Microsoft YaHei UI", 20, "bold"),
    "stat_label": ("Microsoft YaHei UI", 10),
}

# 窗口配置
WINDOW_WIDTH = 980
WINDOW_HEIGHT = 720
WINDOW_MIN_WIDTH = 820
WINDOW_MIN_HEIGHT = 600
SIDEBAR_WIDTH = 220

# 图标 Unicode 字符 (无需外部图标文件)
ICONS = {
    "device_info": "\ue900",   # 使用 Unicode 符号作为图标
    "install_game": "\ue901",
    "file_manager": "\ue902",
    "root": "\ue903",
    "vr_cast": "\ue904",
    "adb_commands": "\ue905",
    "settings": "\ue906",
    "usb": "\ue907",
    "wifi": "\ue908",
    "refresh": "\ue909",
    "folder": "\ue90a",
    "file": "\ue90b",
    "check": "\ue90c",
    "close": "\ue90d",
    "arrow_right": "\ue90e",
    "arrow_down": "\ue90f",
    "search": "\ue910",
    "download": "\ue911",
    "upload": "\ue912",
    "delete": "\ue913",
    "home": "\ue914",
    "apps": "\ue915",
    "cast": "\ue916",
    "terminal": "\ue917",
    "shield": "\ue918",
    "info": "\ue919",
    "warning": "\ue91a",
    "error_icon": "\ue91b",
}

# 导航栏图标映射（使用 emoji 或简单符号）
NAV_ICONS = {
    "device_info": "\u25A3",       # ▣
    "install_game": "\u25B7",      # ▷
    "file_manager": "\u25A7",      # ▧
    "root": "\u2726",              # ✦
    "vr_cast": "\u25C9",           # ◉
    "adb_commands": "\u25A0",      # ■
}