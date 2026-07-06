---
name: qingflow-setup
description: 轻流 MCP 连接器安装向导。自动检测用户环境（Python/Node/网络），选择最优安装路径，生成适配的 mcp.json，并验证 MCP Server 可正常工作。触发词：安装轻流、配置轻流、轻流连接器安装、qingflow setup、轻流环境配置、轻流初始化。
agent_created: true
---

# 轻流 MCP 连接器安装向导

## 概览

此 skill 实现 5 阶段自动安装流程：

```
Phase 1: 环境探测 → Phase 2: 路径决策 → Phase 3: 执行安装 → Phase 4: 写 mcp.json → Phase 5: 验证
```

**关键原则：所有路径在运行时动态检测，绝不硬编码。** 不同用户有不同的 Home 目录、不同的 Python 版本、不同的网络状况，必须逐台适配。

## Phase 1: 环境探测

### 1.1 确定 Home 目录

```python
# 用 Python 获取，跨平台兼容
import os
home = os.environ.get("HOME") or os.environ.get("USERPROFILE")
print(home)
```

用 Bash 执行此检查。如果返回空，任务失败并提示用户 HOME 环境变量未设置。

### 1.2 检测 WorkBuddy 内置 Python

扫描 `{home}/.workbuddy/binaries/python/versions/` 目录：

```bash
ls -d {home}/.workbuddy/binaries/python/versions/*/ 2>/dev/null | sort -V | tail -1
```

取版本号最大的目录。验证可执行文件存在：
- Windows: `{version_dir}/python.exe`
- macOS/Linux: `{version_dir}/bin/python`

然后验证版本 >= 3.11：

```bash
{python_path} --version
```

如果不存在或版本 < 3.11，标记 `wb_python = None`。

### 1.3 检测系统 Python

依次尝试以下命令：

```bash
python3 --version 2>/dev/null || python --version 2>/dev/null || py -3 --version 2>/dev/null
```

对找到的 Python，检查版本 >= 3.11。如果是，记录 `sys_python = {command: "python3", path: "实际路径"}`。

### 1.4 检测 WorkBuddy 内置 Node

扫描 `{home}/.workbuddy/binaries/node/versions/` 目录：

```bash
ls -d {home}/.workbuddy/binaries/node/versions/*/ 2>/dev/null | sort -V | tail -1
```

验证可执行文件存在：
- Windows: `{version_dir}/node.exe`
- macOS/Linux: `{version_dir}/bin/node`

验证版本 >= 16：
```bash
{node_path} --version
```

### 1.5 检测系统 Node

```bash
node --version 2>/dev/null
```

如果有且版本 >= 16，记录 `sys_node`。

### 1.6 检测网络状况

测试 Python 包管理器能否连接外部网络：

```bash
{python_path} -c "import urllib.request; urllib.request.urlopen('https://pypi.org', timeout=5); print('OK')" 2>/dev/null
```

同时也用 npx（如果有 Node）测试 npm registry：

```bash
{node_path} {npm_path} ping 2>/dev/null
```

根据结果标记网络条件：
- `network_good`：两个都通
- `network_pip_only`：只有 pip 通
- `network_npm_only`：只有 npm 通
- `network_none`：都不通

### 1.7 检测系统语言

```bash
echo $LANG 2>/dev/null || chcp 2>/dev/null
```

如果输出包含 `zh`、`936`（GBK）、`950`（Big5），标记 `locale_zh = true`。

### 1.8 检测代理设置

```bash
echo "HTTP_PROXY=$HTTP_PROXY HTTPS_PROXY=$HTTPS_PROXY http_proxy=$http_proxy https_proxy=$https_proxy"
```

记录环境变量中是否有代理设置。

### 1.9 环境探测报告格式

将 Phase 1 结果汇总为一份清晰的报告展示给用户：

