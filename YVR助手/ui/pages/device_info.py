import customtkinter as ctk
import threading
from ui.styles import COLORS, FONTS


class DeviceInfoPage(ctk.CTkFrame):
    """设备信息页面"""

    def __init__(self, master, adb_manager, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.adb = adb_manager
        self.info_labels = {}
        self._build_ui()

    def _build_ui(self):
        # 页面标题
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 20))

        ctk.CTkLabel(
            header, text="设备信息",
            font=FONTS["title"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        ctk.CTkLabel(
            header, text="查看已连接设备的详细信息",
            font=FONTS["body_small"], text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(12, 0), pady=(8, 0))

        # 刷新按钮
        self.refresh_btn = ctk.CTkButton(
            header, text="刷新信息", font=FONTS["button"],
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            corner_radius=8, height=34, width=100,
            command=self.refresh_info,
        )
        self.refresh_btn.pack(side="right")

        # 内容区域 (可滚动)
        content = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_fg_color=COLORS["border"],
            scrollbar_button_color=COLORS["border_light"],
            scrollbar_button_hover_color=COLORS["accent"],
        )
        content.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # 设备状态卡片
        self.status_card = self._create_card(content, "连接状态")
        self.status_card.pack(fill="x", padx=10, pady=(0, 15))

        self.status_indicator = ctk.CTkFrame(
            self.status_card_content, fg_color=COLORS["status_disconnected"],
            width=12, height=12, corner_radius=6,
        )
        self.status_indicator.pack(side="left", padx=(0, 10))

        self.status_label = ctk.CTkLabel(
            self.status_card_content, text="未连接设备",
            font=FONTS["heading"], text_color=COLORS["text_primary"],
        )
        self.status_label.pack(side="left")

        self.device_serial_label = ctk.CTkLabel(
            self.status_card_content, text="",
            font=FONTS["body_small"], text_color=COLORS["text_secondary"],
        )
        self.device_serial_label.pack(side="right")

        # 设备信息网格
        self.info_card = self._create_card(content, "设备详情")
        self.info_card.pack(fill="x", padx=10, pady=(0, 15))

        info_items = [
            ("品牌", "brand"),
            ("型号", "model"),
            ("设备代号", "device_name"),
            ("制造商", "manufacturer"),
            ("Android 版本", "android_version"),
            ("SDK 版本", "sdk_version"),
            ("Build ID", "build_id"),
            ("CPU 硬件", "cpu"),
            ("屏幕分辨率", "resolution"),
            ("电池电量", "battery"),
            ("充电状态", "charging"),
            ("存储空间 (总)", "storage_total"),
            ("存储空间 (已用)", "storage_used"),
            ("存储空间 (可用)", "storage_avail"),
            ("内存 (总)", "ram_total"),
            ("内存 (可用)", "ram_avail"),
        ]

        grid_frame = ctk.CTkFrame(self.info_card_content, fg_color="transparent")
        grid_frame.pack(fill="x", padx=10, pady=10)

        for i, (label, key) in enumerate(info_items):
            row = i // 2
            col = i % 2

            item_frame = ctk.CTkFrame(grid_frame, fg_color="transparent")
            item_frame.grid(row=row, column=col, sticky="ew", padx=(0 if col == 0 else 10, 10 if col == 0 else 0), pady=4)

            ctk.CTkLabel(
                item_frame, text=label,
                font=FONTS["body_small"], text_color=COLORS["text_muted"],
                anchor="w",
            ).pack(anchor="w")

            value_label = ctk.CTkLabel(
                item_frame, text="—",
                font=FONTS["body"], text_color=COLORS["text_primary"],
                anchor="w",
            )
            value_label.pack(anchor="w", pady=(2, 0))
            self.info_labels[key] = value_label

        grid_frame.grid_columnconfigure(0, weight=1)
        grid_frame.grid_columnconfigure(1, weight=1)

    def _create_card(self, parent, title):
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=14)
        title_bar = ctk.CTkFrame(card, fg_color="transparent")
        title_bar.pack(fill="x", padx=20, pady=(16, 10))
        ctk.CTkLabel(
            title_bar, text=title,
            font=FONTS["heading"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        self.status_card_content = ctk.CTkFrame(card, fg_color="transparent")
        self.status_card_content.pack(fill="x", padx=20, pady=(0, 16))

        self.info_card_content = ctk.CTkFrame(card, fg_color="transparent")
        self.info_card_content.pack(fill="x", padx=10, pady=(0, 10))

        return card

    def refresh_info(self):
        self.refresh_btn.configure(text="刷新中...", state="disabled")
        threading.Thread(target=self._do_refresh, daemon=True).start()

    def _do_refresh(self):
        info = self.adb.get_device_info()
        self.after(0, lambda: self._update_ui(info))

    def _update_ui(self, info):
        self.refresh_btn.configure(text="刷新信息", state="normal")

        if not info or not self.adb.is_connected():
            self.status_indicator.configure(fg_color=COLORS["status_disconnected"])
            self.status_label.configure(text="未连接设备")
            self.device_serial_label.configure(text="")
            for lbl in self.info_labels.values():
                lbl.configure(text="—")
            return

        self.status_indicator.configure(fg_color=COLORS["status_connected"])
        self.status_label.configure(text="已连接")
        self.device_serial_label.configure(text=info.get("serial", ""))

        for key, lbl in self.info_labels.items():
            value = info.get(key, "—")
            if key == "charging":
                value = "充电中" if value == "True" or value is True else "未充电"
            elif key == "battery":
                value = f"{value}%"
            lbl.configure(text=value)

    def on_show(self):
        self.refresh_info()