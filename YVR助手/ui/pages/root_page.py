import customtkinter as ctk
from tkinter import messagebox
import threading
from ui.styles import COLORS, FONTS


class RootPage(ctk.CTkFrame):
    """Root 管理页面"""

    def __init__(self, master, adb_manager, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.adb = adb_manager
        self._build_ui()

    def _build_ui(self):
        # 页面标题
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 20))

        ctk.CTkLabel(
            header, text="Root 管理",
            font=FONTS["title"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        ctk.CTkLabel(
            header, text="设备 Root 权限管理与检测",
            font=FONTS["body_small"], text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(12, 0), pady=(8, 0))

        # 内容区域
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Root 状态卡片
        status_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=14)
        status_card.pack(fill="x", padx=10, pady=(0, 15))

        status_title = ctk.CTkFrame(status_card, fg_color="transparent")
        status_title.pack(fill="x", padx=20, pady=(16, 10))
        ctk.CTkLabel(
            status_title, text="Root 状态",
            font=FONTS["heading"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        self.check_btn = ctk.CTkButton(
            status_title, text="检测 Root", font=FONTS["body_small"],
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            corner_radius=6, height=30, width=90,
            command=self.check_root,
        )
        self.check_btn.pack(side="right")

        status_content = ctk.CTkFrame(status_card, fg_color="transparent")
        status_content.pack(fill="x", padx=20, pady=(0, 20))

        self.root_indicator = ctk.CTkFrame(
            status_content, fg_color=COLORS["text_muted"],
            width=48, height=48, corner_radius=24,
        )
        self.root_indicator.pack(side="left", padx=(0, 16))

        self.root_indicator_label = ctk.CTkLabel(
            self.root_indicator, text="?",
            font=("Segoe UI Symbol", 20),
            text_color=COLORS["text_white"],
        )
        self.root_indicator_label.place(relx=0.5, rely=0.5, anchor="center")

        status_text = ctk.CTkFrame(status_content, fg_color="transparent")
        status_text.pack(side="left")

        self.root_status_label = ctk.CTkLabel(
            status_text, text="未检测",
            font=FONTS["subtitle"], text_color=COLORS["text_primary"],
            anchor="w",
        )
        self.root_status_label.pack(anchor="w")

        self.root_detail_label = ctk.CTkLabel(
            status_text, text="请点击检测 Root 按钮",
            font=FONTS["body_small"], text_color=COLORS["text_secondary"],
            anchor="w",
        )
        self.root_detail_label.pack(anchor="w", pady=(4, 0))

        # Root 功能卡片
        func_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=14)
        func_card.pack(fill="x", padx=10, pady=(0, 15))

        func_title = ctk.CTkFrame(func_card, fg_color="transparent")
        func_title.pack(fill="x", padx=20, pady=(16, 10))
        ctk.CTkLabel(
            func_title, text="Root 命令",
            font=FONTS["heading"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        func_content = ctk.CTkFrame(func_card, fg_color="transparent")
        func_content.pack(fill="x", padx=20, pady=(0, 16))

        cmds = [
            ("重启设备", "reboot"),
            ("重启到 Recovery", "reboot recovery"),
            ("重启到 Bootloader", "reboot bootloader"),
            ("重启系统界面", "pkill -f com.android.systemui"),
        ]

        for label, cmd in cmds:
            btn_row = ctk.CTkFrame(func_content, fg_color="transparent", height=42)
            btn_row.pack(fill="x", pady=3)
            btn_row.pack_propagate(False)

            ctk.CTkLabel(
                btn_row, text=label,
                font=FONTS["body"], text_color=COLORS["text_primary"],
            ).pack(side="left")

            ctk.CTkButton(
                btn_row, text="执行", font=FONTS["body_small"],
                fg_color=COLORS["bg_card_hover"], hover_color=COLORS["accent"],
                corner_radius=6, height=30, width=70,
                command=lambda c=cmd: self._execute_root_cmd(c),
            ).pack(side="right")

            ctk.CTkLabel(
                btn_row, text=cmd,
                font=FONTS["mono"], text_color=COLORS["text_muted"],
            ).pack(side="right", padx=(0, 12))

        # 自定义命令
        cmd_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=14)
        cmd_card.pack(fill="both", expand=True, padx=10)

        cmd_title = ctk.CTkFrame(cmd_card, fg_color="transparent")
        cmd_title.pack(fill="x", padx=20, pady=(16, 10))
        ctk.CTkLabel(
            cmd_title, text="自定义 Shell 命令",
            font=FONTS["heading"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        cmd_input_frame = ctk.CTkFrame(cmd_card, fg_color="transparent")
        cmd_input_frame.pack(fill="x", padx=16, pady=(0, 10))

        self.cmd_entry = ctk.CTkEntry(
            cmd_input_frame, font=FONTS["mono"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
            corner_radius=8, height=38,
            border_width=1, border_color=COLORS["border"],
            placeholder_text="输入 Shell 命令...",
        )
        self.cmd_entry.pack(side="left", fill="x", expand=True)

        self.exec_btn = ctk.CTkButton(
            cmd_input_frame, text="执行", font=FONTS["button"],
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            corner_radius=8, height=38, width=80,
            command=self.execute_custom_cmd,
        )
        self.exec_btn.pack(side="left", padx=(8, 0))

        self.use_root_var = ctk.BooleanVar(value=False)
        self.root_check = ctk.CTkCheckBox(
            cmd_input_frame, text="Root", variable=self.use_root_var,
            font=FONTS["body_small"], text_color=COLORS["text_secondary"],
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            checkmark_color=COLORS["text_white"], border_color=COLORS["border_light"],
            width=20, height=20,
        )
        self.root_check.pack(side="left", padx=(8, 0))

        # 输出
        self.output_text = ctk.CTkTextbox(
            cmd_card, font=FONTS["mono"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_secondary"],
            corner_radius=8, wrap="word",
            border_width=1, border_color=COLORS["border"],
        )
        self.output_text.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.output_text.configure(state="disabled")

    def check_root(self):
        if not self.adb.is_connected():
            messagebox.showwarning("提示", "请先连接设备")
            return

        self.check_btn.configure(text="检测中...", state="disabled")

        def do_check():
            out, err = self.adb.run_shell("su -c 'id'", root=False)
            has_root = True
            if out is None:
                out_alt, _ = self.adb.run_shell("which su", root=False)
                has_root = out_alt and "su" in out_alt and "not found" not in out_alt
            self.after(0, lambda: self._update_root_status(has_root))

        threading.Thread(target=do_check, daemon=True).start()

    def _update_root_status(self, has_root):
        self.check_btn.configure(text="检测 Root", state="normal")
        if has_root:
            self.root_indicator.configure(fg_color=COLORS["success"])
            self.root_indicator_label.configure(text="\u2713")
            self.root_status_label.configure(text="已 Root", text_color=COLORS["success"])
            self.root_detail_label.configure(text="设备已获得 Root 权限")
        else:
            self.root_indicator.configure(fg_color=COLORS["error"])
            self.root_indicator_label.configure(text="\u2717")
            self.root_status_label.configure(text="未 Root", text_color=COLORS["error"])
            self.root_detail_label.configure(text="设备未获取 Root 权限")

    def _execute_root_cmd(self, cmd):
        if not self.adb.is_connected():
            messagebox.showwarning("提示", "请先连接设备")
            return
        if not messagebox.askyesno("确认", f"确定要执行: {cmd} 吗？"):
            return
        threading.Thread(target=lambda: self._run_cmd(cmd, True), daemon=True).start()

    def execute_custom_cmd(self):
        cmd = self.cmd_entry.get().strip()
        if not cmd:
            return
        if not self.adb.is_connected():
            messagebox.showwarning("提示", "请先连接设备")
            return
        use_root = self.use_root_var.get()
        self.exec_btn.configure(text="执行中...", state="disabled")
        threading.Thread(target=lambda: self._run_cmd(cmd, use_root), daemon=True).start()

    def _run_cmd(self, cmd, root):
        out, err = self.adb.run_shell(cmd, root=root)
        self.after(0, lambda: self._show_output(out, err))

    def _show_output(self, out, err):
        self.exec_btn.configure(text="执行", state="normal")
        self.output_text.configure(state="normal")
        if out:
            self.output_text.insert("end", f"{out}\n")
        if err:
            self.output_text.insert("end", f"[错误] {err}\n")
        self.output_text.insert("end", "─" * 40 + "\n")
        self.output_text.see("end")
        self.output_text.configure(state="disabled")

    def on_show(self):
        pass