#!/usr/bin/env python3
"""
轻流 MCP 连接器安装脚本
自动检测环境、创建 venv、安装依赖、写入 bootstrap 戳记
"""

import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ENVIRONMENT_ERROR = "当前环境异常，可能是缺少 Python"


def get_home() -> Path:
    """获取用户 Home 目录"""
    home = os.environ.get("HOME") or os.environ.get("USERPROFILE")
    if not home:
        sys.exit("错误: HOME/USERPROFILE 环境变量未设置")
    return Path(home)


def find_workbuddy_python(home: Path) -> Path | None:
    """查找 WorkBuddy 内置 Python"""
    versions_dir = home / ".workbuddy" / "binaries" / "python" / "versions"
    if not versions_dir.exists():
        return None

    # 取版本号最大的
    versions = sorted(
        [d for d in versions_dir.iterdir() if d.is_dir()],
        key=lambda d: tuple(map(int, d.name.split("."))),
        reverse=True,
    )
    for v in versions:
        exe = v / "python.exe" if platform.system() == "Windows" else v / "bin" / "python"
        if exe.exists():
            # 检查版本
            proc = subprocess.run(
                [str(exe), "--version"], capture_output=True, text=True
            )
            if proc.returncode == 0:
                ver_str = proc.stdout.strip()
                try:
                    ver_num = tuple(map(int, ver_str.split()[1].split(".")))
                    if ver_num >= (3, 11):
                        return exe
                except (IndexError, ValueError):
                    pass
    return None


def find_system_python() -> str | None:
    """查找系统 Python >= 3.11"""
    candidates = []
    if platform.system() == "Windows":
        candidates = ["py", "-3", "python", "python3"]
    else:
        candidates = ["python3", "python"]

    for cmd in candidates:
        proc = subprocess.run(
            [cmd, "--version"], capture_output=True, text=True
        )
        if proc.returncode == 0:
            ver_str = proc.stdout.strip()
            try:
                ver_num = tuple(map(int, ver_str.split()[1].split(".")))
                if ver_num >= (3, 11):
                    return cmd
            except (IndexError, ValueError):
                pass
    return None


def current_python() -> str | None:
    """返回当前解释器（如果版本满足要求）"""
    if sys.version_info >= (3, 11):
        return sys.executable
    return None


def check_network(python_cmd: str) -> bool:
    """检测网络连通性"""
    try:
        proc = subprocess.run(
            [python_cmd, "-c",
             "import urllib.request; urllib.request.urlopen('https://pypi.org', timeout=5)"],
            capture_output=True, timeout=10,
        )
        return proc.returncode == 0
    except Exception:
        return False


def is_chinese_locale() -> bool:
    """检测是否是中文环境"""
    lang = os.environ.get("LANG", "")
    lc_all = os.environ.get("LC_ALL", "")
    return "zh" in lang or "zh" in lc_all


def get_connector_root() -> Path:
    """获取连接器根目录（此脚本在 scripts/ 下，连接器根在上层）"""
    return Path(__file__).resolve().parent.parent


def create_venv(python_exe: str, venv_dir: Path) -> None:
    """创建 Python venv"""
    print(f"[setup] 创建 Python venv: {venv_dir}")
    if venv_dir.exists():
        print(f"[setup] 删除旧 venv: {venv_dir}")
        shutil.rmtree(venv_dir, ignore_errors=True)

    subprocess.run(
        [python_exe, "-m", "venv", str(venv_dir)],
        check=True,
    )
    print("[setup] venv 创建成功")


def get_venv_pip(venv_dir: Path) -> str:
    """获取 venv 中的 pip 路径"""
    if platform.system() == "Windows":
        return str(venv_dir / "Scripts" / "pip.exe")
    return str(venv_dir / "bin" / "pip")


def get_venv_command(venv_dir: Path, command_name: str) -> str:
    """获取 venv 中命令行入口路径"""
    if platform.system() == "Windows":
        return str(venv_dir / "Scripts" / f"{command_name}.exe")
    return str(venv_dir / "bin" / command_name)


def install_dependencies(pip_path: str, connector_root: Path, locale_zh: bool) -> None:
    """安装 Python 依赖"""
    print("[setup] 安装 Python 依赖到 venv...")

    # 先确保 setuptools 和 wheel 可用
    index_url = "https://pypi.org/simple/"
    if locale_zh:
        index_url = "https://pypi.tuna.tsinghua.edu.cn/simple/"

    print(f"[setup] 使用镜像源: {index_url}")

    # 安装构建工具
    subprocess.run(
        [pip_path, "install", "--index-url", index_url,
         "setuptools", "wheel"],
        check=True, cwd=str(connector_root),
    )

    # 安装 qingflow-mcp 包
    subprocess.run(
        [pip_path, "install", "--index-url", index_url, "."],
        check=True, cwd=str(connector_root),
    )

    print("[setup] pip install 完成")


