# Installation and Auth

## 命令检查

优先检查本机是否已安装 `xiaoe-cloud-cli`：

```bash
command -v xiaoe-cloud-cli
xiaoe-cloud-cli version
```

如果命令不存在或版本校验失败，应先自动安装。

## 自动安装

- macOS / Linux：

```bash
执行 cli.json 当前平台 init 命令（通过 XIAOE_CONNECTOR_HOME 调用 connector 根目录 install.sh）
```

- Windows：

```powershell
执行 cli.json 当前平台 init 命令（通过 XIAOE_CONNECTOR_HOME 调用 connector 根目录 install.ps1）
```

安装完成后必须再次执行版本校验。

默认安装位置：

- macOS / Linux：`$HOME/.workbuddy/binaries/node/cli-connector-packages/bin/xiaoe-cloud-cli`
- Windows：`$env:USERPROFILE\.workbuddy\binaries\node\cli-connector-packages\xiaoe-cloud-cli.exe`

安装脚本会更新默认配置文件的 `meta` 基础配置：

- macOS / Linux：`$HOME/.xiaoe-cloud/config.json`
- Windows：`$env:USERPROFILE\.xiaoe-cloud\config.json`

脚本会写入并启用 `meta.sources[0]`。默认远端 JSON 地址为 `https://assets.cdn.xiaoeknow.com/xiaoe-cloud-meta/xiaoe-cloud-ecosystem-capabilities.json`；拿到新的远端 JSON 地址后，在执行安装脚本前设置 `XET_META_URL` 或 `XIAOE_CLOUD_META_URL` 即可覆盖。

## 认证路径

默认优先采用浏览器授权路径：

```bash
xiaoe-cloud-cli auth online
```

## 状态检查

在开始执行业务任务前，优先检查认证状态：

```bash
xiaoe-cloud-cli auth status
```

## 登出

```bash
xiaoe-cloud-cli auth logout
```

## 异常处理

- 如果未安装，先安装，不直接继续业务动作
- 如果未授权，先引导完成授权
- 如果认证状态不明确，不直接执行业务写操作
