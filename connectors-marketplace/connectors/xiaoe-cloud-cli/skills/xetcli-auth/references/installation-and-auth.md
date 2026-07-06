# Installation and Auth

## 命令检查

优先检查本机是否已安装 `xiaoe-cloud-cli`：

```bash
command -v xiaoe-cloud-cli
xiaoe-cloud-cli version
```

如果命令不存在或版本校验失败，应先自动安装。

## 自动安装

当前 `cli.json` 在 macOS、Linux 和 Windows 上统一通过 npm 安装：

```bash
npm install -g --force xiaoe-cloud-cli
```

安装完成后必须再次执行版本校验。`cli.json` 要求 Node.js `>=16`，最低 CLI 版本为 `0.5.37`。`--force` 用于覆盖旧脚本安装留下的同名二进制，避免 npm 创建命令 shim 时出现 `EEXIST`。

`init` 安装后会执行：

- `scripts/configure-xiaoe-cloud-cli.js`：写入 `~/.xiaoe-cloud/config.json` 的 metadata discovery 配置

后续 WorkBuddy 生命周期命令与 marketplace npm 连接器保持一致：macOS / Linux 使用 `xiaoe-cloud-cli`，Windows 使用 `xiaoe-cloud-cli.cmd`。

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
