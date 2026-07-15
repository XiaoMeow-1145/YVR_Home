import customtkinter as ctk
from tkinter import messagebox
import threading
import os
from ui.styles import COLORS, FONTS


class VRCastPage(ctk.CTkFrame):
    """VR 投屏页面"""

    def __init__(self, master, adb_manager, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.adb = adb_manager
        self._screenshot_path = None
        self._build_ui()

    def _build_ui(self):
        # 页面标题
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 20))

        ctk.CTkLabel(
            header, text="VR 投屏",
            font=FONTS["title"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        ctk.CTkLabel(
            header, text="实时查看设备屏幕画面",
            font=FONTS["body_small"], text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(12, 0), pady=(8, 0))

        # 内容区域
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # 投屏预览区域
        preview_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=14)
        preview_card.pack(fill="both", expand=True, padx=10, pady=(0, 15))

        preview_title = ctk.CTkFrame(preview_card, fg_color="transparent")
        preview_title.pack(fill="x", padx=20, pady=(16, 10))
        ctk.CTkLabel(
            preview_title, text="屏幕预览",
            font=FONTS["heading"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        # 预览区域
        self.preview_frame = ctk.CTkFrame(
            preview_card, fg_color=COLORS["bg_input"],
            corner_radius=10, border_width=1, border_color=COLORS["border"],
        )
        self.preview_frame.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        self.preview_label = ctk.CTkLabel(
            self.preview_frame, text="点击下方按钮获取屏幕截图",
            font=FONTS["body"], text_color=COLORS["text_muted"],
        )
        self.preview_label.place(relx=0.5, rely=0.5, anchor="center")

        # 控制栏
        control_card = ctk.CTkFrame(content, fg_color=COLORS["bg_card"], corner_radius=14)
        control_card.pack(fill="x", padx=10)

        control_title = ctk.CTkFrame(control_card, fg_color="transparent")
        control_title.pack(fill="x", padx=20, pady=(16, 10))
        ctk.CTkLabel(
            control_title, text="投屏控制",
            font=FONTS["heading"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        control_content = ctk.CTkFrame(control_card, fg_color="transparent")
        control_content.pack(fill="x", padx=20, pady=(0, 16))

        btn_configs = [
            ("截取屏幕", "capture", COLORS["accent"]),
            ("保存截图", "save", COLORS["success"]),
            ("启动 scrcpy", "scrcpy", COLORS["info"]),
            ("录制屏幕", "record", COLORS["warning"]),
        ]

        for label, action, color in btn_configs:
            btn = ctk.CTkButton(
                control_content, text=label, font=FONTS["button"],
                fg_color=color, hover_color=COLORS["accent_hover"],
                corner_radius=8, height=38, width=120,
                command=lambda a=action: self._handle_action(a),
            )
            btn.pack(side="left", padx=(0, 10))

        # 投屏信息
        self.info_label = ctk.CTkLabel(
            control_content, text="",
            font=FONTS["body_small"], text_color=COLORS["text_secondary"],
        )
        self.info_label.pack(side="right", pady=(10, 0))

    def _handle_action(self, action):
        if not self.adb.is_connected():
            messagebox.showwarning("提示", "请先连接设备")
            return

        if action == "capture":
            self._capture_screen()
        elif action == "save":
            self._save_screenshot()
        elif action == "scrcpy":
            self._launch_scrcpy()
        elif action == "record":
            self._start_recording()

    def _capture_screen(self):
        self.info_label.configure(text="正在截屏...")

        def do_capture():
            path, err = self.adb.start_screen_capture()
            self.after(0, lambda: self._on_capture(path, err))

        threading.Thread(target=do_capture, daemon=True).start()

    def _on_capture(self, path, err):
        if err:
            self.info_label.configure(text=f"截屏失败: {err}")
            messagebox.showerror("错误", f"截屏失败: {err}")
            return

        self._screenshot_path = path
        self.info_label.configure(text="截屏成功")

        try:
            from PIL import Image
            img = Image.open(path)
            # 计算缩放比例以适应预览区域
            pw = self.preview_frame.winfo_width()
            ph = self.preview_frame.winfo_height()
            if pw > 50 and ph > 50:
                img.thumbnail((pw - 20, ph - 20), Image.LANCZOS)

            import customtkinter as ctk
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            self.preview_label.configure(image=ctk_img, text="")
        except Exception as e:
            self.info_label.configure(text=f"显示失败: {e}")

    def _save_screenshot(self):
        if not self._screenshot_path or not os.path.exists(self._screenshot_path):
            messagebox.showinfo("提示", "请先截取屏幕")
            return
        from tkinter import filedialog
        save_path = filedialog.asksaveasfilename(
            title="保存截图", defaultextension=".png",
            filetypes=[("PNG 图片", "*.png")],
        )
        if save_path:
            import shutil
            shutil.copy(self._screenshot_path, save_path)
            self.info_label.configure(text="截图已保存")
            messagebox.showinfo("提示", f"截图已保存到:\n{save_path}")

    def _launch_scrcpy(self):
        """尝试启动 scrcpy"""
        import subprocess
        import sys

        # 尝试查找 scrcpy
        scrcpy_paths = [
            "scrcpy",
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "scrcpy", "scrcpy.exe"),
        ]

        found = None
        for p in scrcpy_paths:
            try:
                result = subprocess.run(["where", p] if "\\" not in p else [p, "--version"],
                                        capture_output=True, shell=True,
                                        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
                if result.returncode == 0 or os.path.exists(p):
                    found = p
                    break
            except Exception:
                pass

        if not found:
            messagebox.showinfo(
                "提示",
                "未找到 scrcpy，请先安装 scrcpy。\n下载地址: https://github.com/Genymobile/scrcpy"
            )
            return

        self.info_label.configure(text="正在启动 scrcpy...")
        try:
            subprocess.Popen(
                [found, "-s", self.adb.get_device_serial()],
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            self.info_label.configure(text="scrcpy 已启动")
        except Exception as e:
            self.info_label.configure(text=f"启动失败: {e}")

    def _start_recording(self):
        """录制屏幕"""
        from tkinter import filedialog
        save_path = filedialog.asksaveasfilename(
            title="保存录屏文件", defaultextension=".mp4",
            filetypes=[("MP4 视频", "*.mp4")],
        )
        if not save_path:
            return

        self.info_label.configure(text="正在录制... (按 Ctrl+C 停止)")
        messagebox.showinfo(
            "提示",
            "屏幕录制将在后台运行。\n"
            "录制文件将保存到:\n" + save_path + "\n\n"
            "注意: 请使用其他方式停止录制\n"
            "或关闭此窗口。"
        )

        def do_record():
            import subprocess
            import sys
            cmd = [
                self.adb.get_adb_path(), "-s", self.adb.get_device_serial(),
                "shell", "screenrecord", "/sdcard/yvr_record.mp4"
            ]
            subprocess.run(cmd, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
            # 拉取到本地
            self.adb.pull_file("/sdcard/yvr_record.mp4", save_path)
            self.adb.delete_file("/sdcard/yvr_record.mp4")
            self.after(0, lambda: self.info_label.configure(text=f"录制完成: {save_path}"))

        threading.Thread(target=do_record, daemon=True).start()

    def on_show(self):
        pass