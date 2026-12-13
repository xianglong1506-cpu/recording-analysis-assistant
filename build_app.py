#!/usr/bin/env python3
"""Build native macOS double-clickable app bundle: 会议纪要工作台.app"""

import math
import os
import stat
import struct
import subprocess
import zlib
from pathlib import Path

WORKBENCH_DIR = Path(__file__).resolve().parent
# 分发给同事打包时务必排除大体积模型与个人本地数据目录（防止安装包膨胀及隐私泄露）
DISTRIBUTION_EXCLUDES = ("models/", "data/", ".DS_Store", "__pycache__/")
USER_ROOT = WORKBENCH_DIR.parent
APP_DIR = WORKBENCH_DIR / "会议纪要工作台.app"
MACOS_DIR = APP_DIR / "Contents" / "MacOS"
RES_DIR = APP_DIR / "Contents" / "Resources"

MACOS_DIR.mkdir(parents=True, exist_ok=True)
RES_DIR.mkdir(parents=True, exist_ok=True)

# 1. Info.plist
info_plist = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleName</key>
  <string>会议纪要工作台</string>
  <key>CFBundleDisplayName</key>
  <string>会议纪要工作台</string>
  <key>CFBundleIdentifier</key>
  <string>com.local.meeting-workbench</string>
  <key>CFBundleVersion</key>
  <string>1.0.0</string>
  <key>CFBundleShortVersionString</key>
  <string>1.0</string>
  <key>CFBundlePackageType</key>
  <string>APPL</string>
  <key>CFBundleExecutable</key>
  <string>launcher</string>
  <key>CFBundleIconFile</key>
  <string>AppIcon</string>
  <key>LSMinimumSystemVersion</key>
  <string>12.0</string>
  <key>NSHighResolutionCapable</key>
  <true/>
  <key>NSMicrophoneUsageDescription</key>
  <string>会议纪要工作台需要使用麦克风进行本地会议录音与实时离线转写。</string>
  <key>NSSpeechRecognitionUsageDescription</key>
  <string>会议纪要工作台需要使用 macOS 原生语音识别引擎，为您提供毫秒级离线实时转写。</string>
</dict>
</plist>
"""
(APP_DIR / "Contents" / "Info.plist").write_text(info_plist, encoding="utf-8")

# 2. Native Python launcher (detached background uvicorn + version-aware restart + open browser)
venv_py = USER_ROOT / "meeting-tools-venv" / "bin" / "python"
local_bin = USER_ROOT / ".local" / "bin"

launcher_code = f"""#!{venv_py}
import json
import os
import signal
import socket
import subprocess
import time
import urllib.request
import webbrowser
from pathlib import Path

WORKBENCH_DIR = Path("{WORKBENCH_DIR}")
LOCAL_BIN = "{local_bin}"
HOST = "127.0.0.1"
PORT = 8765
URL = f"http://{{HOST}}:{{PORT}}"


def is_port_open(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=0.3):
            return True
    except OSError:
        return False


def get_running_health():
    try:
        with urllib.request.urlopen(f"{{URL}}/api/health", timeout=1.5) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def stop_stale_server(pid=None):
    pids = [int(pid)] if pid else []
    if not pids:
        try:
            out = subprocess.check_output(["lsof", "-ti", f":{{PORT}}"], text=True, timeout=2)
            for ln in out.splitlines():
                if ln.strip().isdigit():
                    pids.append(int(ln.strip()))
        except Exception:
            pass
    for p in pids:
        try:
            os.kill(p, signal.SIGTERM)
        except OSError:
            pass
    for _ in range(20):
        if not is_port_open(HOST, PORT):
            return True
        time.sleep(0.15)
    return not is_port_open(HOST, PORT)


def start_server():
    env = os.environ.copy()
    env["PATH"] = f"{{LOCAL_BIN}}:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:" + env.get("PATH", "")
    log_dir = WORKBENCH_DIR / "data"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = open(log_dir / "server.log", "a", encoding="utf-8")
    subprocess.Popen(
        ["{venv_py}", "-m", "uvicorn", "server:app", "--host", HOST, "--port", str(PORT)],
        cwd=str(WORKBENCH_DIR),
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=log_file,
        stderr=log_file,
        start_new_session=True,
    )
    for _ in range(40):
        if is_port_open(HOST, PORT):
            break
        time.sleep(0.25)


