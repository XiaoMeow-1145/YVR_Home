import customtkinter as ctk
from ui.styles import COLORS, FONTS, NAV_ICONS, SIDEBAR_WIDTH


class Sidebar(ctk.CTkFrame):
    """左侧导航栏"""

    def __init__(self, master, on_navigate, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_sidebar"], corner_radius=0, width=SIDEBAR_WIDTH, **kwargs)
        self.pack_propagate(False)
        self.on_navigate = on_navigate
        self._active_btn = None
        self._buttons = {}

        self._build_ui()

    def _build_ui(self):
        # 顶部 Logo 区域
        logo_frame = ctk.CTkFrame(self, fg_color="transparent", height=90)
        logo_frame.pack(fill="x", padx=0, pady=(0, 10))
        logo_frame.pack_propagate(False)

        logo_inner = ctk.CTkFrame(logo_frame, fg_color="transparent")
        logo_inner.pack(expand=True, fill="both", padx=20, pady=15)

        # Logo 图标
        icon_label = ctk.CTkLabel(
            logo_inner,
            text="YVR",
            font=("Microsoft YaHei UI", 28, "bold"),
            text_color=COLORS["accent_light"],
        )
        icon_label.pack(side="left", padx=(0, 10))

        # 标题
        title_label = ctk.CTkLabel(
            logo_inner,
            text="YVR 助手",
            font=("Microsoft YaHei UI", 18, "bold"),
            text_color=COLORS["text_primary"],
        )
        title_label.pack(side="left")

        subtitle = ctk.CTkLabel(
            logo_inner,
            text="Android Device Manager",
            font=("Microsoft YaHei UI", 9),
            text_color=COLORS["text_muted"],
        )
        subtitle.pack(side="left", padx=(10, 0), pady=(8, 0))

        # 分隔线
        divider = ctk.CTkFrame(self, fg_color=COLORS["divider"], height=1)
        divider.pack(fill="x", padx=16, pady=(0, 15))

        # 导航分隔标签
        nav_label = ctk.CTkLabel(
            self, text="主要功能",
            font=("Microsoft YaHei UI", 10),
            text_color=COLORS["text_muted"],
            anchor="w",
        )
        nav_label.pack(fill="x", padx=24, pady=(0, 8))

        # 导航项配置
        nav_items = [
            ("device_info", "设备信息", NAV_ICONS["device_info"]),
            ("install_game", "安装游戏", NAV_ICONS["install_game"]),
            ("file_manager", "文件管理", NAV_ICONS["file_manager"]),
            ("root", "Root 管理", NAV_ICONS["root"]),
            ("vr_cast", "VR 投屏", NAV_ICONS["vr_cast"]),
            ("adb_commands", "ADB 命令", NAV_ICONS["adb_commands"]),
        ]

        for key, label, icon in nav_items:
            btn = self._create_nav_button(key, label, icon)
            self._buttons[key] = btn

        # 底部版本信息
        spacer = ctk.CTkFrame(self, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        bottom_divider = ctk.CTkFrame(self, fg_color=COLORS["divider"], height=1)
        bottom_divider.pack(fill="x", padx=16, pady=(0, 10))

        version_label = ctk.CTkLabel(
            self,
            text="v1.0.0  |  YVR Team",
            font=("Microsoft YaHei UI", 9),
            text_color=COLORS["text_muted"],
        )
        version_label.pack(pady=(0, 12))

    def _create_nav_button(self, key, label, icon):
        btn_frame = ctk.CTkFrame(self, fg_color="transparent", height=46, corner_radius=10)
        btn_frame.pack(fill="x", padx=10, pady=3)
        btn_frame.pack_propagate(False)

        # 左侧指示条
        indicator = ctk.CTkFrame(btn_frame, fg_color="transparent", width=3, corner_radius=2)
        indicator.pack(side="left", fill="y", padx=(0, 0))
        indicator._indicator = True

        content = ctk.CTkFrame(btn_frame, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=(12, 8))

        icon_label = ctk.CTkLabel(
            content, text=icon,
            font=("Segoe UI Symbol", 16),
            text_color=COLORS["sidebar_text"],
            width=28,
        )
        icon_label.pack(side="left")

        text_label = ctk.CTkLabel(
            content, text=label,
            font=FONTS["nav"],
            text_color=COLORS["sidebar_text"],
            anchor="w",
        )
        text_label.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # 存储引用
        btn_frame._icon = icon_label
        btn_frame._text = text_label
        btn_frame._indicator_widget = indicator
        btn_frame._key = key

        # 绑定事件
        for widget in [btn_frame, content, icon_label, text_label]:
            widget.bind("<Enter>", lambda e, f=btn_frame: self._on_hover(f, True))
            widget.bind("<Leave>", lambda e, f=btn_frame: self._on_hover(f, False))
            widget.bind("<Button-1>", lambda e, k=key: self.set_active(k))

        return btn_frame

    def _on_hover(self, frame, entering):
        if frame == self._active_btn:
            return
        if entering:
            frame.configure(fg_color=COLORS["sidebar_hover"])
        else:
            frame.configure(fg_color="transparent")

    def set_active(self, key):
        if self._active_btn:
            prev = self._buttons.get(self._active_btn)
            if prev:
                prev.configure(fg_color="transparent")
                prev._icon.configure(text_color=COLORS["sidebar_text"])
                prev._text.configure(text_color=COLORS["sidebar_text"], font=FONTS["nav"])
                prev._indicator_widget.configure(fg_color="transparent")

        btn = self._buttons.get(key)
        if btn:
            btn.configure(fg_color=COLORS["sidebar_active_bg"])
            btn._icon.configure(text_color=COLORS["accent_light"])
            btn._text.configure(text_color=COLORS["text_white"], font=FONTS["nav_active"])
            btn._indicator_widget.configure(fg_color=COLORS["accent"])
            self._active_btn = key

        self.on_navigate(key)