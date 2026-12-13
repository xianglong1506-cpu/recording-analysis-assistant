#!/usr/bin/env python3
"""Build lightweight Python Sidecar binary for Tauri v2 (excluding models/ and data/)."""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

DESKTOP_DIR = Path(__file__).resolve().parent
ROOT_DIR = DESKTOP_DIR.parent
BINARIES_DIR = DESKTOP_DIR / "src-tauri" / "binaries"
BUILD_TMP = DESKTOP_DIR / ".pyinstaller_build"


def detect_target_triple() -> str:
    sys_name = platform.system().lower()
    mach = platform.machine().lower()
    if sys_name == "darwin":
        arch = "aarch64" if mach in ("arm64", "aarch64") else "x86_64"
        return f"{arch}-apple-darwin"
    if sys_name == "windows":
        return "x86_64-pc-windows-msvc"
    arch = "aarch64" if mach in ("arm64", "aarch64") else "x86_64"
    return f"{arch}-unknown-linux-gnu"


def main() -> None:
    triple = os.environ.get("TAURI_TARGET_TRIPLE") or detect_target_triple()
    is_win = "windows" in triple
    sep = ";" if is_win else ":"
    exe_suffix = ".exe" if is_win else ""

    BINARIES_DIR.mkdir(parents=True, exist_ok=True)
    BUILD_TMP.mkdir(parents=True, exist_ok=True)

    out_name = f"workbench-server-{triple}"
    excludes = [
        "torch",
        "torchvision",
        "torchaudio",
        "faster_whisper",
        "ctranslate2",
        "scipy",
        "matplotlib",
        "tkinter",
        "pytest",
        "av",
        "onnxruntime",
        "IPython",
    ]
    hidden = [
        "uvicorn.logging",
        "uvicorn.loops",
        "uvicorn.loops.auto",
        "uvicorn.protocols",
        "uvicorn.protocols.http",
        "uvicorn.protocols.http.auto",
        "uvicorn.protocols.websockets",
        "uvicorn.protocols.websockets.auto",
        "uvicorn.lifespan",
        "uvicorn.lifespan.on",
        "multipart",
        "email.mime.multipart",
    ]

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onefile",
        "--noconfirm",
        "--clean",
        "--name",
        out_name,
        "--distpath",
        str(BINARIES_DIR),
        "--workpath",
        str(BUILD_TMP / "work"),
        "--specpath",
        str(BUILD_TMP / "spec"),
        "--add-data",
        f"{ROOT_DIR / 'static'}{sep}static",
        "--add-data",
        f"{ROOT_DIR / 'skills'}{sep}skills",
    ]
    for mod in excludes:
        cmd.extend(["--exclude-module", mod])
    for mod in hidden:
        cmd.extend(["--hidden-import", mod])
    cmd.append(str(ROOT_DIR / "server.py"))

    print("Building sidecar:", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=str(ROOT_DIR))

    target_bin = BINARIES_DIR / f"{out_name}{exe_suffix}"
    if not target_bin.exists():
        raise FileNotFoundError(f"Expected binary not found: {target_bin}")
    size_mb = target_bin.stat().st_size / (1024 * 1024)
    print(f"Sidecar built: {target_bin} ({size_mb:.1f} MB)")

    shutil.rmtree(BUILD_TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
