import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import os
from ui.styles import COLORS, FONTS


class FileManagerPage(ctk.CTkFrame):
    """文件管理页面"""

    def __init__(self, master, adb_manager, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.adb = adb_manager
        self.current_path = "/sdcard/"
        self.files = []
        self._build_ui()

    def _build_ui(self):
        # 页面标题
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 20))

        ctk.CTkLabel(
            header, text="文件管理",
            font=FONTS["title"], text_color=COLORS["text_primary"],
        ).pack(side="left")

        ctk.CTkLabel(
            header, text="管理设备上的文件",
            font=FONTS["body_small"], text_color=COLORS["text_secondary"],
        ).pack(side="left", padx=(12, 0), pady=(8, 0))

        # 路径导航栏
        nav_bar = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=10)
        nav_bar.pack(fill="x", padx=20, pady=(0, 10))

        nav_inner = ctk.CTkFrame(nav_bar, fg_color="transparent")
        nav_inner.pack(fill="x", padx=12, pady=8)

        self.back_btn = ctk.CTkButton(
            nav_inner, text="\u2190", font=("Segoe UI Symbol", 14),
            fg_color=COLORS["bg_card_hover"], hover_color=COLORS["accent"],
            corner_radius=6, height=30, width=36,
            command=self.go_back,
        )
        self.back_btn.pack(side="left")

        self.home_btn = ctk.CTkButton(
            nav_inner, text="\u2302", font=("Segoe UI Symbol", 14),
            fg_color=COLORS["bg_card_hover"], hover_color=COLORS["accent"],
            corner_radius=6, height=30, width=36,
            command=self.go_home,
        )
        self.home_btn.pack(side="left", padx=(6, 0))

        self.path_label = ctk.CTkLabel(
            nav_inner, text=self.current_path,
            font=FONTS["mono"], text_color=COLORS["text_secondary"],
            anchor="w",
        )
        self.path_label.pack(side="left", fill="x", expand=True, padx=(12, 0))

        self.refresh_btn = ctk.CTkButton(
            nav_inner, text="刷新", font=FONTS["body_small"],
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            corner_radius=6, height=30, width=60,
            command=self.refresh_files,
        )
        self.refresh_btn.pack(side="right")

        # 操作按钮栏
        action_bar = ctk.CTkFrame(self, fg_color="transparent")
        action_bar.pack(fill="x", padx=20, pady=(0, 10))

        self.upload_btn = ctk.CTkButton(
            action_bar, text="上传文件", font=FONTS["body_small"],
            fg_color=COLORS["bg_card"], hover_color=COLORS["accent_hover"],
            corner_radius=6, height=30, border_width=1, border_color=COLORS["border_light"],
            command=self.upload_file,
        )
        self.upload_btn.pack(side="left")

        self.download_btn = ctk.CTkButton(
            action_bar, text="下载选中", font=FONTS["body_small"],
            fg_color=COLORS["bg_card"], hover_color=COLORS["accent_hover"],
            corner_radius=6, height=30, border_width=1, border_color=COLORS["border_light"],
            command=self.download_file,
        )
        self.download_btn.pack(side="left", padx=(8, 0))

        self.delete_btn = ctk.CTkButton(
            action_bar, text="删除", font=FONTS["body_small"],
            fg_color=COLORS["error_bg"], hover_color=COLORS["error"],
            corner_radius=6, height=30, border_width=1, border_color=COLORS["error"],
            text_color=COLORS["error"],
            command=self.delete_file,
        )
        self.delete_btn.pack(side="right")

        self.new_folder_btn = ctk.CTkButton(
            action_bar, text="新建文件夹", font=FONTS["body_small"],
            fg_color=COLORS["bg_card"], hover_color=COLORS["accent_hover"],
            corner_radius=6, height=30, border_width=1, border_color=COLORS["border_light"],
            command=self.new_folder,
        )
        self.new_folder_btn.pack(side="right", padx=(0, 8))

        # 文件列表
        self.file_list = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["bg_card"], corner_radius=14,
            scrollbar_fg_color=COLORS["border"],
            scrollbar_button_color=COLORS["border_light"],
            scrollbar_button_hover_color=COLORS["accent"],
        )
        self.file_list.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def refresh_files(self):
        if not self.adb.is_connected():
            self._show_empty("设备未连接")
            return

        self.refresh_btn.configure(text="加载中...", state="disabled")
        self.path_label.configure(text=self.current_path)

        def do_refresh():
            files, err = self.adb.list_files(self.current_path)
            self.after(0, lambda: self._update_list(files, err))

        threading.Thread(target=do_refresh, daemon=True).start()

    def _update_list(self, files, err):
        self.refresh_btn.configure(text="刷新", state="normal")
        self.files = files

        for w in self.file_list.winfo_children():
            w.destroy()

        if err:
            self._show_empty(f"错误: {err}")
            return

        if not files:
            self._show_empty("此目录为空")
            return

        # 排序: 目录在前
        dirs = [f for f in files if f["is_dir"]]
        file_items = [f for f in files if not f["is_dir"]]
        sorted_files = dirs + file_items

        for f in sorted_files:
            self._create_file_row(f)

    def _create_file_row(self, file_info):
        row = ctk.CTkFrame(self.file_list, fg_color="transparent", height=38)
        row.pack(fill="x", padx=8, pady=1)
        row.pack_propagate(False)

        # 图标
        icon = "\U0001F4C1" if file_info["is_dir"] else "\U0001F4C4"
        icon_label = ctk.CTkLabel(
            row, text=icon,
            font=("Segoe UI Emoji", 14),
            text_color=COLORS["accent_light"] if file_info["is_dir"] else COLORS["text_secondary"],
            width=28,
        )
        icon_label.pack(side="left")

        # 文件名
        name_label = ctk.CTkLabel(
            row, text=file_info["name"],
            font=FONTS["body"], text_color=COLORS["text_primary"],
            anchor="w",
        )
        name_label.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # 大小
        if not file_info["is_dir"]:
            size = file_info.get("size", "")
            if size and size.isdigit():
                s = int(size)
                if s < 1024:
                    size_str = f"{s} B"
                elif s < 1024 * 1024:
                    size_str = f"{s / 1024:.1f} KB"
                else:
                    size_str = f"{s / 1024 / 1024:.1f} MB"
            else:
                size_str = size
            ctk.CTkLabel(
                row, text=size_str,
                font=FONTS["body_small"], text_color=COLORS["text_muted"],
                width=80,
            ).pack(side="right")

        # 绑定事件
        for widget in [row, icon_label, name_label]:
            widget.bind("<Enter>", lambda e, r=row: r.configure(fg_color=COLORS["bg_card_hover"]))
            widget.bind("<Leave>", lambda e, r=row: r.configure(fg_color="transparent"))
            if file_info["is_dir"]:
                widget.bind("<Double-Button-1>", lambda e, p=file_info["full_path"]: self._enter_dir(p))
            else:
                widget.bind("<Button-1>", lambda e, f=file_info: self._select_file(f))

    def _enter_dir(self, path):
        self.current_path = path
        self.refresh_files()

    def _select_file(self, file_info):
        self._selected_file = file_info

    def go_back(self):
        if self.current_path == "/":
            return
        parent = os.path.dirname(self.current_path.rstrip("/"))
        if not parent:
            parent = "/"
        self.current_path = parent
        self.refresh_files()

    def go_home(self):
        self.current_path = "/sdcard/"
        self.refresh_files()

    def upload_file(self):
        if not self.adb.is_connected():
            messagebox.showwarning("提示", "请先连接设备")
            return
        path = filedialog.askopenfilename(title="选择要上传的文件")
        if path:
            remote = self.current_path.rstrip("/") + "/" + os.path.basename(path)
            threading.Thread(target=lambda: self._do_push(path, remote), daemon=True).start()

    def _do_push(self, local, remote):
        success, msg = self.adb.push_file(local, remote)
        self.after(0, lambda: self._operation_done(success, msg))

    def download_file(self):
        if not self.adb.is_connected():
            messagebox.showwarning("提示", "请先连接设备")
            return
        selected = getattr(self, "_selected_file", None)
        if not selected:
            messagebox.showinfo("提示", "请先点击选择一个文件")
            return
        if selected["is_dir"]:
            messagebox.showinfo("提示", "暂不支持下载文件夹")
            return
        local = filedialog.asksaveasfilename(
            title="保存到", initialfile=selected["name"],
        )
        if local:
            threading.Thread(target=lambda: self._do_pull(selected["full_path"], local), daemon=True).start()

    def _do_pull(self, remote, local):
        success, msg = self.adb.pull_file(remote, local)
        self.after(0, lambda: self._operation_done(success, msg))

    def delete_file(self):
        if not self.adb.is_connected():
            messagebox.showwarning("提示", "请先连接设备")
            return
        selected = getattr(self, "_selected_file", None)
        if not selected:
            messagebox.showinfo("提示", "请先点击选择一个文件")
            return
        if not messagebox.askyesno("确认删除", f"确定要删除 {selected['name']} 吗？"):
            return
        threading.Thread(target=lambda: self._do_delete(selected["full_path"]), daemon=True).start()

    def _do_delete(self, path):
        success, msg = self.adb.delete_file(path)
        self.after(0, lambda: self._operation_done(success, msg))

    def new_folder(self):
        if not self.adb.is_connected():
            messagebox.showwarning("提示", "请先连接设备")
            return
        dialog = ctk.CTkInputDialog(text="输入文件夹名称:", title="新建文件夹")
        name = dialog.get_input()
        if name:
            remote = self.current_path.rstrip("/") + "/" + name
            threading.Thread(target=lambda: self._do_mkdir(remote), daemon=True).start()

    def _do_mkdir(self, path):
        out, err = self.adb.run_shell(f"mkdir -p '{path}'")
        if err:
            self.after(0, lambda: self._operation_done(False, err))
        else:
            self.after(0, lambda: self._operation_done(True, "创建成功"))

    def _operation_done(self, success, msg):
        if success:
            self.refresh_files()
        else:
            messagebox.showerror("错误", msg)

    def _show_empty(self, text):
        for w in self.file_list.winfo_children():
            w.destroy()
        ctk.CTkLabel(
            self.file_list, text=text,
            font=FONTS["body"], text_color=COLORS["text_muted"],
        ).pack(expand=True, pady=40)

    def on_show(self):
        self.refresh_files()