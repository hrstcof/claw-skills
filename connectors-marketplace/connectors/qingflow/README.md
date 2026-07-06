# 轻流 MCP 连接器

轻流（QingFlow）低代码平台的 WorkBuddy MCP 连接器，支持智能环境检测与一键安装。

## 特点

- **智能适配**：自动检测用户电脑的 Python/Node 环境，动态生成配置
- **离线可用**：内置 Python 源码，无网络也能安装
- **零手动配置**：mcp.json 路径由安装脚本自动生成，无硬编码
- **首次连接有兜底**：默认模板会声明 `python >= 3.11` runtime，优先借助 WorkBuddy 内置 Python 拉起 bootstrap
- **安装后更稳**：setup 完成后会把连接器本地 `mcp.json` 改写为直连 `.venv` 可执行文件，避免后续连接依赖客户本机 `python` 或 `node`
- **跨平台**：支持 Windows / macOS / Linux

## 目录结构

```
qingflow-mcp-connector/
├── SKILL.md               # 连接器主 skill（WorkBuddy 加载入口）
├── mcp.json               # MCP 配置模板（安装时自动替换路径）
├── README.md              # 本文件
├── skills/
│   ├── setup/SKILL.md     # 安装向导（5 阶段环境检测 + 自动安装）
│   ├── auth/SKILL.md      # 授权码登录
│   └── data/SKILL.md      # 数据操作
├── scripts/
│   └── setup_qingflow.py  # Python 安装脚本（自动创建 venv + pip install）
├── references/
│   └── troubleshooting.md # 故障排除
├── assets/
│   └── bootstrap.json     # Bootstrap 戳记模板
└── pyproject.toml         # 待添加：QingFlow MCP Python 包定义
```

## 安装到 WorkBuddy

### 方式一：从 Skills Market 安装（推荐）

1. 将本连接器包上传到 WorkBuddy Skills Market
2. 用户从 Market 点击「安装」
3. 首次使用时触发 setup skill，自动完成环境配置

### 方式二：手动安装

1. 解压到 `~/.workbuddy/skills/qingflow-mcp-connector/`
2. 重启 WorkBuddy
3. 对 AI 说：「安装轻流连接器」

## 使用

安装完成后：

1. **首次使用**：对 AI 说「安装轻流连接器」，等待环境自动配置完成
2. **授权登录**：说「用授权码连接轻流」，输入从轻流后台获取的授权码
3. **开始操作**：说「查询我的应用数据」或「创建一个登记表」

## 开发

### 添加离线 Python 源码

将 QingFlow MCP npm 包中的以下文件复制到连接器根目录：

- `pyproject.toml`
- `entry_point.py`
- `src/qingflow_mcp/`（整个目录）
- `package.json`
- `npm/`（node wrapper 相关文件）

### 测试

在 Administrator 云服务器（模拟普通用户环境）上测试：

1. 安装 WorkBuddy
2. 导入连接器
3. 运行 setup skill
4. 验证 MCP Server 启动

## 许可

MIT