```
═══ 轻流 MCP 环境检测报告 ═══

Python 运行时:
  • WorkBuddy 内置: Python 3.13.12 → /Users/xxx/.workbuddy/binaries/python/versions/3.13.12/python.exe
  • 系统 Python:    Python 3.12.0 → /usr/bin/python3

Node 运行时:
  • WorkBuddy 内置: Node 22.22.2 → /Users/xxx/.workbuddy/binaries/node/versions/22.22.2/node.exe
  • 系统 Node:      未检测到

网络状况:
  • pip (Python):  ✓ 正常
  • npm (Node):    ✗ 不可用

系统语言: 中文 (zh_CN)
代理:     无
磁盘空间:  85 GB 可用

═══ 推荐安装路径: 离线安装（本地 Python venv） ═══
原因: npm 不可用但 Python 正常，使用 WorkBuddy 内置 Python 创建 venv 并本地安装
```

## Phase 2: 路径决策

根据 Phase 1 的探测结果，决定安装路径：

### 决策树

```
有 WorkBuddy 内置 Python?
  ├── YES → primary_python = wb_python
  └── NO → 系统 Python >= 3.11?
            ├── YES → primary_python = sys_python
            └── NO → 任务失败，提示用户安装 Python 3.11+

网络情况?
  ├── network_good → 路径 A: 在线 npx 安装
  ├── network_pip_only → 路径 B: 在线 pip install（用 node wrapper 启动）
  ├── network_npm_only → 路径 A: 在线 npx 安装
  └── network_none → 路径 C: 离线本地安装（本连接器自带）

有 Node?
  ├── WorkBuddy 内置 Node → 可用
  ├── 系统 Node >= 16 → 可用
  └── 无 Node → 必须走路径 C（离线 Python venv）
```

### 推荐路径报告

向用户展示推荐路径和原因，让用户确认后继续。不要自动执行耗时操作。

## Phase 3: 执行安装

### 路径 C: 离线本地安装（最优先实现，兼容性最好）

**适用场景**：无网络、网络慢、无 Node 环境的用户。这也是本 skill 的默认推荐路径。

#### 3.1 定位 Python 源码包

连接器包中已预置 QingFlow MCP 的 Python 源码（`pyproject.toml` + `src/qingflow_mcp/`）。找到这些文件：

```bash
# 从当前 skill 目录定位连接器根目录
# skill 路径: {connector_root}/skills/setup/SKILL.md
# Python 源码: {connector_root}/pyproject.toml
```

检查 `pyproject.toml` 是否存在，不存在则说明连接器缺少离线包，提示用户检查安装。

#### 3.2 选择安装目录

Python venv 安装在包内的 `.venv/` 目录下（这是 launcher.py 和 setup 脚本统一使用的路径）：

```
target_dir = {connector_root}/.venv/
```

**如果 target_dir 已存在且不确定是否正常**（如残留旧版本 venv），先删除：

```bash
rm -rf {connector_root}/.venv/
```

#### 3.3 创建 Python venv

```bash
{python_path} -m venv {connector_root}/.venv/
```

**注意**：此命令会在目标机器上创建 venv，`pyvenv.cfg` 写入的是目标机器的 Python 路径，不会残留跨机器的路径问题。

#### 3.4 安装 Python 依赖到 venv

先尝试从本地安装（不依赖网络）：

```bash
{.venv}/bin/pip install --no-build-isolation --no-index --find-links=./wheels . 2>/dev/null || \
{.venv}/bin/pip install .
```

如果断网，先检查是否需要下载基础构建工具（setuptools, wheel）：

```bash
{.venv}/bin/pip install --index-url https://pypi.org/simple/ setuptools wheel
```

如果是中文环境且需要加速，使用镜像：

```bash
{.venv}/bin/pip install --index-url https://pypi.tuna.tsinghua.edu.cn/simple/ setuptools wheel
{.venv}/bin/pip install --index-url https://pypi.tuna.tsinghua.edu.cn/simple/ .
```

#### 3.5 等待安装完成

pip install 可能很慢（特别是 pywin32、cryptography 等大包），提示用户耐心等待：

> Python 依赖安装中，大型包（pywin32 约 7MB, cryptography 约 6MB）需要较长时间，请耐心等待...

