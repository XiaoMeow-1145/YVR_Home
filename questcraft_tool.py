import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk


class QuestCraftTool(tk.Tk):
    def __init__(self):
        super().__init__()

        # 窗口基础设置
        self.title("questcraft工具")
        self.geometry("440x600")
        self.resizable(False, False)
        self.overrideredirect(True)

        # Android 14 Material You 配色
        self.colors = {
            'bg': '#FEF7FF',
            'surface': '#FFFFFF',
            'primary': '#6750A4',
            'primary_container': '#EADDFF',
            'secondary_container': '#E8DEF8',
            'on_surface': '#1D1B20',
            'on_surface_variant': '#49454F',
            'outline': '#79747E',
            'error_container': '#F9DEDC',
            'error': '#B3261E',
        }

        # 圆角参数
        self.win_w = 440
        self.win_h = 600
        self.radius = 24
        self.transparent = '#ff00ff'

        # 构建圆角窗口与UI
        self._setup_rounded_window()
        self._create_title_bar()
        self._create_content()
        self._center_window()

    # ---------- 圆角窗口 ----------
    def _setup_rounded_window(self):
        """使用透明色 + 圆角背景图实现圆角窗口"""
        self.configure(bg=self.transparent)

        # 绘制圆角背景（RGBA）
        bg = Image.new('RGBA', (self.win_w, self.win_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(bg)
        draw.rounded_rectangle(
            [0, 0, self.win_w - 1, self.win_h - 1],
            radius=self.radius,
            fill=(254, 247, 255, 255)  # self.colors['bg']
        )

        self.bg_photo = ImageTk.PhotoImage(bg)
        self.bg_label = tk.Label(self, image=self.bg_photo, bg=self.transparent)
        self.bg_label.place(x=0, y=0)

        # 绑定拖动
        self.bg_label.bind("<Button-1>", self._start_move)
        self.bg_label.bind("<B1-Motion>", self._on_move)

        # 设置透明色（Linux X11 有效）
        try:
            self.wm_attributes('-transparentcolor', self.transparent)
        except Exception:
            pass

    # ---------- 标题栏 ----------
    def _create_title_bar(self):
        # 软件标题
        title = ctk.CTkLabel(
            self, text="questcraft工具",
            font=("Segoe UI", 13, "bold"),
            text_color=self.colors['on_surface'],
            fg_color=self.colors['bg'],
            bg_color=self.transparent,
        )
        title.place(x=20, y=12)
        self._bind_drag(title)

        # 圆形最小化按钮
        min_btn = ctk.CTkButton(
            self, text="−",
            width=28, height=28, corner_radius=14,
            fg_color=self.colors['secondary_container'],
            text_color=self.colors['on_surface'],
            hover_color=self.colors['primary_container'],
            font=("Segoe UI", 16),
            bg_color=self.colors['bg'],
            command=self.iconify
        )
        min_btn.place(x=370, y=10)

        # 圆形关闭按钮
        close_btn = ctk.CTkButton(
            self, text="×",
            width=28, height=28, corner_radius=14,
            fg_color=self.colors['error_container'],
            text_color=self.colors['error'],
            hover_color="#F2B8B5",
            font=("Segoe UI", 16),
            bg_color=self.colors['bg'],
            command=self.destroy
        )
        close_btn.place(x=404, y=10)

    # ---------- 主内容 ----------
    def _create_content(self):
        # 大标题 QuestCraft
        ctk.CTkLabel(
            self, text="QuestCraft",
            font=("Segoe UI", 32, "bold"),
            text_color=self.colors['primary'],
            fg_color=self.colors['bg'],
            bg_color=self.transparent,
        ).place(relx=0.5, y=84, anchor="center")

        # 副标题
        ctk.CTkLabel(
            self, text="工具箱",
            font=("Segoe UI", 16),
            text_color=self.colors['on_surface_variant'],
            fg_color=self.colors['bg'],
            bg_color=self.transparent,
        ).place(relx=0.5, y=124, anchor="center")

        # 功能卡片数据
        functions = [
            {
                'title': '补全游戏资源',
                'desc': '下载并补全游戏运行所需的核心资源文件',
                'cmd': self._complete_game_resources
            },
            {
                'title': '手动安装JRE',
                'desc': '安装 Java 运行环境（JRE），支持自定义路径',
                'cmd': self._install_jre
            },
            {
                'title': '补全模组资源',
                'desc': '一键下载并补全游戏所需的模组文件',
                'cmd': self._complete_mod_resources
            }
        ]

        y_base = 170
        for idx, func in enumerate(functions):
            self._create_card(func, y_base + idx * 108)

        # 版本号
        ctk.CTkLabel(
            self, text="v1.0.0",
            font=("Segoe UI", 10),
            text_color=self.colors['outline'],
            fg_color=self.colors['bg'],
            bg_color=self.transparent,
        ).place(relx=0.5, y=565, anchor="center")

    def _create_card(self, func, y_center):
        """Material 3 风格卡片：圆角、悬浮响应、左侧彩色指示条"""
        w, h = 380, 92

        # 卡片容器
        card = ctk.CTkFrame(
            self,
            fg_color=self.colors['surface'],
            corner_radius=20,
            width=w, height=h,
            bg_color=self.colors['bg'],
        )
        card.place(relx=0.5, y=y_center, anchor="center")

        # 可点击按钮（覆盖整张卡片）
        btn = ctk.CTkButton(
            card,
            text="",
            width=w, height=h,
            corner_radius=20,
            fg_color=self.colors['surface'],
            hover_color=self.colors['secondary_container'],
            command=func['cmd']
        )
        btn.place(x=0, y=0)

        # 左侧彩色指示条（Material 风格强调）
        indicator = ctk.CTkFrame(
            card,
            fg_color=self.colors['primary'],
            corner_radius=3,
            width=4, height=40,
        )
        indicator.place(x=16, y=26)

        # 标题
        title_lbl = ctk.CTkLabel(
            card,
            text=func['title'],
            font=("Segoe UI", 15, "bold"),
            text_color=self.colors['on_surface'],
            fg_color="transparent",
        )
        title_lbl.place(x=32, y=16)

        # 描述
        desc_lbl = ctk.CTkLabel(
            card,
            text=func['desc'],
            font=("Segoe UI", 11),
            text_color=self.colors['on_surface_variant'],
            fg_color="transparent",
        )
        desc_lbl.place(x=32, y=48)

    # ---------- 拖动支持 ----------
    def _bind_drag(self, widget):
        widget.bind("<Button-1>", self._start_move)
        widget.bind("<B1-Motion>", self._on_move)

    def _start_move(self, event):
        self._drag_x = event.x_root - self.winfo_x()
        self._drag_y = event.y_root - self.winfo_y()

    def _on_move(self, event):
        x = event.x_root - self._drag_x
        y = event.y_root - self._drag_y
        self.geometry(f"+{x}+{y}")

    def _center_window(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (self.win_w // 2)
        y = (self.winfo_screenheight() // 2) - (self.win_h // 2)
        self.geometry(f"{self.win_w}x{self.win_h}+{x}+{y}")

    # ---------- 功能回调 ----------
    def _complete_game_resources(self):
        self._show_toast("开始补全游戏资源...")
        print("[功能] 补全游戏资源")

    def _install_jre(self):
        self._show_toast("打开 JRE 安装向导...")
        print("[功能] 手动安装JRE")

    def _complete_mod_resources(self):
        self._show_toast("开始补全模组资源...")
        print("[功能] 补全模组资源")

    def _show_toast(self, message):
        """底部 Snackbar 提示"""
        toast = ctk.CTkFrame(
            self,
            fg_color="#322F35",
            corner_radius=8,
            width=360, height=40,
            bg_color=self.transparent,
        )
        toast.place(relx=0.5, y=540, anchor="center")

        ctk.CTkLabel(
            toast,
            text=message,
            font=("Segoe UI", 12),
            text_color="#F5EFF7",
            fg_color="transparent",
        ).place(relx=0.5, rely=0.5, anchor="center")

        self.after(2000, toast.destroy)


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    app = QuestCraftTool()
    app.mainloop()
