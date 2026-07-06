#!/usr/bin/env python3
"""
轻流 MCP 连接器自举启动器
- 首次运行：自动创建 venv + pip install + 写 stamp
- 后续运行：跳过安装，直接启动 MCP Server
- 在当前进程内 import server main，不创建新进程（避免 Windows execv stdio 断裂）
"""

import json
import os
import platform
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

# ---- 配置 ----
HERE = os.path.dirname(os.path.abspath(__file__))
VENV_DIR = os.path.join(HERE, ".venv")
# 兼容旧版 .npm-python 路径
if not os.path.exists(VENV_DIR):
    alt = os.path.join(HERE, ".npm-python")
    if os.path.exists(alt):
        VENV_DIR = alt

SRC_DIR = os.path.join(HERE, "src")
STAMP_FILE = os.path.join(VENV_DIR, ".bootstrap.json")
DEBUG_LOG = os.path.join(HERE, ".launcher-debug.log")
ENVIRONMENT_ERROR = "当前环境异常，可能是缺少 Python"

# ---- 调试日志 ----

def _debug(msg: str) -> None:
    try:
        with open(DEBUG_LOG, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now().isoformat()}] {msg}\n")
    except Exception:
        pass


# ---- pywin32 DLL 路径修复 ----

def _fix_pywin32_dll_path() -> None:
    """手动模拟 pywin32.pth 的处理，把 win32/lib 和 pywin32_system32 加入搜索路径。"""
    if platform.system() != "Windows":
        return

    # 在 venv 的 site-packages 中查找 pywin32 的安装位置
    for sp in sys.path:
        win32_dir = os.path.join(sp, "win32")
        if os.path.isdir(win32_dir):
            win32_lib = os.path.join(win32_dir, "lib")
            pywin32_sys32 = os.path.join(sp, "pywin32_system32")
            if win32_lib not in sys.path:
                sys.path.append(win32_lib)
            if pywin32_sys32 not in sys.path:
                sys.path.append(pywin32_sys32)
            _debug(f"pywin32 dll path fixed: win32={win32_dir}, lib={win32_lib}, sys32={pywin32_sys32}")
            return


# ---- 环境检测 ----

def _parse_version_tuple(raw: str) -> tuple[int, ...] | None:
    try:
        version = raw.strip().split()[1]
        return tuple(map(int, version.split(".")))
    except Exception:
        return None


def _probe_python_version(command: str) -> tuple[int, ...] | None:
    try:
        proc = subprocess.run(
            [command, "--version"], capture_output=True, text=True, timeout=5
        )
    except Exception:
        return None

    if proc.returncode != 0:
        return None

    raw = proc.stdout.strip() or proc.stderr.strip()
    return _parse_version_tuple(raw)


def _current_python_is_supported() -> bool:
    return sys.version_info >= (3, 11)

def _find_workbuddy_python() -> str | None:
    """查找 WorkBuddy 内置 Python（取版本号最大的）"""
    home = os.path.expanduser("~")
    versions_dir = os.path.join(home, ".workbuddy", "binaries", "python", "versions")
    if not os.path.isdir(versions_dir):
        return None

    versions = sorted(
        [d for d in os.listdir(versions_dir) if os.path.isdir(os.path.join(versions_dir, d))],
        key=lambda d: tuple(map(int, d.split("."))),
        reverse=True,
    )
    for v in versions:
        exe = (
            os.path.join(versions_dir, v, "python.exe")
            if platform.system() == "Windows"
            else os.path.join(versions_dir, v, "bin", "python")
        )
        if os.path.exists(exe):
            return exe
    return None


def _find_system_python() -> str | None:
    """查找系统 Python >= 3.11"""
    candidates = ["py", "python", "python3"] if platform.system() == "Windows" else ["python3", "python"]
    for cmd in candidates:
        ver_num = _probe_python_version(cmd)
        if ver_num and ver_num >= (3, 11):
            return cmd
    return None


def _get_python() -> str:
    """获取用于创建 venv 的 Python 路径，优先当前解释器和 WorkBuddy 内置。"""
    if _current_python_is_supported():
        _debug(f"python candidate selected: current={sys.executable}")
        return sys.executable
    wb = _find_workbuddy_python()
    if wb:
        _debug(f"python candidate selected: workbuddy={wb}")
        return wb
    sys_py = _find_system_python()
    if sys_py:
        _debug(f"python candidate selected: system={sys_py}")
        return sys_py
    _debug("python candidate selection failed: current/workbuddy/system all unavailable")
    raise RuntimeError(f"{ENVIRONMENT_ERROR}（未检测到可用的 Python 3.11+）")


def _get_venv_python() -> str:
    if platform.system() == "Windows":
        return os.path.join(VENV_DIR, "Scripts", "python.exe")
    return os.path.join(VENV_DIR, "bin", "python")


def _get_venv_site_packages() -> str | None:
    if platform.system() == "Windows":
        candidate = os.path.join(VENV_DIR, "Lib", "site-packages")
        return candidate if os.path.isdir(candidate) else None

    lib_dir = Path(VENV_DIR) / "lib"
    if not lib_dir.is_dir():
        return None

    candidates = sorted(lib_dir.glob("python*/site-packages"))
    for candidate in reversed(candidates):
        if candidate.is_dir():
            return str(candidate)
    return None


# ---- venv 管理 ----

