import customtkinter as ctk
import threading
from ui.styles import COLORS, FONTS, WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT, SIDEBAR_WIDTH
from ui.sidebar import Sidebar
from ui.pages.device_info import DeviceInfoPage
from ui.pages.install_game import InstallGamePage
from ui.pages.file_manager import FileManagerPage
from ui.pages.root_page import RootPage
from ui.pages.vr_cast import VRCastPage
from ui.pages.adb_commands import ADBCommandsPage
from core.adb_manager import ADBManager


class YVRAssistant(ctk.CTk):
    """YVR 助手主应用"""

    def __init__(self):
        super().__init__()

        # 设置 DPI 感知
        self._setup_dpi()

        # 配置窗口
        self.title("YVR 助手")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)

        # 设置主题
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # 全局缩放
        self._scale = 1.0

        # 初始化 ADB 管理器
        self.adb = ADBManager()

        # 页面映射
        self._pages = {}
        self._current_page = None
        self._page_keys = [
            "device_info", "install_game", "file_manager",
            "root", "vr_cast", "adb_commands",
        ]

        # 需要设备连接的功能
        self._requires_device = {
            "device_info", "install_game", "file_manager",
            "vr_cast", "adb_commands",
        }

        # 构建 UI
        self._build_ui()

        # 注册 ADB 回调
        self.adb.on("on_connect", self._on_device_connect)
        self.adb.on("on_disconnect", self._on_device_disconnect)

        # 自动检测设备
        self.after(1000, self._auto_detect_device)

        # 绑定窗口缩放事件
        self.bind("<Configure>", self._on_window_resize, add="+")

    def _setup_dpi(self):
        """设置 DPI 感知"""
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

    def _build_ui(self):
        """构建主界面"""
        # 主容器
        self.main_container = ctk.CTkFrame(self, fg_color=COLORS["bg_dark"], corner_radius=0)
        self.main_container.pack(fill="both", expand=True)

        # 左侧导航栏
        self.sidebar = Sidebar(self.main_container, on_navigate=self._navigate_to)
        self.sidebar.pack(side="left", fill="y")

        # 分隔线
        divider = ctk.CTkFrame(self.main_container, fg_color=COLORS["divider"], width=1)
        divider.pack(side="left", fill="y")

        # 右侧内容区域
        self.content_frame = ctk.CTkFrame(self.main_container, fg_color=COLORS["bg_dark"], corner_radius=0)
        self.content_frame.pack(side="left", fill="both", expand=True)

        # 顶部标题栏
        self._build_header()

        # 内容页面容器
        self.page_container = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.page_container.pack(fill="both", expand=True)

        # 底部状态栏
        self._build_status_bar()

        # 创建所有页面
        self._create_pages()

        # 默认显示设备信息页面
        self.sidebar.set_active("device_info")

    def _build_header(self):
        """构建顶部标题栏"""
        header = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_header"], height=56, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)

        header_inner = ctk.CTkFrame(header, fg_color="transparent")
        header_inner.pack(fill="both", expand=True, padx=24)

        self.page_title_label = ctk.CTkLabel(
            header_inner, text="YVR 助手",
            font=FONTS["subtitle"], text_color=COLORS["text_primary"],
        )
        self.page_title_label.pack(side="left")

        # 刷新设备按钮
        self.refresh_device_btn = ctk.CTkButton(
            header_inner, text="刷新设备", font=FONTS["body_small"],
            fg_color=COLORS["bg_card_hover"], hover_color=COLORS["accent"],
            corner_radius=6, height=30, width=90,
            command=self._refresh_devices,
        )
        self.refresh_device_btn.pack(side="right")

        # 设备选择下拉
        self.device_option = ctk.CTkOptionMenu(
            header_inner, values=["未检测到设备"],
            font=FONTS["body_small"],
            fg_color=COLORS["bg_card"],
            button_color=COLORS["accent"],
            button_hover_color=COLORS["accent_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_hover_color=COLORS["bg_card_hover"],
            dropdown_text_color=COLORS["text_primary"],
            corner_radius=6, height=30, width=240,
            command=self._on_device_select,
        )
        self.device_option.pack(side="right", padx=(0, 10))

    def _build_status_bar(self):
        """构建底部状态栏"""
        status_bar = ctk.CTkFrame(self.content_frame, fg_color=COLORS["bg_header"], height=32, corner_radius=0)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)

        status_inner = ctk.CTkFrame(status_bar, fg_color="transparent")
        status_inner.pack(fill="both", expand=True, padx=16)

        # 连接状态指示
        self.status_dot = ctk.CTkFrame(
            status_inner, fg_color=COLORS["status_disconnected"],
            width=8, height=8, corner_radius=4,
        )
        self.status_dot.pack(side="left", padx=(0, 6))

        self.status_label = ctk.CTkLabel(
            status_inner, text="未连接",
            font=FONTS["caption"], text_color=COLORS["text_secondary"],
        )
        self.status_label.pack(side="left")

        # ADB 状态
        ctk.CTkLabel(
            status_inner, text="",
            font=FONTS["caption"], text_color=COLORS["text_muted"],
        ).pack(side="left", fill="x", expand=True, padx=(16, 0))

        self.adb_status_label = ctk.CTkLabel(
            status_inner,
            text="ADB: 就绪" if self.adb.is_adb_available() else "ADB: 未找到",
            font=FONTS["caption"],
            text_color=COLORS["success"] if self.adb.is_adb_available() else COLORS["error"],
        )
        self.adb_status_label.pack(side="right")

    def _create_pages(self):
        """创建所有页面"""
        page_classes = {
            "device_info": DeviceInfoPage,
            "install_game": InstallGamePage,
            "file_manager": FileManagerPage,
            "root": RootPage,
            "vr_cast": VRCastPage,
            "adb_commands": ADBCommandsPage,
        }

        page_titles = {
            "device_info": "设备信息",
            "install_game": "安装游戏",
            "file_manager": "文件管理",
            "root": "Root 管理",
            "vr_cast": "VR 投屏",
            "adb_commands": "ADB 命令",
        }

        for key in self._page_keys:
            cls = page_classes[key]
            page = cls(self.page_container, self.adb)
            self._pages[key] = page
            self._pages[key]._title = page_titles[key]

    def _navigate_to(self, key):
        """导航到指定页面"""
        if key not in self._pages:
            return

        # 检查是否需要设备连接
        if key in self._requires_device and not self.adb.is_connected():
            self._show_device_required_overlay(key)
        else:
            self._hide_device_required_overlay()

        # 隐藏所有页面
        for page in self._pages.values():
            page.pack_forget()

        # 显示目标页面
        page = self._pages[key]
        page.pack(fill="both", expand=True)
        self._current_page = key
        self.page_title_label.configure(text=page._title)

        # 触发页面显示回调
        if hasattr(page, "on_show"):
            page.after(100, page.on_show)

    def _show_device_required_overlay(self, key):
        """显示需要连接设备的提示遮罩"""
        if hasattr(self, "_overlay") and self._overlay:
            self._overlay.destroy()

        self._overlay = ctk.CTkFrame(self.page_container, fg_color=COLORS["bg_dark"])
        self._overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        overlay_content = ctk.CTkFrame(self._overlay, fg_color="transparent")
        overlay_content.place(relx=0.5, rely=0.5, anchor="center")

        # 图标
        ctk.CTkLabel(
            overlay_content, text="\u26A1",
            font=("Segoe UI Symbol", 56),
            text_color=COLORS["accent_light"],
        ).pack()

        ctk.CTkLabel(
            overlay_content, text="需要连接设备",
            font=FONTS["subtitle"], text_color=COLORS["text_primary"],
        ).pack(pady=(15, 8))

        ctk.CTkLabel(
            overlay_content, text="请通过 USB 或无线方式连接您的设备后使用此功能",
            font=FONTS["body"], text_color=COLORS["text_secondary"],
        ).pack()

        ctk.CTkLabel(
            overlay_content, text="连接设备后，请点击右上角刷新设备按钮",
            font=FONTS["body_small"], text_color=COLORS["text_muted"],
        ).pack(pady=(8, 20))

        self._connect_now_btn = ctk.CTkButton(
            overlay_content, text="刷新设备列表", font=FONTS["button"],
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            corner_radius=8, height=38, width=160,
            command=self._refresh_devices,
        )
        self._connect_now_btn.pack()

    def _hide_device_required_overlay(self):
        if hasattr(self, "_overlay") and self._overlay:
            self._overlay.destroy()
            self._overlay = None

    def _refresh_devices(self):
        """刷新设备列表"""
        self.refresh_device_btn.configure(text="检测中...", state="disabled")

        def do_refresh():
            devices = self.adb.get_devices()
            self.after(0, lambda: self._update_devices(devices))

        threading.Thread(target=do_refresh, daemon=True).start()

    def _update_devices(self, devices):
        self.refresh_device_btn.configure(text="刷新设备", state="normal")
        if devices:
            self.device_option.configure(values=devices)
            self.device_option.set(devices[0])
            self._on_device_select(devices[0])
        else:
            self.device_option.configure(values=["未检测到设备"])
            self.device_option.set("未检测到设备")

    def _auto_detect_device(self):
        """自动检测设备"""
        devices = self.adb.get_devices()
        if devices:
            self._update_devices(devices)

    def _on_device_select(self, choice):
        """设备选择回调"""
        if choice == "未检测到设备":
            return
        self.adb.connect_device(choice)

    def _on_device_connect(self, serial):
        """设备连接回调"""
        self.status_dot.configure(fg_color=COLORS["status_connected"])
        self.status_label.configure(text=f"已连接: {serial}")

        # 隐藏遮罩
        self._hide_device_required_overlay()

        # 刷新当前页面
        if self._current_page and hasattr(self._pages[self._current_page], "on_show"):
            self._pages[self._current_page].on_show()

    def _on_device_disconnect(self, reason):
        """设备断开回调"""
        self.status_dot.configure(fg_color=COLORS["status_disconnected"])
        self.status_label.configure(text="未连接")

        # 如果当前页面需要设备，显示遮罩
        if self._current_page in self._requires_device:
            self._show_device_required_overlay(self._current_page)

    def _on_window_resize(self, event=None):
        """窗口缩放回调"""
        if event and event.widget == self:
            w = event.width
            h = event.height
            scale = min(w / WINDOW_WIDTH, h / WINDOW_HEIGHT)
            self._scale = max(0.8, min(scale, 1.5))

    def run(self):
        """运行应用"""
        # 居中窗口
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - WINDOW_WIDTH) // 2
        y = (sh - WINDOW_HEIGHT) // 2
        self.geometry(f"+{x}+{y}")

        self.mainloop()