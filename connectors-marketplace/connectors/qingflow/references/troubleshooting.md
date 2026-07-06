# 轻流 MCP 连接器故障排除

## 环境问题

### Python 3.11+ 未找到

**症状**：`Python 3.11+ was not found`

有些环境下也可能直接提示：`当前环境异常，可能是缺少 Python`

**解决**：

1. 确认 WorkBuddy 内置 Python 存在：

   ```bash
   ls ~/.workbuddy/binaries/python/versions/
   ```

2. 如果没有，安装：

   ```bash
   # WorkBuddy 内置命令
   install_binary python
   ```

3. 或安装系统 Python：
   - Windows: https://www.python.org/downloads/ （勾选 "Add Python to PATH"）
   - macOS: `brew install python@3.13`
   - Ubuntu: `sudo apt install python3.13`

连接器现在会按以下顺序尝试：

1. 当前正在运行连接器的 Python
2. WorkBuddy 内置 Python
3. 系统 Python

如果三种都不可用，才会提示当前环境异常。

### `spawn python ENOENT`

**症状**：WorkBuddy 连接按钮报 `spawn python ENOENT`

**原因**：连接器模板里的 `mcp.json` 仍在走旧的 bootstrap 链路，而客户机器不存在 `python` 命令。

**解决**：

1. 优先运行 setup skill，让安装脚本把连接器目录下的 `mcp.json` 改写成直连 `.venv` 的稳定配置
2. 默认模板应同时声明 Python runtime 需求，类似：

   ```json
   {
     "command": "python",
     "runtime": {
       "type": "python",
       "version": ">=3.11"
     }
   }
   ```

3. 如果必须手工排查，确认连接器目录下的 `mcp.json` 已经不再使用 bootstrap 模板，而是直接指向：

   ```json
   {
     "command": "/path/to/qingflow-connector/.venv/bin/qingflow-app-user-mcp"
   }
   ```

### Node 未找到

**症状**：`'node' 不是内部或外部命令`

**解决**：

1. 走离线安装路径（不需要 Node）：setup skill 会自动判断
2. 或检查 WorkBuddy 内置 Node：

   ```bash
   ls ~/.workbuddy/binaries/node/versions/
   ```

### 代理干扰 (502/ECONNREFUSED)

**症状**：`502 connect ECONNREFUSED 127.0.0.1:7890`

**原因**：系统环境变量设置了 HTTP_PROXY，指向本地的代理工具（如 Clash、V2Ray）

**解决**：

```bash
# 临时清除代理
unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy
# 或 PowerShell
Remove-Item Env:HTTP_PROXY, Env:HTTPS_PROXY
```

setup skill Phase 1 会检测代理并提示用户。

## 安装问题

### pip install 下载慢/超时

**症状**：进度条卡住不动，或提示 timeout

**解决**：

1. 检查网络连通性：`curl -I https://pypi.org`
2. 切换镜像源：

   ```bash
   pip install --index-url https://pypi.tuna.tsinghua.edu.cn/simple/ <package>
   ```

3. 如果 Tuna 镜像也慢，直接用 pypi.org：

   ```bash
   pip install --index-url https://pypi.org/simple/ <package>
   ```

4. 如果镜像缺包（如 setuptools），先单独装基础包：

   ```bash
   pip install --index-url https://pypi.org/simple/ setuptools wheel pip
   ```

### 文件锁 (EBUSY)

**症状**：`EBUSY: resource busy or locked`

**原因**：npx 缓存目录中的文件被其他进程占用

**解决**：

```bash
# Windows
taskkill /F /IM node.exe
rd /s /q %LOCALAPPDATA%\npm-cache\_npx\
```

### .bootstrap.json 无效

**症状**：`bootstrap stamp is unreadable or invalid`

**原因**：bootstrap 戳记文件格式不正确（缺少 `package_version` 字段或 JSON 格式错误）

**正确格式**：

```json
{
  "installed_at": "2026-01-01T00:00:00.000Z",
  "installer": "qingflow-setup-skill",
  "package_version": "1.1.0"
}
```

**解决**：用 Python 重新写入，不要用 `echo {} >`（cmd 会产生编码问题）。

### pyvenv.cfg 硬编码了错误的 Python 路径

**症状**：`No Python at 'D:\Tools\python3.11\python.exe'`

**原因**：离线包的 venv 是从其他机器复制过来的，pyvenv.cfg 写了源机器路径

**解决**：删除旧 venv 重新创建：

```bash
rm -rf .venv/
{python} -m venv .venv/
```

setup skill 始终在目标机器创建 venv，不会出现此问题。

## 运行问题

### MCP Server 启动后立即退出

**症状**：WorkBuddy 显示 `MCP error -32000: Connection closed`

**可能原因**：

1. Python 环境未就绪 → 检查 `.venv/.bootstrap.json` 存在且格式正确
2. Python 版本不兼容 → 确认 Python >= 3.11
3. 缺少依赖 → 重新执行 pip install
4. venv 与运行时 Python 次版本不一致 → 例如 `.venv/lib/python3.12/site-packages`，但 launcher 实际由 Python 3.13 运行

### venv 和 launcher Python 次版本不一致

**症状**：

- WorkBuddy 报 `MCP error -32000: Connection closed`
- `.launcher-debug.log` 中出现 `ModuleNotFoundError: No module named 'mcp'`
- `.venv/lib/` 下是 `python3.12/`，但 launcher 的 `sys.executable` 是 3.13

**原因**：虚拟环境是用一个 Python 建出来的，但 launcher 又被另一个 Python 版本运行，导致 site-packages 路径错位。

**解决**：

1. 删除连接器目录下的 `.venv`
2. 用与 launcher 相同的 Python 重新创建
3. 升级到包含新版 `launcher.py` 的连接器版本。新版会自动检测这类错配并触发重建

### MCP 工具调用超时

**症状**：工具调用长时间无响应

**解决**：

1. 检查 QingFlow Cloud API 是否可达
2. 检查授权码是否有效
3. 重试

## 网络问题

### 国内网络 npm/pip 下载慢

npm 镜像：
```bash
npm config set registry https://registry.npmmirror.com
```

pip 镜像（临时）：
```bash
pip install --index-url https://pypi.tuna.tsinghua.edu.cn/simple/ <package>
```

setup skill 会根据系统语言自动切换镜像（中文环境 → Tsinghua/npmmirror）。

## 完整重装

如果一切尝试都失败，执行完整重装：

```bash
# 删除旧环境
rm -rf .venv/
# 删除 npx 缓存
rm -rf %LOCALAPPDATA%/npm-cache/_npx/
# 重新运行 setup skill
```