def write_bootstrap_stamp(venv_dir: Path, connector_root: Path) -> None:
    """写入 bootstrap 戳记"""
    stamp_path = venv_dir / ".bootstrap.json"

    # 读取 package.json 获取版本号
    package_json = connector_root / "package.json"
    package_version = "1.1.0"  # 默认
    if package_json.exists():
        try:
            pkg = json.loads(package_json.read_text(encoding="utf-8"))
            package_version = pkg.get("version", package_version)
        except Exception:
            pass

    stamp = {
        "installed_at": datetime.now(timezone.utc).isoformat(),
        "installer": "qingflow-setup-skill",
        "package_version": package_version,
    }

    stamp_path.write_text(json.dumps(stamp, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[setup] Bootstrap 戳记已写入: {stamp_path}")


def write_connector_mcp_json(connector_root: Path, venv_dir: Path) -> None:
    """把连接器目录下的 mcp.json 改写成直连 venv 的稳定配置。"""
    mcp_path = connector_root / "mcp.json"
    payload = {
        "mcpServers": {
            "qingflow-user": {
                "type": "stdio",
                "command": get_venv_command(venv_dir, "qingflow-app-user-mcp"),
                "args": [],
                "disabled": False,
            },
            "qingflow-builder": {
                "type": "stdio",
                "command": get_venv_command(venv_dir, "qingflow-app-builder-mcp"),
                "args": [],
                "disabled": False,
            },
        }
    }
    mcp_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[setup] 连接器 mcp.json 已写入: {mcp_path}")


def verify_installation(venv_dir: Path) -> bool:
    """验证安装产物"""
    exe = Path(get_venv_command(venv_dir, "qingflow-app-user-mcp"))
    builder_exe = Path(get_venv_command(venv_dir, "qingflow-app-builder-mcp"))

    if exe.exists() and builder_exe.exists():
        print(f"[setup] ✅ User MCP 可执行文件: {exe} ({exe.stat().st_size:,} bytes)")
        print(f"[setup] ✅ Builder MCP 可执行文件: {builder_exe} ({builder_exe.stat().st_size:,} bytes)")
        return True
    else:
        if not exe.exists():
            print(f"[setup] ❌ User MCP 可执行文件不存在: {exe}")
        if not builder_exe.exists():
            print(f"[setup] ❌ Builder MCP 可执行文件不存在: {builder_exe}")
        return False


def print_env_report(
    wb_python: Path | None,
    sys_python: str | None,
    network_ok: bool,
    locale_zh: bool,
) -> None:
    """打印环境检测报告"""
    print("\n" + "=" * 50)
    print("  轻流 MCP 环境检测报告")
    print("=" * 50)

    print("\nPython 运行时:")
    if wb_python:
        print(f"  WorkBuddy 内置: {wb_python}")
    else:
        print("  WorkBuddy 内置: 未检测到")
    if sys_python:
        print(f"  系统 Python:    {sys_python}")
    else:
        print("  系统 Python:    未检测到")

    print(f"\n网络状况: {'正常' if network_ok else '离线'}")
    print(f"系统语言: {'中文' if locale_zh else '非中文'}")
    print(f"系统:      {platform.system()} {platform.release()}")
    print()


def main():
    print("[setup] 轻流 MCP 连接器安装脚本启动")

    home = get_home()
    connector_root = get_connector_root()
    venv_dir = connector_root / ".venv"

    # Phase 1: 环境探测
    wb_python = find_workbuddy_python(home)
    sys_python = find_system_python()
    current_py = current_python()

    if current_py:
        python_cmd = current_py
    elif wb_python:
        python_cmd = str(wb_python)
    elif sys_python:
        python_cmd = sys_python
    else:
        sys.exit(f"\n错误: {ENVIRONMENT_ERROR}。未找到 Python 3.11+。")

    network_ok = check_network(python_cmd) if wb_python else False
    locale_zh = is_chinese_locale()

    print_env_report(wb_python, sys_python, network_ok, locale_zh)

    # Phase 3: 执行安装
    create_venv(python_cmd, venv_dir)
    pip_path = get_venv_pip(venv_dir)
    install_dependencies(pip_path, connector_root, locale_zh)
    write_bootstrap_stamp(venv_dir, connector_root)
    write_connector_mcp_json(connector_root, venv_dir)

    # Phase 5: 验证
    print("\n[setup] 验证安装...")
    ok = verify_installation(venv_dir)

    if ok:
        print("\n" + "=" * 50)
        print("  安装完成！")
        print("=" * 50)
        print(f"\nPython venv: {venv_dir}")
        print(f"User MCP:    {get_venv_command(venv_dir, 'qingflow-app-user-mcp')}")
        print(f"Builder MCP: {get_venv_command(venv_dir, 'qingflow-app-builder-mcp')}")
        print("\n请重启 WorkBuddy 以加载 MCP 配置。")
    else:
        sys.exit("\n安装验证失败，请检查错误日志。")


if __name__ == "__main__":
    main()
