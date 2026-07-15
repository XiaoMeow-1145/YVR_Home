import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import os
from ui.styles import COLORS, FONTS


class InstallGamePage(ctk.CTkFrame):
    """安装游戏页面"""

    def __init__(self, master, adb_manager, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.adb = adb_manager
        self.apk_path = None
        self._build_ui()

    def _build_ui(self):
        # 页面标题
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 20))

        ctk.CTkLabel(
            header, text="安装游戏",
            font=FONTS["title"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        ctk.CTkLabel(
            header, text="将 APK 安装包安装到已连接的设备",
            font=FONTS["body_small"], text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(12, 0), pady=(8, 0))

        # 内容区域
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # 拖放区域
        drop_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=14)
        drop_card.pack(fill="x", padx=10, pady=(0, 15))

        drop_inner = ctk.CTkFrame(drop_card, fg_color="transparent")
        drop_inner.pack(fill="x", padx=40, pady=50)

        # 上传图标
        upload_icon = ctk.CTkLabel(
            drop_inner, text="\u2B07",
            font=("Segoe UI Symbol", 48),
            text_color=COLORS["accent_light"],
        )
        upload_icon.pack()

        ctk.CTkLabel(
            drop_inner, text="选择 APK 文件进行安装",
            font=FONTS["subtitle"], text_color=COLORS["text_primary"],
        ).pack(pady=(10, 5))

        ctk.CTkLabel(
            drop_inner, text="支持 .apk 文件，点击下方按钮选择文件",
            font=FONTS["body_small"], text_color=COLORS["text_secondary"],
        ).pack()

        self.select_btn = ctk.CTkButton(
            drop_inner, text="选择 APK 文件", font=FONTS["button"],
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            corner_radius=8, height=40, width=160,
            command=self.select_apk,
        )
        self.select_btn.pack(pady=(20, 0))

        # 已选文件信息卡片
        self.info_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=14)
        self.info_card.pack(fill="x", padx=10, pady=(0, 15))

        info_title = ctk.CTkFrame(self.info_card, fg_color="transparent")
        info_title.pack(fill="x", padx=20, pady=(16, 10))
        ctk.CTkLabel(
            info_title, text="文件信息",
            font=FONTS["heading"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        self.info_content = ctk.CTkFrame(self.info_card, fg_color="transparent")
        self.info_content.pack(fill="x", padx=20, pady=(0, 16))

        self.file_name_label = ctk.CTkLabel(
            self.info_content, text="未选择文件",
            font=FONTS["body"], text_color=COLORS["text_muted"],
        )
        self.file_name_label.pack(anchor="w")

        self.file_size_label = ctk.CTkLabel(
            self.info_content, text="",
            font=FONTS["body_small"], text_color=COLORS["text_secondary"],
        )
        self.file_size_label.pack(anchor="w", pady=(4, 0))

        # 安装按钮
        self.install_btn = ctk.CTkButton(
            self.info_card, text="开始安装", font=FONTS["button"],
            fg_color=COLORS["success"], hover_color="#059669",
            corner_radius=8, height=40, state="disabled",
            command=self.install_apk,
        )
        self.install_btn.pack(padx=20, pady=(0, 16))

        # 安装日志
        log_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=14)
        log_card.pack(fill="both", expand=True, padx=10)

        log_title = ctk.CTkFrame(log_card, fg_color="transparent")
        log_title.pack(fill="x", padx=20, pady=(16, 10))
        ctk.CTkLabel(
            log_title, text="安装日志",
            font=FONTS["heading"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        self.clear_log_btn = ctk.CTkButton(
            log_title, text="清空", font=FONTS["body_small"],
            fg_color="transparent", hover_color=COLORS["bg_card_hover"],
            text_color=COLORS["text_secondary"], corner_radius=6,
            height=28, width=60, command=self.clear_log,
        )
        self.clear_log_btn.pack(side="right")

        self.log_text = ctk.CTkTextbox(
            log_card, font=FONTS["mono"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_secondary"],
            corner_radius=8, wrap="word",
            border_width=1, border_color=COLORS["border"],
        )
        self.log_text.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.log_text.configure(state="disabled")

    def select_apk(self):
        path = filedialog.askopenfilename(
            title="选择 APK 文件",
            filetypes=[("APK 文件", "*.apk"), ("所有文件", "*.*")],
        )
        if path:
            self.apk_path = path
            self.file_name_label.configure(text=os.path.basename(path), text_color=COLORS["text_primary"])
            size = os.path.getsize(path)
            if size < 1024:
                size_str = f"{size} B"
            elif size < 1024 * 1024:
                size_str = f"{size / 1024:.1f} KB"
            else:
                size_str = f"{size / 1024 / 1024:.1f} MB"
            self.file_size_label.configure(text=f"大小: {size_str}")
            self.install_btn.configure(state="normal")

    def install_apk(self):
        if not self.apk_path:
            return
        if not self.adb.is_connected():
            messagebox.showwarning("提示", "请先连接设备")
            return

        self.install_btn.configure(text="安装中...", state="disabled")
        self.select_btn.configure(state="disabled")
        self._log("开始安装...")

        def progress(msg):
            self.after(0, lambda: self._log(msg))

        def do_install():
            success, result = self.adb.install_apk(self.apk_path, callback=progress)
            self.after(0, lambda: self._install_done(success, result))

        threading.Thread(target=do_install, daemon=True).start()

    def _install_done(self, success, result):
        self.install_btn.configure(text="开始安装" if not success else "安装成功", state="normal")
        self.select_btn.configure(state="normal")
        if success:
            self._log("安装成功!")
            self.install_btn.configure(fg_color=COLORS["success"])
        else:
            self._log(f"安装失败: {result}")
            self.install_btn.configure(fg_color=COLORS["error"])

    def _log(self, msg):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"{msg}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def clear_log(self):
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def on_show(self):
        pass