def main():
    need_start = True
    if is_port_open(HOST, PORT):
        health = get_running_health()
        disk_mtime = (WORKBENCH_DIR / "server.py").stat().st_mtime
        if health is None:
            # Legacy server without /api/health: replace it safely
            stop_stale_server()
            need_start = not is_port_open(HOST, PORT)
        elif health.get("server_mtime", 0) < disk_mtime - 0.01 and not health.get("busy", False):
            stop_stale_server(health.get("pid"))
            need_start = not is_port_open(HOST, PORT)
        else:
            need_start = False

    if need_start:
        start_server()

    webbrowser.open(URL)


if __name__ == "__main__":
    main()
"""

run_wb_path = RES_DIR / "run_workbench.py"
run_wb_path.write_text(launcher_code, encoding="utf-8")
run_wb_path.chmod(run_wb_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

launcher_path = MACOS_DIR / "launcher"
is_macho = False
if launcher_path.exists():
    head = launcher_path.read_bytes()[:4]
    is_macho = head in (b"\xcf\xfa\xed\xfe", b"\xce\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca")
if not is_macho:
    launcher_path.write_text(launcher_code, encoding="utf-8")
    launcher_path.chmod(launcher_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


# 3. Generate custom 512x512 squircle soundwave icon -> .icns
def build_icon():
    W = H = 512
    raw = bytearray()
    bar_specs = [
        (-0.42, 0.14),
        (-0.21, 0.30),
        (0.00, 0.44),
        (0.21, 0.26),
        (0.42, 0.16),
    ]
    for y in range(H):
        raw.append(0)
        ny = (y - H / 2) / (H / 2)
        for x in range(W):
            nx = (x - W / 2) / (W / 2)
            d = (abs(nx) ** 4.5 + abs(ny) ** 4.5) ** (1 / 4.5)
            if d > 0.92:
                raw.extend((0, 0, 0, 0))
                continue
            alpha = int(max(0, min(255, (0.92 - d) / 0.015 * 255)))
            t = (nx + ny + 2.0) / 4.0
            r = int(24 + t * 22)
            g = int(28 + t * 44)
            b = int(38 + t * 92)
            for bx, bh in bar_specs:
                if abs(nx - bx) < 0.055 and abs(ny) < bh:
                    dy = max(0.0, abs(ny) - (bh - 0.055))
                    if math.hypot(nx - bx, dy) <= 0.055:
                        if abs(bx) < 0.01:
                            r, g, b = 96, 165, 250
                        else:
                            r, g, b = 255, 255, 255
            raw.extend((r, g, b, alpha))

    def png_chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", struct.pack("!IIBBBBB", W, H, 8, 6, 0, 0, 0))
        + png_chunk(b"IDAT", zlib.compress(bytes(raw), 6))
        + png_chunk(b"IEND", b"")
    )

    # Write valid native macOS .icns directly (ic09 = 512x512 PNG)
    chunk_ic09 = b"ic09" + struct.pack("!I", 8 + len(png_bytes)) + png_bytes
    icns_bytes = b"icns" + struct.pack("!I", 8 + len(chunk_ic09)) + chunk_ic09
    icns_path = RES_DIR / "AppIcon.icns"
    icns_path.write_bytes(icns_bytes)
    print("AppIcon.icns created:", icns_path.stat().st_size, "bytes")


build_icon()
swift_src = WORKBENCH_DIR / "mac_speech_helper.swift"
helper_bin = MACOS_DIR / "mac_speech_helper"
if swift_src.exists():
    try:
        sc = subprocess.run(
            ["swiftc", "-O", str(swift_src), "-framework", "AVFoundation", "-framework", "Speech", "-o", str(helper_bin)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        print("swiftc:", sc.returncode)
        if sc.returncode != 0:
            print(sc.stderr)
    except Exception as e:
        print("swiftc skipped:", e)
try:
    cs = subprocess.run(
        ["codesign", "--force", "--deep", "--sign", "-", str(APP_DIR)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    print("codesign:", cs.returncode, (cs.stdout or cs.stderr).strip())
except Exception as e:
    print("codesign skipped:", e)
print("APP_BUNDLE_READY:", APP_DIR)
