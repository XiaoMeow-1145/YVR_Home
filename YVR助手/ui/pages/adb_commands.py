import customtkinter as ctk
from tkinter import messagebox
import threading
from ui.styles import COLORS, FONTS


class ADBCommandsPage(ctk.CTkFrame):
    """ADB 命令页面"""

    def __init__(self, master, adb_manager, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.adb = adb_manager
        self._command_history = []
        self._build_ui()

    def _build_ui(self):
        # 页面标题
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 20))

        ctk.CTkLabel(
            header, text="ADB 命令",
            font=FONTS["title"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        ctk.CTkLabel(
            header, text="执行自定义 ADB 命令与调试",
            font=FONTS["body_small"], text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(12, 0), pady=(8, 0))

        # 内容区域
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # 常用命令卡片
        quick_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=14)
        quick_card.pack(fill="x", padx=10, pady=(0, 15))

        quick_title = ctk.CTkFrame(quick_card, fg_color="transparent")
        quick_title.pack(fill="x", padx=20, pady=(16, 10))
        ctk.CTkLabel(
            quick_title, text="常用 ADB 命令",
            font=FONTS["heading"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        quick_content = ctk.CTkFrame(quick_card, fg_color="transparent")
        quick_content.pack(fill="x", padx=16, pady=(0, 12))

        commands = [
            ("查看已安装应用", "shell pm list packages"),
            ("查看前台应用", "shell dumpsys activity activities | grep mResumed"),
            ("获取屏幕分辨率", "shell wm size"),
            ("获取屏幕密度", "shell wm density"),
            ("查看进程列表", "shell ps"),
            ("查看电池信息", "shell dumpsys battery"),
            ("获取设备序列号", "get-serialno"),
            ("查看设备状态", "get-state"),
            ("截屏保存到设备", "shell screencap -p /sdcard/screenshot.png"),
            ("输入文本", "shell input text"),
            ("模拟按键 (返回)", "shell input keyevent 4"),
            ("模拟按键 (Home)", "shell input keyevent 3"),
            ("启动应用", "shell am start -n"),
            ("强制停止应用", "shell am force-stop"),
            ("清除应用数据", "shell pm clear"),
            ("卸载应用", "uninstall"),
        ]

        for label, cmd in commands:
            cmd_row = ctk.CTkFrame(quick_content, fg_color="transparent", height=36)
            cmd_row.pack(fill="x", pady=2)
            cmd_row.pack_propagate(False)

            ctk.CTkLabel(
                cmd_row, text=label,
                font=FONTS["body_small"], text_color=COLORS["text_secondary"],
                width=130, anchor="w",
            ).pack(side="left")

            ctk.CTkLabel(
                cmd_row, text=f"adb {cmd}",
                font=FONTS["mono"], text_color=COLORS["text_primary"],
                anchor="w",
            ).pack(side="left", fill="x", expand=True, padx=(8, 0))

            ctk.CTkButton(
                cmd_row, text="执行", font=FONTS["body_small"],
                fg_color=COLORS["bg_card_hover"], hover_color=COLORS["accent"],
                corner_radius=4, height=26, width=50,
                command=lambda c=cmd: self._run_quick_cmd(c),
            ).pack(side="right")

        # 自定义命令输入
        cmd_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=14)
        cmd_card.pack(fill="both", expand=True, padx=10)

        cmd_title = ctk.CTkFrame(cmd_card, fg_color="transparent")
        cmd_title.pack(fill="x", padx=20, pady=(16, 10))
        ctk.CTkLabel(
            cmd_title, text="自定义命令",
            font=FONTS["heading"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        # 输入区域
        input_frame = ctk.CTkFrame(cmd_card, fg_color="transparent")
        input_frame.pack(fill="x", padx=16, pady=(0, 10))

        self.cmd_entry = ctk.CTkEntry(
            input_frame, font=FONTS["mono"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
            corner_radius=8, height=38,
            border_width=1, border_color=COLORS["border"],
            placeholder_text="输入 ADB 命令 (不需要 adb -s 前缀)...",
        )
        self.cmd_entry.pack(side="left", fill="x", expand=True)
        self.cmd_entry.bind("<Return>", lambda e: self.execute_custom_cmd())

        self.exec_btn = ctk.CTkButton(
            input_frame, text="执行", font=FONTS["button"],
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            corner_radius=8, height=38, width=80,
            command=self.execute_custom_cmd,
        )
        self.exec_btn.pack(side="left", padx=(8, 0))

        self.clear_btn = ctk.CTkButton(
            input_frame, text="清空", font=FONTS["body_small"],
            fg_color="transparent", hover_color=COLORS["bg_card_hover"],
            text_color=COLORS["text_secondary"], corner_radius=6,
            height=38, width=60, command=self.clear_output,
        )
        self.clear_btn.pack(side="left", padx=(6, 0))

        # 输出区域
        self.output_text = ctk.CTkTextbox(
            cmd_card, font=FONTS["mono"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_secondary"],
            corner_radius=8, wrap="word",
            border_width=1, border_color=COLORS["border"],
        )
        self.output_text.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.output_text.configure(state="disabled")

    def _run_quick_cmd(self, cmd):
        if not self.adb.is_connected():
            messagebox.showwarning("提示", "请先连接设备")
            return
        self.cmd_entry.delete(0, "end")
        self.cmd_entry.insert(0, cmd)
        self.execute_custom_cmd()

    def execute_custom_cmd(self):
        if not self.adb.is_connected():
            messagebox.showwarning("提示", "请先连接设备")
            return
        cmd = self.cmd_entry.get().strip()
        if not cmd:
            return

        self.exec_btn.configure(text="执行中...", state="disabled")
        self._append_output(f"\n> adb {cmd}\n", COLORS["accent_light"])

        def do_exec():
            out, err = self.adb.execute_adb_command(cmd)
            self.after(0, lambda: self._on_result(out, err))

        threading.Thread(target=do_exec, daemon=True).start()

    def _on_result(self, out, err):
        self.exec_btn.configure(text="执行", state="normal")
        if out:
            self._append_output(out + "\n", COLORS["text_secondary"])
        if err:
            self._append_output(f"[错误] {err}\n", COLORS["error"])
        self._append_output("─" * 50 + "\n", COLORS["text_muted"])

    def _append_output(self, text, color):
        self.output_text.configure(state="normal")
        self.output_text.insert("end", text)
        self.output_text.see("end")
        self.output_text.configure(state="disabled")

    def clear_output(self):
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.configure(state="disabled")

    def on_show(self):
        pass