不要频繁询问进度，等 pip 自己完成。如果用户反馈"光标不动"，建议他们再等 3-5 分钟。

#### 3.6 写入 bootstrap 戳记

安装完成后，MCP 入口脚本会检查这个文件来判断 Python 环境是否就绪。

戳记文件路径：`{connector_root}/.venv/.bootstrap.json`

**format 必须严格正确**，否则会被判为无效：

```json
{
  "installed_at": "2026-06-21T12:00:00.000Z",
  "installer": "qingflow-setup-skill",
  "package_version": "1.1.0"
}
```

使用 Python 写入以保证 JSON 格式正确：

```bash
{python_path} -c "
import json, datetime
stamp = {
    'installed_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'installer': 'qingflow-setup-skill',
    'package_version': '1.1.0'
}
with open('{connector_root}/.venv/.bootstrap.json', 'w') as f:
    json.dump(stamp, f, indent=2)
print('Bootstrap stamp written')
"
```

#### 3.7 验证安装产物

检查关键文件是否存在：

```bash
# Windows
ls "{connector_root}/.venv/Scripts/qingflow-app-user-mcp.exe"
# macOS/Linux
ls "{connector_root}/.venv/bin/qingflow-app-user-mcp"
```

如果不存在，说明 pip install 有遗漏，报告错误。

### 路径 A: 在线 npx 安装（需要 Node + 网络）

```json
{
  "command": "npx",
  "args": ["-y", "-p", "@qingflow-tech/qingflow-app-user-mcp@latest", "qingflow-app-user-mcp"],
  "env": {
    "PATH": "{node_dir_path};${PATH}",
    "QINGFLOW_MCP_PYTHON": "{python_path}"
  }
}
```

配置到 mcp.json，WorkBuddy 首次连接时会自动执行 npx 下载安装。不需要本 skill 手动执行。

## Phase 4: 写入 mcp.json

### 4.1 确定 mcp.json 位置

WorkBuddy 的 MCP 配置位于项目目录的 `.workbuddy/mcp.json`。由于不同用户的项目路径不同，需要推断：

```bash
# 从当前工作目录找到项目根目录
# 如果 cwd 在 .workbuddy/skills/ 下，则项目根 = 上两级
pwd
```

如果 cwd 中有 `.workbuddy` 目录，则 mcp.json 在 `.workbuddy/mcp.json`。

### 4.2 生成配置内容

**路径 C（离线安装）**：直接用 Python exe 路径，不需要环境变量：

```json
{
  "mcpServers": {
    "qingflow-user": {
      "command": "{connector_root}/.venv/Scripts/qingflow-app-user-mcp.exe",
      "args": []
    }
  }
}
```

Windows 路径必须用双反斜杠 `\\`，或在 JSON 中使用正斜杠（Python 可处理）。

**路径 A（在线安装）**：

```json
{
  "mcpServers": {
    "qingflow-user": {
      "command": "{node_dir}/npx",
      "args": ["-y", "-p", "@qingflow-tech/qingflow-app-user-mcp@latest", "qingflow-app-user-mcp"],
      "env": {
        "PATH": "{node_dir};${PATH}",
        "QINGFLOW_MCP_PYTHON": "{python_path}"
      }
    }
  }
}
```

### 4.3 写入全局/项目 mcp.json

如果 `.workbuddy/mcp.json` 已存在，读取并合并到 `mcpServers` 中（保留已有配置）。如果不存在，创建新文件。

### 4.3.1 写入连接器自身的 mcp.json（关键！）

WorkBuddy 的「连接」按钮读取连接器目录下的 `mcp.json`（即 `{connector_root}/mcp.json`），
不是全局或项目的 mcp.json。必须同时更新这个文件，否则「连接」按钮永远连不上。

**路径 C（离线安装）**— 使用绝对路径：

```json
{
  "mcpServers": {
    "qingflow-user": {
      "type": "stdio",
      "command": "{connector_root}/.venv/Scripts/qingflow-app-user-mcp.exe",
      "args": []
    },
    "qingflow-builder": {
      "type": "stdio",
      "command": "{connector_root}/.venv/Scripts/qingflow-app-builder-mcp.exe",
      "args": []
    }
  }
}
```

