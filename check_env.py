#!/usr/bin/env python3
"""Read-only check of an instance made from the AutoDL community image
manlingshi-node-for-MiniMax-H3 (image version 0.1.0-b3fae4abf4c7).

    python3 /root/manlingshi-node/check_env.py

Prints the Python, PyTorch and CUDA versions, checks the preinstalled engine (ComfyUI
0.47.0 in ~/manlingshi-engine), confirms there are no model weights in the image and
lists where the license files are. It only reads local files: it does not use the network, does
not start ComfyUI or any other service, does not print environment variables and changes nothing.
Exit status 0 when everything matches, 1 when something does not (each mismatch is printed).

Copyright 2026 武汉高真科技有限公司. Licensed under the Apache License, Version 2.0 (see LICENSE).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys

IMAGE = "manlingshi-node-for-MiniMax-H3"
IMAGE_VERSION = "0.1.0-b3fae4abf4c7"
COMFYUI_VERSION = "0.47.0"
H3_LICENSE_SHA256 = "59b99642b95ea21630e311198ddbfffbfe05aadba0c2f5d884cbdf4efcc90f44"
# Model weight file types, and the size from which such a file counts as weights.
WEIGHT_EXT = (".safetensors", ".ckpt", ".pt", ".pth", ".bin", ".gguf", ".onnx", ".sft")
WEIGHT_MIN_BYTES = 1024 * 1024
# The venv holds pip packages, some of which ship small model-like files; only big ones count there.
VENV_WEIGHT_MIN_BYTES = 50 * 1024 * 1024
REPO = os.path.dirname(os.path.abspath(__file__))


class Report:
    def __init__(self) -> None:
        self.problems: list[str] = []

    def line(self, label: str, value: str) -> None:
        print(f"{label}：{value}")

    def ok(self, label: str, value: str) -> None:
        print(f"[通过] {label}：{value}")

    def bad(self, label: str, value: str) -> None:
        print(f"[不符] {label}：{value}")
        self.problems.append(label)

    def note(self, label: str, value: str) -> None:
        print(f"[提示] {label}：{value}")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while buf := fh.read(1024 * 1024):
            h.update(buf)
    return h.hexdigest()


def os_name() -> str:
    try:
        with open("/etc/os-release", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("PRETTY_NAME="):
                    return line.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    return platform.platform()


def check_torch(r: Report) -> None:
    try:
        import torch  # noqa: PLC0415 (the base image's PyTorch; imported only to read versions)
    except Exception as exc:  # noqa: BLE001
        r.note("PyTorch", f"这个 Python 里导入不了（{type(exc).__name__}）；请用镜像自带的 python3 运行")
        return
    r.line("PyTorch", f"{torch.__version__}，CUDA {torch.version.cuda or '无'}")
    try:
        gpu = torch.cuda.is_available()
    except Exception:  # noqa: BLE001
        gpu = False
    r.line("GPU 可用", "是" if gpu else "否（无卡模式开机时为否，不影响检查）")


def check_engine(r: Report, engine: str) -> None:
    marker = os.path.join(engine, "engine.json")
    try:
        with open(marker, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        r.bad("预装引擎", f"没有 {marker}")
        return
    comfy = data.get("comfyui") if isinstance(data, dict) else None
    version = comfy.get("version") if isinstance(comfy, dict) else None
    comfy_dir = comfy.get("dir") if isinstance(comfy, dict) else None
    venv_py = os.path.join(engine, "venv", "bin", "python")
    if version != COMFYUI_VERSION:
        r.bad("预装引擎", f"ComfyUI {version or '未知'}，本镜像版本应为 {COMFYUI_VERSION}")
    elif not (isinstance(comfy_dir, str) and os.path.isfile(os.path.join(comfy_dir, "main.py"))):
        r.bad("预装引擎", f"ComfyUI 源码目录不在（{comfy_dir}）")
    elif not os.path.exists(venv_py):
        r.bad("预装引擎", f"没有 {venv_py}")
    else:
        r.ok("预装引擎", f"ComfyUI {version}，位置 {engine}（未启动）")


def weight_files(roots: list[tuple[str, int]]) -> list[str]:
    found = []
    for root, min_bytes in roots:
        if not os.path.isdir(root):
            continue
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x != ".git"]
            for f in files:
                if not f.lower().endswith(WEIGHT_EXT):
                    continue
                p = os.path.join(d, f)
                try:
                    if not os.path.islink(p) and os.path.getsize(p) >= min_bytes:
                        found.append(p)
                except OSError:
                    continue
    return found


def check_weights(r: Report, home: str, engine: str) -> None:
    roots = [
        (os.path.join(engine, "comfyui"), WEIGHT_MIN_BYTES),
        (os.path.join(engine, "venv"), VENV_WEIGHT_MIN_BYTES),
        (REPO, WEIGHT_MIN_BYTES),
        (os.path.join(home, ".cache", "huggingface"), WEIGHT_MIN_BYTES),
        (os.path.join(home, ".cache", "modelscope"), WEIGHT_MIN_BYTES),
        (os.path.join(home, ".cache", "torch"), WEIGHT_MIN_BYTES),
    ]
    found = weight_files(roots)
    if found:
        for p in found[:20]:
            print(f"    {p}")
        r.bad("模型权重", f"镜像的系统盘上有 {len(found)} 个权重文件（上面列出前 20 个）")
    else:
        r.ok("模型权重", "镜像里没有模型权重文件（部署时由漫灵师按清单准备）")


def check_licenses(r: Report, home: str) -> None:
    lic = os.path.join(REPO, "licenses")
    files = [
        (os.path.join(REPO, "README.md"), "说明"),
        (os.path.join(REPO, "LICENSE"), "本仓库的许可（Apache-2.0）"),
        (os.path.join(lic, "MiniMax-H3-LICENSE.txt"), "MiniMax H3 社区许可协议（原样副本）"),
        (os.path.join(lic, "NO-WEIGHTS.md"), "不含权重的说明"),
        (os.path.join(lic, "NOTICE-manlingshi.md"), "漫灵师组件声明"),
        (os.path.join(lic, "ComfyUI-LICENSE.txt"), "ComfyUI 许可（GPL-3.0）"),
        (os.path.join(lic, "comfy-aimdo-LICENSE.txt"), "comfy-aimdo 许可（GPL-3.0）"),
        (os.path.join(home, "OPEN_SOURCE.md"), "开源组件清单和源码获取"),
        (os.path.join(REPO, "www", "index.html"), "说明页（在 JupyterLab 里打开）"),
    ]
    print("许可文件：")
    for path, what in files:
        if os.path.isfile(path):
            print(f"    {path}  {what}")
        else:
            print(f"    {path}  {what}  —— 缺少")
            r.problems.append(path)
    h3 = files[2][0]
    if os.path.isfile(h3) and sha256_file(h3) != H3_LICENSE_SHA256:
        r.bad("MiniMax H3 许可副本", "和上游原文的 SHA-256 不一致")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="check_env.py", description="只读检查本机，不联网，不启动服务")
    ap.add_argument("--home", default=os.path.expanduser("~"), help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    home = os.path.abspath(args.home)
    engine = os.path.join(home, "manlingshi-engine")

    r = Report()
    print(f"{IMAGE} {IMAGE_VERSION} 环境检查（只读本机，不联网，不启动任何服务）")
    r.line("系统", os_name())
    r.line("Python", f"{sys.version.split()[0]}（{sys.executable}）")
    check_torch(r)
    check_engine(r, engine)
    check_weights(r, home, engine)
    check_licenses(r, home)
    if r.problems:
        print(f"结果：有 {len(r.problems)} 项不符，见上面标 [不符] 和「缺少」的行。")
        return 1
    print("结果：通过。在漫灵师桌面版里用 SSH 指令和密码连接这台实例部署 MiniMax H3。")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
