#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quest 3 / 3S 临时 ROOT 一键提权工具
=====================================
流程：
  1. 点击「一键提权」→ adb reboot 触发设备重启
  2. 等待设备重启完成、adb 重新连上的那一刻
  3. 立刻执行三条命令：
        adb push preload        /data/local/tmp/
        adb push ionstack.conf  /data/local/tmp/
        adb shell chmod +x /data/local/tmp/preload
  4. 执行：adb shell /data/local/tmp/preload
  5. 若执行中途设备重启 → 回到第 2 步重新来过
  6. 最后一条命令输出出现「#」即代表提权成功

依赖：customtkinter（pip install customtkinter）
外部程序：adb（需在 PATH 或在界面里指定路径）
文件：preload、ionstack.conf 需与本程序放在同一目录
"""

import os
import re
import sys
import time
import queue
import threading
import subprocess
from datetime import datetime

import tkinter as tk
from tkinter import filedialog, messagebox

try:
    import customtkinter as ctk
except ImportError:
    print("请先安装 customtkinter： pip install customtkinter")
    sys.exit(1)


# ====================================================================
# 配置区
# ====================================================================
APP_NAME = "Quest 3 / 3S 临时 ROOT 工具"
APP_VERSION = "v1.0"

PRELOAD_FILE = "preload"          # 本地文件名
IONSTACK_CONF = "ionstack.conf"   # 本地文件名
REMOTE_DIR = "/data/local/tmp/"
REMOTE_PRELOAD = "/data/local/tmp/preload"

DEFAULT_ADB = "adb"                       # adb 命令或完整路径
DEVICE_WAIT_TIMEOUT = 600                 # 等待设备重启回连的超时（秒）
MAX_ROUNDS = 15                           # 最大重试轮数
POLL_INTERVAL = 1.0                       # 设备状态轮询间隔（秒）
PTY_MODE = True                           # 是否强制分配 PTY（让 # 提示符可见）

# 主题色（GitHub Dark 风格）
C_BG       = "#0d1117"
C_PANEL    = "#161b22"
C_PANEL2   = "#1c2330"
C_BORDER   = "#30363d"
C_ACCENT   = "#58a6ff"
C_SUCCESS  = "#3fb950"
C_ERROR    = "#f85149"
C_WARNING  = "#d29922"
C_INFO     = "#39c5cf"
C_MUTED    = "#8b949e"
C_TEXT     = "#c9d1d9"
C_TERM_BG  = "#010409"
C_TERM_FG  = "#c9d1d9"


# ====================================================================
# 终端显示组件
# ====================================================================
class TerminalView(ctk.CTkFrame):
    """带彩色输出、时间戳、自动滚动的终端风格文本框。"""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color=C_TERM_BG, corner_radius=10, border_width=1,
                       border_color=C_BORDER)

        # 顶部标题条
        bar = ctk.CTkFrame(self, fg_color="#0a0e14", height=30, corner_radius=0)
        bar.pack(fill="x", side="top")
        dots = [("●", "#ff5f56"), ("●", "#ffbd2e"), ("●", "#27c93f")]
        for txt, col in dots:
            ctk.CTkLabel(bar, text=txt, text_color=col,
                         font=("Consolas", 12)).pack(side="left", padx=(8, 4), pady=4)
        ctk.CTkLabel(bar, text="quest3 @ root — adb shell",
                     text_color=C_MUTED, font=("Consolas", 11)).pack(side="left", padx=6)

        # 文本区
        text_frame = ctk.CTkFrame(self, fg_color=C_TERM_BG, corner_radius=0)
        text_frame.pack(fill="both", expand=True, padx=1, pady=1)

        self.text = tk.Text(
            text_frame,
            bg=C_TERM_BG, fg=C_TERM_FG, insertbackground=C_TERM_FG,
            font=("Consolas", 12), wrap="word", relief="flat",
            padx=14, pady=12, state="disabled",
            selectbackground="#264f78", borderwidth=0,
            highlightthickness=0,
        )
        self.scroll = ctk.CTkScrollbar(text_frame, command=self.text.yview,
                                       button_color=C_BORDER, button_hover_color=C_MUTED)
        self.scroll.pack(side="right", fill="y")
        self.text.pack(side="left", fill="both", expand=True)
        self.text.configure(yscrollcommand=self.scroll.set)

        # 颜色 tag
        self.text.tag_config("info",    foreground=C_INFO)
        self.text.tag_config("success", foreground=C_SUCCESS)
        self.text.tag_config("error",   foreground=C_ERROR)
        self.text.tag_config("warning", foreground=C_WARNING)
        self.text.tag_config("accent",  foreground=C_ACCENT)
        self.text.tag_config("muted",   foreground=C_MUTED)
        self.text.tag_config("text",    foreground=C_TEXT)
        self.text.tag_config("prompt",  foreground=C_ACCENT,
                             font=("Consolas", 12, "bold"))
        self.text.tag_config("ts",      foreground="#484f58")

    def write(self, msg, tag="text"):
        """写一行带时间戳的彩色日志。"""
        ts = datetime.now().strftime("%H:%M:%S")
        self.text.configure(state="normal")
        # 时间戳
        self.text.insert("end", f"{ts} ", "ts")
        # 内容（按 tag 上色）
        if msg == "":
            self.text.insert("end", "\n", tag)
        else:
            self.text.insert("end", msg + "\n", tag)
        self.text.configure(state="disabled")
        self.text.see("end")

    def write_raw(self, msg, tag="text"):
        """写一段原始文本（不带时间戳），按行着色。"""
        self.text.configure(state="normal")
        for line in msg.splitlines() or [""]:
            self.text.insert("end", line + "\n", tag)
        self.text.configure(state="disabled")
        self.text.see("end")

    def clear(self):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.configure(state="disabled")


# ====================================================================
# ADB 工作线程
# ====================================================================
class RootWorker(threading.Thread):
    """后台执行提权流程，通过 queue 把日志/状态回传给 UI。"""

    def __init__(self, adb_path, msg_q, stop_event):
        super().__init__(daemon=True)
        self.adb = adb_path
        self.q = msg_q
        self.stop = stop_event

    # ---------- 工具方法 ----------
    def log(self, msg, tag="text"):
        self.q.put(("log", msg, tag))

    def set_status(self, status):
        self.q.put(("status", status))

        # status: idle / running / waiting / pushing / running_preload / success / error

    def set_step(self, step):
        self.q.put(("step", step))

    def adb(self, args, timeout=30):
        """执行 adb 命令，返回 (rc, stdout, stderr)。"""
        try:
            r = subprocess.run([self.adb] + args,
                               capture_output=True, text=True,
                               timeout=timeout, creationflags=_no_window())
            return r.returncode, r.stdout, r.stderr
        except subprocess.TimeoutExpired:
            return -1, "", "TIMEOUT"
        except FileNotFoundError:
            return -2, "", "ADB_NOT_FOUND"
        except Exception as e:
            return -3, "", str(e)

    def device_online(self):
        rc, out, _ = self.adb(["get-state"], timeout=5)
        return rc == 0 and out.strip() == "device"

    def wait_for_device(self, timeout=DEVICE_WAIT_TIMEOUT):
        """等待设备重启后重新连上 adb。"""
        self.log("等待设备重启并重新连接 adb ...", "info")
        self.set_step("等待设备重连 ...")
        self.set_status("waiting")
        start = time.time()
        notified_offline = False
        while not self.stop.is_set() and time.time() - start < timeout:
            if self.device_online():
                self.log("设备已连接！", "success")
                return True
            if not notified_offline:
                self.log("设备已离线（重启中）...", "muted")
                notified_offline = True
            time.sleep(POLL_INTERVAL)
        return False

    def push_and_chmod(self):
        """推送 preload / ionstack.conf 并赋可执行权限。"""
        self.set_step("推送文件 → /data/local/tmp/")
        self.set_status("pushing")

        self.log("adb push preload → /data/local/tmp/", "accent")
        rc, out, err = self.adb(["push", PRELOAD_FILE, REMOTE_DIR], timeout=120)
        if rc != 0:
            self.log(f"  推送 preload 失败: {_err(err)}", "error")
            return False
        if out.strip():
            self.log("  " + out.strip(), "muted")

        self.log("adb push ionstack.conf → /data/local/tmp/", "accent")
        rc, out, err = self.adb(["push", IONSTACK_CONF, REMOTE_DIR], timeout=120)
        if rc != 0:
            self.log(f"  推送 ionstack.conf 失败: {_err(err)}", "error")
            return False
        if out.strip():
            self.log("  " + out.strip(), "muted")

        self.log("adb shell chmod +x /data/local/tmp/preload", "accent")
        rc, out, err = self.adb(["shell", "chmod", "+x", REMOTE_PRELOAD], timeout=30)
        if rc != 0:
            self.log(f"  chmod 失败: {_err(err)}", "error")
            return False

        self.log("文件就绪 ✔", "success")
        return True

    def run_preload(self):
        """执行 preload，监听输出中的 # 与设备断开（重启）。
        返回: (got_root: bool, rebooted: bool)

        实现要点：
          - 用独立线程读取 stdout，避免阻塞主循环（跨平台）。
          - shell 的 # 提示符通常不带换行，readline 会阻塞；因此在
            “一段时间没有输出”时主动向 stdin 写一个换行，让 shell
            回显提示符，从而能被 readline 读到。
        """
        self.set_step("执行 /data/local/tmp/preload")
        self.set_status("running_preload")
        self.log("adb shell /data/local/tmp/preload", "accent")

        cmd = [self.adb, "shell"]
        if PTY_MODE:
            cmd += ["-t", "-t"]           # 强制 PTY，让 # 提示符可见
        cmd += [REMOTE_PRELOAD]

        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.PIPE,
                text=True, bufsize=1,
                creationflags=_no_window(),
            )
        except Exception as e:
            self.log(f"  启动 preload 失败: {e}", "error")
            return False, False

        out_q = queue.Queue()
        _EOF = object()

        def _reader():
            try:
                for line in iter(proc.stdout.readline, ''):
                    out_q.put(line)
            except Exception:
                pass
            finally:
                out_q.put(_EOF)

        threading.Thread(target=_reader, daemon=True).start()

        got_root = False
        rebooted = False
        eof = False
        last_online_check = time.time()
        last_probe = time.time()
        probe_count = 0

        while not self.stop.is_set() and not eof:
            try:
                item = out_q.get(timeout=0.2)
            except queue.Empty:
                # 这一拍没有数据：检查设备是否还在 + 探测提示符
                if time.time() - last_online_check > 2.0:
                    last_online_check = time.time()
                    if not self.device_online():
                        self.log("设备已断开（执行中重启）", "warning")
                        rebooted = True
                        break
                # 长时间无输出时，发一个换行让 shell 回显 # 提示符
                if (time.time() - last_probe > 1.5) and probe_count < 8:
                    last_probe = time.time()
                    probe_count += 1
                    try:
                        proc.stdin.write("\n")
                        proc.stdin.flush()
                    except Exception:
                        pass
                continue

            if item is _EOF:
                eof = True
                break

            line = item.rstrip("\r\n")
            if line.strip():
                self.log(line, "muted")
            if _is_root_prompt(line):
                got_root = True
                self.log("检测到 # 提权成功！", "success")
                break

        # 收尾：若已拿到 root，向 shell 发 exit 优雅退出；否则强终止
        try:
            if proc.poll() is None:
                if got_root:
                    try:
                        proc.stdin.write("exit\n")
                        proc.stdin.flush()
                    except Exception:
                        pass
                    try:
                        proc.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                else:
                    proc.terminate()
                    try:
                        proc.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        proc.kill()
        except Exception:
            pass

        return got_root, rebooted

    # ---------- 主流程 ----------
    def run(self):
        self.set_status("running")
        self.log("=" * 56, "info")
        self.log(" Quest 3 / 3S 临时 ROOT 提权流程开始", "info")
        self.log("=" * 56, "info")

        # 1. 检查 adb
        rc, out, _ = self.adb(["version"])
        if rc == -2:
            self.log("未找到 adb！请在右上角设置正确的 adb 路径。", "error")
            self.set_status("error")
            return
        if rc == 0 and out.strip():
            self.log(out.strip().splitlines()[0], "muted")

        # 2. 检查本地文件
        base = os.path.dirname(os.path.abspath(__file__))
        for f in (PRELOAD_FILE, IONSTACK_CONF):
            p = os.path.join(base, f)
            if not os.path.exists(p):
                # 也允许相对当前工作目录
                if not os.path.exists(f):
                    self.log(f"缺少文件: {f}（请放在程序同目录）", "error")
                    self.set_status("error")
                    return
        self.log("本地文件检查通过 (preload / ionstack.conf)", "success")

        # 3. 初始设备检查
        if not self.device_online():
            self.log("未检测到在线设备，请先连接 Quest 并开启 USB 调试。", "error")
            self.set_status("error")
            return
        self.log("已检测到在线设备", "success")

        # 4. 主循环
        for rnd in range(1, MAX_ROUNDS + 1):
            if self.stop.is_set():
                self.log("用户已停止流程。", "warning")
                break

            self.log("", "text")
            self.log(f"━━━ 第 {rnd} 轮 ━━━", "info")

            # 第一轮：触发 adb reboot；后续轮：设备已在重启中，直接等
            if rnd == 1:
                self.set_step("触发提权重启 (adb reboot)")
                self.log("触发提权 → adb reboot", "accent")
                # 非阻塞发送 reboot（设备会立刻断开）
                subprocess.Popen([self.adb, "reboot"],
                                 stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL,
                                 creationflags=_no_window())
                # 给设备一点时间开始重启
                time.sleep(2)

            # 等待设备重连
            if not self.wait_for_device():
                self.log("等待设备超时，流程终止。", "error")
                self.set_status("error")
                return
            if self.stop.is_set():
                break

            # 推送 + chmod
            if not self.push_and_chmod():
                self.log("文件推送失败，2 秒后重试本轮 ...", "warning")
                time.sleep(2)
                continue

            if self.stop.is_set():
                break

            # 执行 preload
            got_root, rebooted = self.run_preload()

            if got_root:
                self.log("", "success")
                self.log("╔══════════════════════════════════════════╗", "success")
                self.log("║   ✓  ROOT 提权成功！当前 shell 已是 #    ║", "success")
                self.log("╚══════════════════════════════════════════╝", "success")
                self.log("提示：此时可另开 adb shell 验证 id（uid=0 即 root）", "info")
                self.set_status("success")
                return

            if self.stop.is_set():
                break

            if rebooted:
                self.log("执行期间设备重启，重新推送并执行 ...", "warning")
                continue

            # 既没成功也没重启：可能 preload 正常退出但没出 #
            self.log("本轮未检测到 #，1.5 秒后重试 ...", "warning")
            time.sleep(1.5)

        if not self.stop.is_set():
            self.log(f"已达到最大重试轮数 ({MAX_ROUNDS})，仍未检测到 #。", "error")
            self.set_status("error")
        self.set_step("空闲")


# ====================================================================
# 辅助函数
# ====================================================================
def _no_window():
    """Windows 下隐藏子进程控制台窗口；其它平台无作用。"""
    if sys.platform.startswith("win"):
        return 0x08000000  # CREATE_NO_WINDOW
    return 0


def _err(s):
    return (s or "").strip() or "未知错误"


def _is_root_prompt(line):
    """判断一行是否为 root shell 的 # 提示符。
    规则较宽松：行末为 # （可带空格），且不是明显的内容注释。
    """
    s = line.rstrip()
    if not s:
        return False
    # 形如  #   /  root@xxx:/ #  /  # $
    if re.search(r'#\s*$', s) and len(s.strip()) < 60:
        return True
    if s.strip() in ("#", "# ", "$#"):
        return True
    return False


# ====================================================================
# 主窗口
# ====================================================================
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.geometry("980x680")
        self.minsize(860, 560)
        self.title(f"{APP_NAME} {APP_VERSION}")
        self.configure(fg_color=C_BG)

        self.adb_path = ctk.StringVar(value=DEFAULT_ADB)
        self.status = "idle"          # idle/running/waiting/pushing/running_preload/success/error
        self.step_text = "空闲"
        self.worker = None
        self.stop_event = threading.Event()
        self.msg_q = queue.Queue()

        self._build_ui()
        self._poll_queue()

    # ---------- UI 构建 ----------
    def _build_ui(self):
        # 顶部标题栏
        header = ctk.CTkFrame(self, fg_color=C_PANEL, height=64, corner_radius=0)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        title = ctk.CTkLabel(header, text="⚡  Quest 3 / 3S 临时 ROOT",
                             font=("Segoe UI", 20, "bold"), text_color=C_TEXT)
        title.pack(side="left", padx=(20, 0), pady=10)
        ctk.CTkLabel(header, text=APP_VERSION, text_color=C_MUTED,
                     font=("Segoe UI", 11)).pack(side="left", padx=(8, 0), pady=10)

        # 状态指示灯
        self.status_dot = ctk.CTkLabel(header, text="●", text_color=C_MUTED,
                                       font=("Segoe UI", 16))
        self.status_dot.pack(side="right", padx=(0, 6))
        self.status_label = ctk.CTkLabel(header, text="空闲",
                                         text_color=C_MUTED, font=("Segoe UI", 12, "bold"))
        self.status_label.pack(side="right", padx=(0, 16))

        # 工具栏
        toolbar = ctk.CTkFrame(self, fg_color=C_BG, corner_radius=0, height=52)
        toolbar.pack(fill="x", side="top", padx=14, pady=(10, 4))

        ctk.CTkLabel(toolbar, text="adb 路径:", text_color=C_MUTED,
                     font=("Segoe UI", 12)).pack(side="left", padx=(6, 4))
        self.adb_entry = ctk.CTkEntry(toolbar, textvariable=self.adb_path,
                                      width=240, fg_color=C_PANEL,
                                      border_color=C_BORDER, text_color=C_TEXT)
        self.adb_entry.pack(side="left", padx=4)
        ctk.CTkButton(toolbar, text="浏览...", width=72, height=30,
                      fg_color=C_PANEL2, hover_color=C_BORDER,
                      border_color=C_BORDER, border_width=1, text_color=C_TEXT,
                      command=self._browse_adb).pack(side="left", padx=4)

        # 主按钮
        self.btn_start = ctk.CTkButton(
            toolbar, text="一键提权 ROOT", width=170, height=34,
            font=("Segoe UI", 13, "bold"),
            fg_color=C_ACCENT, hover_color="#3a8ee6", text_color="#0d1117",
            command=self._on_start,
        )
        self.btn_start.pack(side="left", padx=(14, 6))
        self.btn_stop = ctk.CTkButton(
            toolbar, text="停止", width=80, height=34,
            font=("Segoe UI", 12, "bold"),
            fg_color=C_PANEL2, hover_color="#3a2d2d",
            border_color=C_ERROR, border_width=1, text_color=C_ERROR,
            command=self._on_stop, state="disabled",
        )
        self.btn_stop.pack(side="left", padx=4)

        self.btn_clear = ctk.CTkButton(
            toolbar, text="清屏", width=72, height=34,
            fg_color=C_PANEL2, hover_color=C_BORDER,
            border_color=C_BORDER, border_width=1, text_color=C_TEXT,
            command=lambda: self.term.clear(),
        )
        self.btn_clear.pack(side="right", padx=4)
        self.btn_save = ctk.CTkButton(
            toolbar, text="保存日志", width=92, height=34,
            fg_color=C_PANEL2, hover_color=C_BORDER,
            border_color=C_BORDER, border_width=1, text_color=C_TEXT,
            command=self._save_log,
        )
        self.btn_save.pack(side="right", padx=4)

        # 文件检查面板
        info = ctk.CTkFrame(self, fg_color=C_PANEL, corner_radius=10,
                            border_width=1, border_color=C_BORDER)
        info.pack(fill="x", side="top", padx=14, pady=(4, 8))
        self.file_labels = {}
        row = ctk.CTkFrame(info, fg_color=C_PANEL)
        row.pack(fill="x", padx=12, pady=8)
        for f in (PRELOAD_FILE, IONSTACK_CONF):
            ctk.CTkLabel(row, text=f"  {f}", text_color=C_TEXT,
                         font=("Consolas", 11)).pack(side="left", padx=(4, 6))
            lab = ctk.CTkLabel(row, text="● 检查中", text_color=C_MUTED,
                               font=("Segoe UI", 11, "bold"))
            lab.pack(side="left", padx=(0, 18))
            self.file_labels[f] = lab
        ctk.CTkButton(row, text="刷新", width=64, height=26,
                      fg_color=C_PANEL2, hover_color=C_BORDER,
                      border_color=C_BORDER, border_width=1, text_color=C_TEXT,
                      command=self._check_files).pack(side="right")

        # 终端
        self.term = TerminalView(self)
        self.term.pack(fill="both", expand=True, padx=14, pady=(0, 6))

        # 底部状态条
        footer = ctk.CTkFrame(self, fg_color=C_PANEL, height=30, corner_radius=0)
        footer.pack(fill="x", side="bottom")
        self.step_label = ctk.CTkLabel(footer, text=self.step_text,
                                       text_color=C_MUTED, font=("Consolas", 11))
        self.step_label.pack(side="left", padx=14, pady=4)
        ctk.CTkLabel(footer, text="流程: reboot → wait → push×2 → chmod → preload → 检测 #",
                     text_color="#484f58", font=("Consolas", 10)).pack(side="right", padx=14)

        self._check_files()
        # 欢迎语
        self.term.write("欢迎使用 Quest 3 / 3S 临时 ROOT 工具", "info")
        self.term.write("准备就绪：连接 Quest 设备 → 点击「一键提权 ROOT」即可", "muted")
        self.term.write("")

    # ---------- 行为 ----------
    def _browse_adb(self):
        p = filedialog.askopenfilename(title="选择 adb 可执行文件")
        if p:
            self.adb_path.set(p)

    def _check_files(self):
        base = os.path.dirname(os.path.abspath(__file__))
        for f, lab in self.file_labels.items():
            exists = os.path.exists(os.path.join(base, f)) or os.path.exists(f)
            if exists:
                lab.configure(text="● 已就绪", text_color=C_SUCCESS)
            else:
                lab.configure(text="● 缺失", text_color=C_ERROR)

    def _on_start(self):
        if self.worker and self.worker.is_alive():
            return
        adb = self.adb_path.get().strip()
        if not adb:
            messagebox.showerror("错误", "请填写 adb 路径")
            return
        self.stop_event.clear()
        self.term.clear()
        self.worker = RootWorker(adb, self.msg_q, self.stop_event)
        self.worker.start()
        self.btn_start.configure(state="disabled")
        self.btn_stop.configure(state="normal")

    def _on_stop(self):
        self.stop_event.set()
        self.term.write("正在停止流程（可能需要等待当前 adb 命令返回）...", "warning")
        self.btn_stop.configure(state="disabled")

    def _save_log(self):
        p = filedialog.asksaveasfilename(defaultextension=".log",
                                         title="保存日志",
                                         filetypes=[("Log", "*.log"), ("Text", "*.txt"), ("All", "*.*")])
        if not p:
            return
        try:
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(self.term.text.get("1.0", "end"))
            messagebox.showinfo("已保存", f"日志已保存到:\n{p}")
        except Exception as e:
            messagebox.showerror("保存失败", str(e))

    # ---------- 消息轮询 ----------
    def _poll_queue(self):
        try:
            while True:
                kind, *rest = self.msg_q.get_nowait()
                if kind == "log":
                    msg, tag = rest
                    self.term.write(msg, tag)
                elif kind == "status":
                    self._set_status(rest[0])
                elif kind == "step":
                    self.step_text = rest[0]
                    self.step_label.configure(text=rest[0])
        except queue.Empty:
            pass
        self.after(80, self._poll_queue)

    def _set_status(self, status):
        self.status = status
        mapping = {
            "idle":             ("空闲",    C_MUTED),
            "running":          ("运行中",  C_ACCENT),
            "waiting":          ("等待设备", C_WARNING),
            "pushing":          ("推送文件", C_ACCENT),
            "running_preload":  ("执行 preload", C_INFO),
            "success":          ("提权成功", C_SUCCESS),
            "error":            ("失败",    C_ERROR),
        }
        text, color = mapping.get(status, ("未知", C_MUTED))
        self.status_label.configure(text=text, text_color=color)
        self.status_dot.configure(text_color=color)
        if status in ("success", "error", "idle"):
            self.btn_start.configure(state="normal")
            self.btn_stop.configure(state="disabled")
        elif status == "running":
            self.btn_start.configure(state="disabled")
            self.btn_stop.configure(state="normal")


# ====================================================================
# 入口
# ====================================================================
if __name__ == "__main__":
    app = App()
    app.mainloop()