其中 `{connector_root}` 是连接器安装目录（本 skill 所在目录的上两级，
即 `{connector_root}/skills/setup/SKILL.md` 中的 connector_root）。

写入方式：直接覆盖 `{connector_root}/mcp.json`（这个文件是安装模板，替换是安全的）。

### 4.4 写入后的排版

用 Python json.dump 带 indent=2 写入，保证可读性。路径中的反斜杠在 JSON 中转义为正斜杠。

### 4.5 确保 connectors.json 包含 auth_mode

检查 `{connector_root}/connectors.json`，确保 `type: "mcp"` 的条目包含 `"auth_mode": "token"`。

**这个字段至关重要！** 缺少它时，WorkBuddy 会对 `type: "mcp"` 连接器默认走 OAuth 2.0 发现流程，
而轻流用的是自定义凭证认证（mcp_ 授权码），二者不兼容，导致「连接」按钮永远报"授权超时"。

### 4.6 确保 token-schema.json 存在

`{connector_root}/token-schema.json` 定义了 token 输入表单。`auth_mode: "token"` 依赖此文件
来生成凭证输入界面。字段 key 必须与 MCP Server 读取的环境变量名一致（`QINGFLOW_CREDENTIAL`）。

```json
{
    "title": "轻流授权配置",
    "title_en": "QingFlow Authorization",
    "description": "输入轻流的 MCP 授权码...",
    "fields": [
        {
            "key": "QINGFLOW_CREDENTIAL",
            "label": "授权码",
            "type": "password",
            "required": true
        }
    ]
}
```

检查此文件是否存在，不存在则从连接器模板复制或生成。

添加方式：在 `connectors.json` 中 `type` 字段后插入：

```json
"auth_mode": "token"
```

完整示例：
```json
{
  "id": "qingflow",
  "type": "mcp",
  "auth_mode": "token",
  ...
}
```

这样 WorkBuddy 会弹出 token 输入框，让用户粘贴 `mcp_` 授权码即可完成认证。

## Phase 5: 验证

### 5.1 验证内容

不要启动完整的 MCP 通信测试，而是做静默验证：

1. 检查 Python 可执行文件存在
2. 尝试用 `--version` 或类似参数看是否能加载（如果有的话）
3. 如果不支持 `--version`，尝试短暂启动然后立即关闭

更简单的验证：检查关键路径都存在且可执行。

### 5.2 验证报告

```
═══ 安装结果 ═══

✅ Python venv: 已创建
✅ pip install: 成功安装 40+ 个包
✅ qingflow-app-user-mcp.exe: 108KB, 可执行
✅ Bootstrap 戳记: 已写入
✅ mcp.json: 已配置

═══ 下一步 ═══

请重启 WorkBuddy 以加载新的 MCP 配置。
重启后，对 AI 说「用授权码连接轻流」，即可开始使用。
```

## 错误处理

### pip install 超时

- 第 1 次：切换从 Tsinghua 镜像到 pypi.org
- 第 2 次：仅装关键包（mcp, httpx, pydantic）
- 第 3 次：提示用户提供离线已下载的 wheel 包

### venv 创建失败

- Python 版本检查：确保 Python >= 3.11（`python --version`）
- 磁盘空间检查：确保至少 500MB 可用
- 权限检查：确保有目录写权限

### 文件锁

如果 npx 缓存被占用（`EBUSY`），自动 kill 旧的 node 进程再重试。

### Python 路径有空格

所有路径用引号包裹，Python 用 `r"..."` 原始字符串。

### 代理干扰

如果检测到 HTTP_PROXY 且导致连接失败，提示用户：
> 检测到代理设置可能干扰安装。如需继续，将临时清除代理变量并重试。

## 安全约束

- 不修改用户系统 Python 环境（使用独立 venv）
- 不修改系统 PATH
- 不在用户 Home 外写文件（除非用户配置了自定义路径）
- 安装过程中断不会影响已有配置（原子写入）
