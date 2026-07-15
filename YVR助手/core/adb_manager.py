import os
import sys
import subprocess
import threading
from pathlib import Path


class ADBManager:
    """ADB 管理器 - 负责 ADB 连接、设备检测和命令执行"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._adb_path = None
        self._device_serial = None
        self._connected = False
        self._device_info = {}
        self._callbacks = {"on_connect": [], "on_disconnect": [], "on_status": []}
        self._find_adb()

    def _find_adb(self):
        """自动查找 ADB 路径"""
        possible_paths = []

        if getattr(sys, 'frozen', False):
            base = Path(sys._MEIPASS)
        else:
            base = Path(__file__).parent.parent

        adb_dir = base / "adb"
        if adb_dir.exists():
            possible_paths.append(adb_dir / "adb.exe")

        possible_paths.extend([
            Path(os.environ.get("ANDROID_HOME", "")) / "platform-tools" / "adb.exe",
            Path(os.environ.get("LOCALAPPDATA", "")) / "Android" / "Sdk" / "platform-tools" / "adb.exe",
        ])

        for p in possible_paths:
            if p.exists():
                self._adb_path = str(p)
                return

        result = subprocess.run(["where", "adb"], capture_output=True, text=True, shell=True)
        if result.returncode == 0 and result.stdout.strip():
            self._adb_path = result.stdout.strip().split("\n")[0].strip()

    def get_adb_path(self):
        return self._adb_path

    def is_adb_available(self):
        return self._adb_path is not None and os.path.exists(self._adb_path)

    def _run_adb(self, args, timeout=10):
        if not self._adb_path:
            return None, "ADB 未找到"
        cmd = [self._adb_path]
        if self._device_serial:
            cmd.extend(["-s", self._device_serial])
        cmd.extend(args)
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
            return result.stdout.strip(), result.stderr.strip()
        except subprocess.TimeoutExpired:
            return None, "命令超时"
        except Exception as e:
            return None, str(e)

    def get_devices(self):
        """获取已连接设备列表"""
        if not self._adb_path:
            return []
        try:
            result = subprocess.run(
                [self._adb_path, "devices"], capture_output=True, text=True,
                timeout=5, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            devices = []
            for line in result.stdout.strip().split("\n")[1:]:
                if "\tdevice" in line:
                    serial = line.split("\t")[0]
                    devices.append(serial)
            return devices
        except Exception:
            return []

    def connect_device(self, serial=None):
        """连接指定设备"""
        if serial:
            self._device_serial = serial
        else:
            devices = self.get_devices()
            if devices:
                self._device_serial = devices[0]
            else:
                self._connected = False
                self._notify("on_disconnect", "未检测到设备")
                return False

        self._connected = True
        self._refresh_device_info()
        self._notify("on_connect", self._device_serial)
        return True

    def disconnect(self):
        self._device_serial = None
        self._connected = False
        self._device_info = {}
        self._notify("on_disconnect", "设备已断开")

    def is_connected(self):
        return self._connected and self._device_serial is not None

    def get_device_serial(self):
        return self._device_serial

    def _refresh_device_info(self):
        """刷新设备信息"""
        if not self.is_connected():
            return
        info = {}
        info["serial"] = self._device_serial

        def get_prop(key):
            out, _ = self._run_adb(["shell", "getprop", key])
            return out if out else "未知"

        info["model"] = get_prop("ro.product.model")
        info["brand"] = get_prop("ro.product.brand")
        info["android_version"] = get_prop("ro.build.version.release")
        info["sdk_version"] = get_prop("ro.build.version.sdk")
        info["manufacturer"] = get_prop("ro.product.manufacturer")
        info["device_name"] = get_prop("ro.product.device")
        info["build_id"] = get_prop("ro.build.id")

        out, _ = self._run_adb(["shell", "dumpsys", "battery"])
        for line in out.split("\n") if out else []:
            line = line.strip()
            if line.startswith("level:"):
                info["battery"] = line.split(":")[1].strip()
            if "powered:" in line:
                info["charging"] = "true" in line.split(":")[1].strip().lower()

        out, _ = self._run_adb(["shell", "wm", "size"])
        if out:
            info["resolution"] = out.strip().split(":")[-1].strip()

        out, _ = self._run_adb(["shell", "df", "/data"])
        if out:
            parts = out.strip().split("\n")
            if len(parts) > 1:
                cols = parts[1].split()
                if len(cols) >= 3:
                    total_kb = int(cols[1])
                    used_kb = int(cols[2])
                    info["storage_total"] = f"{total_kb / 1024 / 1024:.1f} GB"
                    info["storage_used"] = f"{used_kb / 1024 / 1024:.1f} GB"
                    info["storage_avail"] = f"{(total_kb - used_kb) / 1024 / 1024:.1f} GB"

        out, _ = self._run_adb(["shell", "cat", "/proc/meminfo"])
        if out:
            mem_total = 0
            mem_avail = 0
            for line in out.split("\n"):
                if line.startswith("MemTotal:"):
                    mem_total = int(line.split()[1])
                if line.startswith("MemAvailable:"):
                    mem_avail = int(line.split()[1])
            if mem_total > 0:
                info["ram_total"] = f"{mem_total / 1024 / 1024:.1f} GB"
                info["ram_avail"] = f"{mem_avail / 1024 / 1024:.1f} GB"

        out, _ = self._run_adb(["shell", "cat", "/proc/cpuinfo"])
        if out:
            for line in out.split("\n"):
                if "Hardware" in line:
                    info["cpu"] = line.split(":")[-1].strip()
                    break

        self._device_info = info

    def get_device_info(self):
        if self.is_connected():
            self._refresh_device_info()
        return self._device_info.copy()

    def install_apk(self, apk_path, callback=None):
        if not self.is_connected():
            return False, "设备未连接"
        if not os.path.exists(apk_path):
            return False, "APK 文件不存在"

        try:
            cmd = [self._adb_path, "-s", self._device_serial, "install", "-r", apk_path]
            process = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            output = []
            for line in iter(process.stdout.readline, ""):
                output.append(line.strip())
                if callback:
                    callback(line.strip())
            process.wait()
            full_output = "\n".join(output)
            if "Success" in full_output:
                return True, "安装成功"
            return False, full_output
        except Exception as e:
            return False, str(e)

    def list_files(self, remote_path="/sdcard/"):
        if not self.is_connected():
            return [], "设备未连接"
        out, err = self._run_adb(["shell", "ls", "-la", remote_path])
        if err and not out:
            return [], err
        files = []
        for line in out.split("\n"):
            line = line.strip()
            if not line or ":" in line:
                continue
            parts = line.split()
            if len(parts) < 6:
                continue
            perms = parts[0]
            name = " ".join(parts[5:])
            is_dir = perms.startswith("d")
            is_link = perms.startswith("l")
            size = parts[3] if not is_dir else ""
            files.append({
                "name": name,
                "is_dir": is_dir,
                "is_link": is_link,
                "permissions": perms,
                "size": size,
                "full_path": remote_path.rstrip("/") + "/" + name if remote_path != "/" else "/" + name
            })
        return files, None

    def push_file(self, local_path, remote_path, callback=None):
        if not self.is_connected():
            return False, "设备未连接"
        try:
            cmd = [self._adb_path, "-s", self._device_serial, "push", local_path, remote_path]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300,
                                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
            if result.returncode == 0:
                return True, "推送成功"
            return False, result.stderr or result.stdout
        except Exception as e:
            return False, str(e)

    def pull_file(self, remote_path, local_path, callback=None):
        if not self.is_connected():
            return False, "设备未连接"
        try:
            cmd = [self._adb_path, "-s", self._device_serial, "pull", remote_path, local_path]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300,
                                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
            if result.returncode == 0:
                return True, "拉取成功"
            return False, result.stderr or result.stdout
        except Exception as e:
            return False, str(e)

    def delete_file(self, remote_path):
        if not self.is_connected():
            return False, "设备未连接"
        out, err = self._run_adb(["shell", "rm", "-rf", remote_path])
        if err:
            return False, err
        return True, "删除成功"

    def run_shell(self, command, root=False):
        if not self.is_connected():
            return None, "设备未连接"
        args = ["shell"]
        if root:
            args.append("su -c")
        args.append(command)
        return self._run_adb(args, timeout=30)

    def execute_adb_command(self, command):
        """执行自定义 ADB 命令"""
        if not self.is_connected():
            return None, "设备未连接"
        args = command.strip().split()
        return self._run_adb(args, timeout=30)

    def start_screen_capture(self):
        """启动屏幕录制/截屏"""
        if not self.is_connected():
            return None, "设备未连接"
        import tempfile
        temp_dir = tempfile.gettempdir()
        screenshot_path = os.path.join(temp_dir, "yvr_screenshot.png")
        out, err = self._run_adb(["exec-out", "screencap", "-p"], timeout=10)
        if out:
            with open(screenshot_path, "wb") as f:
                f.write(out.encode("latin-1") if isinstance(out, str) else out)
            return screenshot_path, None
        return None, err or "截屏失败"

    def reboot_device(self, mode=""):
        if not self.is_connected():
            return False, "设备未连接"
        args = ["reboot"]
        if mode:
            args.append(mode)
        out, err = self._run_adb(args)
        if err:
            return False, err
        return True, "正在重启..."

    def on(self, event, callback):
        if event in self._callbacks:
            self._callbacks[event].append(callback)

    def _notify(self, event, data):
        for cb in self._callbacks.get(event, []):
            try:
                cb(data)
            except Exception:
                pass