def _needs_install() -> bool:
    """检查是否需要重新安装（venv 不存在或 stamp 无效）"""
    if not os.path.isdir(VENV_DIR):
        _debug("needs_install=True: venv dir missing")
        return True
    venv_python = _get_venv_python()
    if not os.path.isfile(venv_python):
        _debug("needs_install=True: venv python missing")
        return True
    if _current_python_is_supported():
        venv_ver = _probe_python_version(venv_python)
        runtime_ver = (sys.version_info.major, sys.version_info.minor)
        if not venv_ver or venv_ver[:2] != runtime_ver:
            _debug(f"needs_install=True: venv python mismatch venv={venv_ver} runtime={runtime_ver}")
            return True
    if _get_venv_site_packages() is None:
        _debug("needs_install=True: site-packages missing")
        return True
    if not os.path.isfile(STAMP_FILE):
        _debug("needs_install=True: stamp file missing")
        return True
    try:
        with open(STAMP_FILE, "r", encoding="utf-8") as f:
            stamp = json.load(f)
        if "package_version" not in stamp:
            _debug("needs_install=True: stamp missing package_version")
            return True
        # 读取 package.json 版本，如果 stamp 版本不匹配则重装
        pkg_path = os.path.join(HERE, "package.json")
        if os.path.exists(pkg_path):
            with open(pkg_path, "r", encoding="utf-8") as f:
                pkg = json.load(f)
            current_ver = pkg.get("version", "1.1.0")
            if stamp.get("package_version") != current_ver:
                _debug(f"needs_install=True: version mismatch stamp={stamp.get('package_version')} vs pkg={current_ver}")
                return True
    except Exception as e:
        _debug(f"needs_install=True: stamp read error {e}")
        return True

    _debug("needs_install=False: venv and stamp OK")
    return False


def _ensure_venv() -> None:
    """创建 venv、安装依赖、写入 stamp"""
    python_exe = _get_python()
    _debug(f"ensure_venv: using python={python_exe}")

    # 1. 创建 venv
    if os.path.exists(VENV_DIR):
        import shutil
        _debug(f"ensure_venv: removing old venv {VENV_DIR}")
        shutil.rmtree(VENV_DIR, ignore_errors=True)

    _debug(f"ensure_venv: creating venv at {VENV_DIR}")
    subprocess.run([python_exe, "-m", "venv", VENV_DIR], check=True)
    _debug("ensure_venv: venv created")

    # 2. 获取 pip 路径
    if platform.system() == "Windows":
        pip_path = os.path.join(VENV_DIR, "Scripts", "pip.exe")
    else:
        pip_path = os.path.join(VENV_DIR, "bin", "pip")

    # 3. 安装依赖
    _debug("ensure_venv: installing dependencies...")
    # 先安装构建工具
    subprocess.run(
        [pip_path, "install", "setuptools", "wheel"],
        check=True, cwd=HERE,
    )
    # 从本地安装 qingflow-mcp
    subprocess.run(
        [pip_path, "install", "."],
        check=True, cwd=HERE,
    )
    _debug("ensure_venv: pip install completed")

    # 4. 写入 stamp
    pkg_path = os.path.join(HERE, "package.json")
    package_version = "1.1.0"
    if os.path.exists(pkg_path):
        try:
            with open(pkg_path, "r", encoding="utf-8") as f:
                pkg = json.load(f)
            package_version = pkg.get("version", package_version)
        except Exception:
            pass

    stamp = {
        "installed_at": datetime.now(timezone.utc).isoformat(),
        "installer": "launcher.py",
        "package_version": package_version,
    }
    with open(STAMP_FILE, "w", encoding="utf-8") as f:
        json.dump(stamp, f, indent=2, ensure_ascii=False)
    _debug(f"ensure_venv: stamp written to {STAMP_FILE}")


# ---- 启动 ----

def main() -> None:
    _debug(f"=== launcher started ===")
    _debug(f"sys.executable={sys.executable}")
    _debug(f"sys.platform={sys.platform}")
    _debug(f"HERE={HERE}")
    _debug(f"VENV_DIR={VENV_DIR}")
    _debug(f"cwd={os.getcwd()}")

    # 1. 检查并安装 venv
    if _needs_install():
        try:
            _ensure_venv()
        except Exception as e:
            _debug(f"FATAL: ensure_venv failed: {type(e).__name__}: {e}\n{traceback.format_exc()}")
            raise

    # 2. 把 venv 的 site-packages 加入 sys.path
    venv_sp = _get_venv_site_packages()
    if venv_sp and venv_sp not in sys.path:
        sys.path.insert(0, venv_sp)
        _debug(f"inserted venv site-packages: {venv_sp}")

    # 把 src 目录也加入（开发/源码模式）
    if os.path.isdir(SRC_DIR) and SRC_DIR not in sys.path:
        sys.path.insert(0, SRC_DIR)
        _debug(f"inserted src: {SRC_DIR}")

    # 3. 修复 pywin32 DLL 路径
    _fix_pywin32_dll_path()

    # 4. 在当前进程内启动 MCP Server
    try:
        _debug("importing qingflow_mcp.server...")
        from qingflow_mcp.server import main as server_main
        _debug("import OK, calling server_main()...")
        server_main()
    except Exception as e:
        _debug(f"FATAL: server_main failed: {type(e).__name__}: {e}\n{traceback.format_exc()}")
        raise


if __name__ == "__main__":
    main()
